// Telemetry Standard v1 — shared edge capture shim (docs/telemetry.md).
// IDENTICAL, vendored file in all five repos: functions/_telemetry.js
//
// Captures everything the Cloudflare Pages Function can see for every non-static request:
//   - indexed columns (20 blobs + 8 doubles + 1 index) for SQL
//   - one raw JSON blob per request (detail.raw) with the ENTIRE request.cf object,
//     ALL request headers, and ALL response headers + metadata, bounded to the AE 16 KB budget.
// Nothing is classified or dropped at capture; derivation happens downstream in
// surendranb/telemetry-standard. CF-RAY is recorded as the cross-layer join key.

export const TELEMETRY_STANDARD = "v1";
export const TELEMETRY_SCHEMA_NUMBER = 1;

export const BLOB_FIELDS = [
  "event",           // 0  canonical event name
  "surface",         // 1  edge | api | mcp
  "path",            // 2  URL pathname
  "query",           // 3  raw query string (without leading '?')
  "url",             // 4  full URL including query string
  "method",          // 5  HTTP method
  "file_type",       // 6  negotiated response type
  "content_type",    // 7  response content-type header
  "accept",          // 8  request Accept header
  "accept_language", // 9  request Accept-Language header
  "sec_fetch",       // 10 "mode=...;dest=...;purpose=..."
  "referer",         // 11 full Referer URL
  "user_agent",      // 12 raw User-Agent
  "ip",              // 13 client IP (cf-connecting-ip)
  "country",         // 14 cf.country / cf-ipcountry
  "region",          // 15 cf.region
  "city",            // 16 cf.city
  "timezone",        // 17 cf.timezone
  "asn_org",         // 18 cf.asOrganization
  "detail",          // 19 JSON: schema_version/event_id/ts/site/cf_ray + raw {cf, headers, response} + extras
];

export const DOUBLE_FIELDS = [
  "status",          // 0  HTTP status code
  "content_length",  // 1  response body bytes
  "latency_ms",      // 2  handler duration
  "asn",             // 3  cf.asn
  "latitude",        // 4  cf.latitude
  "longitude",       // 5  cf.longitude
  "client_tcp_rtt",  // 6  cf.clientTcpRtt
  "conditional",     // 7  1 when If-None-Match was sent
];

// Budget for the raw JSON blob (chars), leaving room for the other blobs inside AE's 16 KB point limit.
const RAW_JSON_BUDGET = 9000;

function str(v, max = 2048) {
  return String(v === undefined || v === null ? "" : v).slice(0, max);
}

// All request headers verbatim; cookie and authorization values are never logged
// (presence + cookie names only).
function collectRequestHeaders(h) {
  const out = {};
  try {
    for (const [k, v] of h.entries()) {
      const key = k.toLowerCase();
      const val = String(v);
      if (key === "cookie") {
        out[key] = "[present]";
        out["x-cookie-names"] = val
          .split(";")
          .map((s) => s.split("=")[0].trim())
          .filter(Boolean)
          .slice(0, 50)
          .join(",");
      } else if (key === "authorization" || key === "proxy-authorization") {
        out[key] = "[present]";
      } else {
        out[key] = val.slice(0, 2048);
      }
    }
  } catch (e) {
    // ignore header iteration failures
  }
  return out;
}

function collectResponseHeaders(res) {
  const out = {};
  if (!res || !res.headers) return out;
  try {
    for (const [k, v] of res.headers.entries()) {
      const key = k.toLowerCase();
      if (key === "set-cookie") {
        out[key] = "[present]";
      } else {
        out[key] = String(v).slice(0, 1024);
      }
    }
  } catch (e) {
    // ignore
  }
  return out;
}

function fitRaw(raw) {
  let s = "";
  try {
    s = JSON.stringify(raw);
  } catch (e) {
    return { error: "unserializable" };
  }
  if (s.length <= RAW_JSON_BUDGET) return raw;
  // Trim the biggest header values first, then the cf payload, keeping structure intact.
  const trimHeaders = (headers, maxLen) => {
    const out = {};
    for (const k of Object.keys(headers || {})) {
      out[k] = str(headers[k], maxLen);
    }
    return out;
  };
  for (const maxLen of [1024, 512, 256, 128, 64]) {
    const copy = {
      ...raw,
      headers: trimHeaders(raw.headers, maxLen),
      response: { ...(raw.response || {}), headers: trimHeaders((raw.response || {}).headers, maxLen) },
    };
    try {
      copy.cf_json = raw.cf_json ? str(raw.cf_json, Math.max(1024, RAW_JSON_BUDGET - 4000)) : "";
    } catch (e) {}
    s = JSON.stringify(copy);
    if (s.length <= RAW_JSON_BUDGET) return copy;
  }
  return { truncated: true, preview: s.slice(0, RAW_JSON_BUDGET) };
}

