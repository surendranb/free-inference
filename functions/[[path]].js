// Content negotiation & raw edge telemetry for freeinference.dev (Telemetry Standard v1 — docs/telemetry.md).
// Raw fields are captured for every request; classification/derivation happens downstream.
import { emitRequestEvent } from "./_telemetry.js";
import { classifyClient } from "./_classifier.js";

const TELEMETRY_SITE = "free-inference";
const EVENTS_BINDING = "FI_EVENTS";
const GA_MEASUREMENT_ID = "G-CFXWNKBD7G";

const CORS_HEADERS = {
  "access-control-allow-origin": "*",
  "access-control-allow-methods": "GET, POST, OPTIONS, HEAD",
  "access-control-allow-headers": "*",
};

const STATIC_ASSET = /^\/logos\/|\.(svg|png|jpg|jpeg|gif|webp|ico|css|js|map|woff|woff2|ttf|webmanifest)$/i;

function buildAssetHeaders(assetRes, baseHeaders = {}) {
  const headers = new Headers(baseHeaders);
  for (const h of ["x-data-version", "x-last-verified"]) {
    const val = assetRes && assetRes.headers ? assetRes.headers.get(h) : null;
    if (val) headers.set(h, val);
  }
  return headers;
}

const FALLBACK_CHAT_GUIDANCE = {
  error: {
    message: "FreeInference.dev is an open verified catalog and directory of $0 free inference providers, not an API proxy. Fetch https://freeinference.dev/v1/models and route directly to a verified provider base_url.",
    type: "catalog_only_directory",
    code: "method_not_allowed",
    param: null,
  },
};

function fileTypeFor(pathname) {
  if (pathname === "/llms.txt" || pathname === "/llms-full.txt") return "llms";
  if (pathname === "/index.md" || /^\/(?:providers\/[^/]+|free-[^/]+|newsletter)\/index\.md$/.test(pathname)) return "markdown";
  if (pathname.startsWith("/data/") && pathname.endsWith(".json")) return "json";
  if (pathname === "/skill.md" || pathname === "/skill" || pathname === "/skills" || pathname.startsWith("/skills/")) return "skill";
  if (pathname === "/feed.xml" || pathname === "/changelog.xml") return "feed";
  if (pathname === "/v1/models" || pathname === "/models") return "api";
  if (pathname.startsWith("/api/")) return "api";
  return null;
}

async function sendGaHit(req, pathname, eventName, fileType, tid) {
  try {
    if (!tid) return;
    const ua = req.headers.get("user-agent") || "unknown";
    const referer = req.headers.get("referer") || "";
    const accept = req.headers.get("accept") || "*/*";
    const country = req.headers.get("cf-ipcountry") || "unknown";
    const asnOrg = (req.cf && req.cf.asOrganization) ? req.cf.asOrganization : "unknown";
    const ip = req.headers.get("cf-connecting-ip") || "anonymous";
    const derived = classifyClient(ua, "", ip, "", (req.cf && req.cf.verifiedBotCategory) || "", (req.cf && req.cf.asOrganization) || "");
    let hash = 0;
    const str = ip + ua;
    for (let i = 0; i < str.length; i++) {
      hash = ((hash << 5) - hash) + str.charCodeAt(i);
      hash |= 0;
    }
    const params = new URLSearchParams({
      v: "2",
      tid: tid,
      cid: String(Math.abs(hash) || 1),
      en: eventName,
      uip: ip,
      ua: ua,
      "ep.path": pathname,
      "ep.file_type": fileType,
      "ep.agent_name": derived.harness,
      "ep.client_type": derived.audience,
      "ep.client_class": derived.client_class,
      "ep.harness": derived.harness,
      "ep.user_agent": ua.slice(0, 100),
      "ep.asn_org": asnOrg.slice(0, 100),
      "ep.country_code": country,
      "ep.accept_type": accept.slice(0, 100),
      dl: req.url,
      dr: referer,
    });
    await fetch("https://www.google-analytics.com/g/collect?" + params.toString(), {
      method: "POST",
      headers: { "user-agent": ua, "x-forwarded-for": ip },
    });
  } catch (e) {
    // Non-blocking: telemetry failures must never degrade asset delivery
  }
}

