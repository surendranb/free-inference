// Telemetry Standard v1 — shared edge logger (docs/telemetry.md).
// IDENTICAL, vendored file in all five repos: functions/_telemetry.js
//
// Raw per-request capture at the Cloudflare Pages Function: every cheap field the runtime can
// already see is stored in one Analytics Engine point (20 blobs + 8 doubles + 1 index).
// Nothing is dropped at capture; audience / client class / harness derivation happens
// downstream in the shared pipeline (see surendranb/telemetry-standard), never here.

export const TELEMETRY_STANDARD = "v1";
export const TELEMETRY_SCHEMA_NUMBER = 1;

// Canonical blob layout — keep identical in every repo and in docs/telemetry.md.
export const BLOB_FIELDS = [
  "event",           // 0  canonical event name
  "surface",         // 1  edge | api | mcp
  "path",            // 2  URL pathname
  "query",           // 3  raw query string (without leading '?')
  "url",             // 4  full URL including query string
  "method",          // 5  HTTP method
  "file_type",       // 6  negotiated response type (html | markdown | json | llms | skill | feed | api | mcp_card | guidance | other)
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
  "detail",          // 19 JSON string: site + event-specific extras (MCP rpc/tool/client/version/session, apply job/company/ats_host)
];

// Canonical double layout (remaining AE double slots are unused and written as 0).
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

function str(v, max = 2048) {
  return String(v === undefined || v === null ? "" : v).slice(0, max);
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
      str(spec.query, 2048),
      str(spec.url, 2048),
      str(spec.method, 16),
      str(spec.fileType, 32),
      str(spec.contentType, 256),
      str(spec.accept, 512),
      str(spec.acceptLanguage, 256),
      str(spec.secFetch, 256),
      str(spec.referer, 2048),
      str(spec.userAgent, 1024),
      str(spec.ip, 64),
      str(spec.country, 16),
      str(spec.region, 128),
      str(spec.city, 128),
      str(spec.timezone, 64),
      str(spec.asnOrg, 256),
      str(detail, 2048),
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
    const base = spec.detail && typeof spec.detail === "object" ? spec.detail : {};
    const eventId = (globalThis.crypto && typeof globalThis.crypto.randomUUID === "function")
      ? globalThis.crypto.randomUUID().replace(/-/g, "")
      : (Math.random().toString(16).slice(2) + Date.now().toString(16));
    const detail = {
      schema_version: TELEMETRY_SCHEMA_NUMBER,
      event_id: eventId,
      ts: new Date().toISOString(),
      site: spec.site || "",
      ...base,
    };
    if (spec.detail !== undefined && spec.detail !== null && typeof spec.detail === "string") {
      detail.raw = spec.detail;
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
      contentLength: res && res.headers.get("content-length") ? (Number(res.headers.get("content-length")) || 0) : 0,
      latencyMs: spec.latencyMs || 0,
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