export function buildRawPoint(spec) {
  const detail = spec.detail === undefined || spec.detail === null
    ? ""
    : (typeof spec.detail === "string" ? spec.detail : JSON.stringify(spec.detail));
  return {
    indexes: [str(spec.event || "other", 32) || "other"],
    blobs: [
      str(spec.event, 32),
      str(spec.surface, 16),
      str(spec.path, 1024),
      str(spec.query, 1024),
      str(spec.url, 1024),
      str(spec.method, 16),
      str(spec.fileType, 32),
      str(spec.contentType, 256),
      str(spec.accept, 256),
      str(spec.acceptLanguage, 128),
      str(spec.secFetch, 128),
      str(spec.referer, 1024),
      str(spec.userAgent, 512),
      str(spec.ip, 64),
      str(spec.country, 16),
      str(spec.region, 128),
      str(spec.city, 128),
      str(spec.timezone, 64),
      str(spec.asnOrg, 128),
      str(detail, 16000),
    ],
    doubles: [
      Number(spec.status) || 0,
      Number(spec.contentLength) || 0,
      Number(spec.latencyMs) || 0,
      Number(spec.asn) || 0,
      Number(spec.latitude) || 0,
      Number(spec.longitude) || 0,
      Number(spec.clientTcpRtt) || 0,
      Number(spec.conditional) || 0,
    ],
  };
}

// Write one raw point. Never throws, never blocks: a missing or broken binding is a no-op.
export function emitRequestEvent(context, spec) {
  try {
    const env = (context && context.env) || {};
    const req = context && context.request;
    if (!req) return null;
    const h = req.headers;
    const cf = req.cf || {};
    let url = null;
    try {
      url = new URL(req.url);
    } catch (e) {
      url = null;
    }
    const res = spec.res || null;
    const status = spec.status !== undefined && spec.status !== null
      ? spec.status
      : (res ? res.status : 0);
    const latencyMs = Number(spec.latencyMs) || 0;
    const bytes = res && res.headers.get("content-length") ? (Number(res.headers.get("content-length")) || 0) : 0;
    const cfRay = h.get("cf-ray") || "";

    let cfJson = "";
    try {
      cfJson = JSON.stringify(cf);
    } catch (e) {
      cfJson = "";
    }
    const raw = fitRaw({
      cf,
      cf_json: cfJson,
      headers: collectRequestHeaders(h),
      response: {
        status,
        headers: collectResponseHeaders(res),
        bytes,
        latency_ms: latencyMs,
      },
    });

    const base = spec.detail && typeof spec.detail === "object" ? spec.detail : {};
    const eventId = (globalThis.crypto && typeof globalThis.crypto.randomUUID === "function")
      ? globalThis.crypto.randomUUID().replace(/-/g, "")
      : (Math.random().toString(16).slice(2) + Date.now().toString(16));
    const detail = {
      schema_version: TELEMETRY_SCHEMA_NUMBER,
      event_id: eventId,
      ts: new Date().toISOString(),
      site: spec.site || "",
      cf_ray: cfRay,
      ...base,
      raw,
    };
    if (spec.detail !== undefined && spec.detail !== null && typeof spec.detail === "string") {
      detail.text = spec.detail;
    }
    const point = buildRawPoint({
      event: spec.event,
      surface: spec.surface,
      path: spec.path !== undefined ? spec.path : (url ? url.pathname : ""),
      query: spec.query !== undefined ? spec.query : (url ? url.search.replace(/^\?/, "") : ""),
      url: spec.url !== undefined ? spec.url : req.url,
      method: req.method,
      fileType: spec.fileType,
      contentType: spec.contentType !== undefined ? spec.contentType : (res ? (res.headers.get("content-type") || "") : ""),
      accept: h.get("accept") || "",
      acceptLanguage: h.get("accept-language") || "",
      secFetch: [
        "mode=" + (h.get("sec-fetch-mode") || ""),
        "dest=" + (h.get("sec-fetch-dest") || ""),
        "purpose=" + (h.get("sec-purpose") || h.get("purpose") || ""),
      ].join(";"),
      referer: h.get("referer") || "",
      userAgent: h.get("user-agent") || "",
      ip: h.get("cf-connecting-ip") || "",
      country: cf.country || h.get("cf-ipcountry") || "",
      region: cf.region || "",
      city: cf.city || "",
      timezone: cf.timezone || "",
      asnOrg: cf.asOrganization || "",
      detail,
      status,
      contentLength: bytes,
      latencyMs,
      asn: cf.asn || 0,
      latitude: cf.latitude || 0,
      longitude: cf.longitude || 0,
      clientTcpRtt: cf.clientTcpRtt || 0,
      conditional: h.get("if-none-match") ? 1 : 0,
    });
    const dataset = env[spec.binding];
    if (!dataset || typeof dataset.writeDataPoint !== "function") return point;
    dataset.writeDataPoint(point);
    return point;
  } catch (e) {
    return null;
  }
}