export async function onRequest(context) {
  const req = context.request;
  const url = new URL(req.url);
  const pathname = url.pathname;
  const accept = req.headers.get("accept") || "";
  const gaId = (context.env && context.env.GA_MEASUREMENT_ID) || GA_MEASUREMENT_ID;
  const started = Date.now();

  // Raw record for every non-asset request (including errors); GA4 server hit for machine
  // reads and for non-browser HTML page views.
  const finish = (res, spec, { ga = true } = {}) => {
    if (!STATIC_ASSET.test(pathname)) {
      emitRequestEvent(context, {
        site: TELEMETRY_SITE,
        binding: EVENTS_BINDING,
        ...spec,
        latencyMs: Date.now() - started,
        res,
      });
      const derived = classifyClient(req.headers.get("user-agent") || "", "",
        req.headers.get("cf-connecting-ip") || "", "", (req.cf && req.cf.verifiedBotCategory) || "",
        (req.cf && req.cf.asOrganization) || "");
      const shouldGa = ga && res
        && (spec.event === "data_fetch" || (spec.event === "page_view" && derived.client_class !== "browser"));
      if (shouldGa && typeof context.waitUntil === "function") {
        context.waitUntil(sendGaHit(req, spec.path || pathname, spec.event, spec.fileType, gaId));
      }
    }
    return res;
  };

  // 0. CORS preflight for all endpoints
  if (req.method === "OPTIONS") {
    return finish(new Response(null, { status: 204, headers: CORS_HEADERS }), {
      event: "data_fetch", surface: "api", fileType: "other", detail: { reason: "preflight" },
    }, { ga: false });
  }

  // 0b. Path normalization for /v1/models
  let decodedPath = pathname;
  try {
    decodedPath = decodeURIComponent(pathname);
  } catch (e) {}
  const cleanPath = decodedPath.replace(/[`'"]+$/, "").trim();
  if (cleanPath === "/v1/models" || cleanPath === "/models" || cleanPath === "/api/v1/models") {
    const res = await context.env.ASSETS.fetch(new Request(new URL("/v1/models", req.url), { method: "GET" }));
    if (res.ok) {
      return finish(new Response(res.body, {
        status: 200,
        headers: buildAssetHeaders(res, {
          "content-type": "application/json; charset=utf-8",
          ...CORS_HEADERS,
          "cache-control": "public, max-age=300",
        }),
      }), { event: "data_fetch", surface: "api", path: "/v1/models", fileType: "api" });
    }
  }

  // 0c. Direct inference & chat completion interception: serve build-generated guidance
  const isChatInference = /^\/(v1\/)?chat(\/completions)?\/?$/.test(pathname)
    || /^\/(api\/)?(v1\/)?messages\/?$/.test(pathname)
    || /^\/api\/chat(\/completions)?\/?$/.test(pathname)
    || pathname.endsWith("/v1/chat/completions")
    || pathname.endsWith("/api/chat")
    || pathname.endsWith("/api/chat/completions");

  if (isChatInference) {
    const status = (req.method === "GET" || req.method === "HEAD") ? 200 : 405;
    const assetRes = await context.env.ASSETS.fetch(new Request(new URL("/v1/chat/completions", req.url), { method: "GET" }));
    const spec = { event: "data_fetch", surface: "api", path: pathname, fileType: "guidance", status };
    if (assetRes.ok) {
      return finish(new Response(assetRes.body, {
        status,
        headers: buildAssetHeaders(assetRes, {
          "content-type": "application/json; charset=utf-8",
          ...CORS_HEADERS,
          "allow": "GET, HEAD, OPTIONS",
          "cache-control": "no-store",
        }),
      }), spec);
    }
    return finish(new Response(JSON.stringify(FALLBACK_CHAT_GUIDANCE, null, 2) + "\n", {
      status,
      headers: {
        "content-type": "application/json; charset=utf-8",
        ...CORS_HEADERS,
        "allow": "GET, HEAD, OPTIONS",
        "cache-control": "no-store",
      },
    }), spec);
  }

  // 1. Content negotiation for markdown on root, providers, /free-*, and /newsletter/
  let mdAssetPath = null;
  if (pathname === "/") {
    mdAssetPath = "/index.md";
  } else {
    const subMatch = pathname.match(/^\/((?:providers\/[^/]+)|(?:free-[^/]+)|newsletter)\/?$/);
    if (subMatch) {
      mdAssetPath = `/${subMatch[1]}/index.md`;
    }
  }
  if (mdAssetPath && accept.includes("text/markdown")) {
    const res = await context.env.ASSETS.fetch(new Request(new URL(mdAssetPath, req.url), { method: "GET" }));
    if (res.ok) {
      return finish(new Response(res.body, {
        status: 200,
        headers: buildAssetHeaders(res, { "content-type": "text/markdown; charset=utf-8", vary: "Accept" }),
      }), { event: "data_fetch", surface: "edge", path: mdAssetPath, fileType: "markdown", detail: { negotiated: "markdown" } });
    }
  }

  // 1c. Content negotiation or alias for skill
  if (pathname === "/skill" || pathname === "/skills") {
    const res = await context.env.ASSETS.fetch(new Request(new URL("/skill.md", req.url), { method: "GET" }));
    if (res.ok) {
      return finish(new Response(res.body, {
        status: 200,
        headers: buildAssetHeaders(res, { "content-type": "text/markdown; charset=utf-8", "access-control-allow-origin": "*", vary: "Accept" }),
      }), { event: "data_fetch", surface: "edge", path: "/skill.md", fileType: "skill" });
    }
  }

  // 2. Serve the asset and classify the response into one canonical event.
  const res = await context.next();
  const fileType = fileTypeFor(pathname);
  const contentType = res.headers.get("content-type") || "";
  let spec;
  if (fileType) {
    spec = { event: "data_fetch", surface: fileType === "api" ? "api" : "edge", path: pathname, fileType };
  } else if (contentType.includes("text/html")) {
    spec = { event: "page_view", surface: "edge", path: pathname, fileType: "html" };
  } else {
    spec = { event: "data_fetch", surface: "edge", path: pathname, fileType: "other" };
  }
  finish(res, spec);
  try {
    res.headers.set("Vary", "Accept");
  } catch (e) {
    // ignore immutable header errors
  }
  return res;
}
