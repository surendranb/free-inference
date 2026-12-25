// Content negotiation & telemetry for freeinference.dev (Telemetry Standard v1 — docs/telemetry.md).
// Every event name, blob/double layout, and client class comes from docs/telemetry.md.
// --- Telemetry Standard v1 (docs/telemetry.md) — keep identical across all five sites. ---
const TELEMETRY_SCHEMA = "v1";
export const EVENTS_BINDING = "FI_EVENTS";
export const TELEMETRY_SITE = "free-inference";

const _BOT_RE = /bot|crawl|spider|slurp|headless|scrape|monitor|checker|scanner|shodan|censys|facebookexternalhit|discordbot|slackbot|preview|archiver|fetcher/i;
const _AGENT_RULES = [
  [/claude|anthropic/, "claude"],
  [/chatgpt|openai|gpt-/, "openai"],
  [/perplexity/, "perplexity"],
  [/gemini|antigravity|google-extended/, "gemini"],
  [/cursor/, "cursor"],
  [/cline|roo-code/, "cline"],
  [/windsurf/, "windsurf"],
  [/opencode/, "opencode"],
  [/codex/, "codex"],
  [/copilot/, "copilot"],
  [/langchain/, "langchain"],
  [/llamaindex/, "llamaindex"],
  [/modelcontextprotocol|\bmcp\b/, "mcp"],
];
const _CLI_RULES = [
  [/curl/, "curl"],
  [/wget/, "wget"],
  [/httpie|http\/\d/, "httpie"],
  [/python|requests|httpx|urllib|aiohttp/, "python"],
  [/node|undici|axios|bun|deno/, "node"],
  [/go-http-client/, "go"],
  [/java\/|okhttp/, "java"],
  [/ruby|php/, "other-cli"],
];
const _BROWSER_RULES = [
  [/edg\//, "edge"],
  [/chrome|crios|chromium/, "chrome"],
  [/firefox|fxios/, "firefox"],
  [/safari/, "safari"],
];

export function classifyClient(ua) {
  const u = String(ua || "").toLowerCase();
  if (!u) return { client_class: "bot", client_family: "other-bot" };
  if (_BOT_RE.test(u)) {
    if (u.includes("googlebot")) return { client_class: "bot", client_family: "googlebot" };
    if (u.includes("bingbot")) return { client_class: "bot", client_family: "bingbot" };
    if (/shodan|censys|scanner|checker|monitor/.test(u)) return { client_class: "bot", client_family: "scanner" };
    return { client_class: "bot", client_family: "crawler" };
  }
  for (const [re, fam] of _AGENT_RULES) if (re.test(u)) return { client_class: "agent", client_family: fam };
  for (const [re, fam] of _CLI_RULES) if (re.test(u)) return { client_class: "cli", client_family: fam };
  for (const [re, fam] of _BROWSER_RULES) if (re.test(u)) return { client_class: "browser", client_family: fam };
  if (u.includes("mozilla")) return { client_class: "browser", client_family: "browser-other" };
  return { client_class: "bot", client_family: "other-bot" };
}

export function fnv1aHex(str) {
  let h = 2166136261;
  for (let i = 0; i < str.length; i++) {
    h ^= str.charCodeAt(i);
    h = Math.imul(h, 16777619);
  }
  return (h >>> 0).toString(16);
}

export function refererHost(raw) {
  if (!raw) return "";
  try { return new URL(raw).host.slice(0, 255); } catch { return ""; }
}

export function buildEventPoint(spec) {
  const ua = String(spec.ua || "");
  const cls = spec.clientClass
    ? { client_class: spec.clientClass, client_family: spec.clientFamily || "" }
    : classifyClient(ua);
  return {
    indexes: [cls.client_class],
    blobs: [
      String(spec.event || ""),
      String(spec.surface || "edge"),
      String(spec.path || "").slice(0, 512),
      String(spec.method || "GET"),
      String(spec.fileType || "other"),
      cls.client_class,
      cls.client_family,
      ua.slice(0, 256),
      String(spec.refererHost || "").slice(0, 255),
      String(spec.accept || "").slice(0, 128),
      String(spec.country || "").slice(0, 2),
      String(spec.asnOrg || "").slice(0, 128),
      String(spec.colo || "").slice(0, 16),
      String(spec.contentType || "").slice(0, 128),
      String(spec.utmSource || "").slice(0, 64),
      String(spec.detail || "").slice(0, 128),
      String(spec.toolName || "").slice(0, 64),
      String(spec.sessionId || "").slice(0, 64),
    ],
    doubles: [
      Number(spec.status) || 0,
      Number(spec.contentLength) || 0,
      Number(spec.asn) || 0,
      Number(spec.latencyMs) || 0,
    ],
  };
}

function writeEventPoint(env, point) {
  try {
    const dataset = env && env[EVENTS_BINDING];
    if (!dataset || typeof dataset.writeDataPoint !== "function") return false;
    dataset.writeDataPoint(point);
    return true;
  } catch (e) {
    return false;
  }
}

// PostHog server capture: a missing POSTHOG_API_KEY is a silent no-op.
export function capturePostHog(env, eventName, distinctSeed, props) {
  try {
    if (!env || env.POSTHOG_ENABLED === "false") return Promise.resolve(false);
    const key = env.POSTHOG_API_KEY;
    if (!key) return Promise.resolve(false);
    const host = String(env.POSTHOG_HOST || "https://us.i.posthog.com").replace(/\/+$/, "");
    const surface = (props && props.surface) || "edge";
    const body = {
      api_key: key,
      event: eventName,
      distinct_id: "edge_" + fnv1aHex(distinctSeed || ""),
      properties: {
        site: TELEMETRY_SITE,
        surface,
        $lib: `${TELEMETRY_SITE}-${surface}`,
        $process_person_profile: false,
        ...(props || {}),
      },
      timestamp: new Date().toISOString(),
    };
    return fetch(`${host}/capture/`, {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify(body),
    }).then(() => true).catch(() => false);
  } catch (e) {
    return Promise.resolve(false);
  }
}

export function emitEdgeEvent(context, spec, opts = {}) {
  try {
    const req = context.request;
    const env = context.env || {};
    const h = req.headers;
    const cf = req.cf || {};
    const ua = h.get("user-agent") || "";
    const cls = spec.clientClass
      ? { client_class: spec.clientClass, client_family: spec.clientFamily || "" }
      : classifyClient(ua);
    const res = opts.res || null;
    const status = spec.status != null ? spec.status : (res ? res.status : 0);
    if (spec.event !== "mcp_tool_call" && spec.event !== "mcp_initialize" && status >= 400) return;
    const point = buildEventPoint({
      event: spec.event,
      surface: spec.surface,
      path: spec.path,
      method: req.method,
      fileType: spec.fileType,
      ua,
      clientClass: cls.client_class,
      clientFamily: cls.client_family,
      refererHost: refererHost(h.get("referer")),
      accept: h.get("accept") || "",
      country: cf.country || h.get("cf-ipcountry") || "",
      asnOrg: cf.asOrganization || "",
      colo: cf.colo || "",
      contentType: res ? (res.headers.get("content-type") || "") : "",
      utmSource: spec.utmSource || "",
      detail: spec.detail || "",
      toolName: spec.toolName || "",
      sessionId: spec.sessionId || "",
      status,
      contentLength: res && res.headers.get("content-length") ? Number(res.headers.get("content-length")) || 0 : 0,
      asn: cf.asn || 0,
      latencyMs: spec.latencyMs || 0,
    });
    writeEventPoint(env, point);
    const captureProps = {
      surface: spec.surface || "edge",
      path: spec.path || "",
      file_type: spec.fileType || "other",
      client_class: cls.client_class,
      client_family: cls.client_family,
      status,
      country: point.blobs[10],
      ...(spec.props || {}),
    };
    const distinctSeed = `${h.get("cf-connecting-ip") || ""}|${ua}`;
    const task = Promise.resolve()
      .then(() => capturePostHog(env, spec.event, distinctSeed, captureProps))
      .catch(() => false);
    if (typeof context.waitUntil === "function") context.waitUntil(task);
  } catch (e) {
    // telemetry must never affect serving
  }
}
// --- end Telemetry Standard v1 core ---


const CORS_HEADERS = {
  "access-control-allow-origin": "*",
  "access-control-allow-methods": "GET, POST, OPTIONS, HEAD",
  "access-control-allow-headers": "*",
};

const GA_MEASUREMENT_ID = "G-CFXWNKBD7G";
const STATIC_ASSET = /^\/logos\/|\.(svg|png|jpg|jpeg|gif|webp|ico|css|js|map|woff|woff2|ttf|webmanifest)$/i;
const SKIP_LOG = /^\/(?:robots\.txt|sitemap\.xml|favicon\.ico|_headers|_redirects|\.well-known\/)/i;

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

// GA4 server-side hit (canonical event name, hashed client id, no raw IP, no query string).
async function sendGaHit(req, pathname, eventName, fileType, tid) {
  try {
    if (!tid) return;
    const ua = req.headers.get("user-agent") || "unknown";
    const accept = req.headers.get("accept") || "*/*";
    const country = req.headers.get("cf-ipcountry") || "unknown";
    const asnOrg = (req.cf && req.cf.asOrganization) ? req.cf.asOrganization : "unknown";
    const cls = classifyClient(ua);
    const ip = req.headers.get("cf-connecting-ip") || "anonymous";
    const origin = new URL(req.url).origin;
    const params = new URLSearchParams({
      v: "2",
      tid,
      cid: fnv1aHex(ip + ua),
      en: eventName,
      ua,
      "ep.path": pathname,
      "ep.file_type": fileType,
      "ep.client_class": cls.client_class,
      "ep.client_family": cls.client_family,
      "ep.country_code": country,
      "ep.asn_org": asnOrg.slice(0, 100),
      "ep.accept_type": accept.slice(0, 100),
      dl: origin + pathname,
      dr: refererHost(req.headers.get("referer")),
    });
    await fetch("https://www.google-analytics.com/g/collect?" + params.toString(), {
      method: "POST",
      headers: { "user-agent": ua },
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
  const client = classifyClient(req.headers.get("user-agent") || "");
  const started = Date.now();

  // Log one canonical event after the response exists. Non-2xx page/data reads are skipped.
  const finish = (res, spec, { ga = true } = {}) => {
    if (!STATIC_ASSET.test(pathname) && !SKIP_LOG.test(pathname)) {
      emitEdgeEvent(context, { ...spec, latencyMs: Date.now() - started }, { res });
      const shouldGa = ga && res && res.status < 400
        && (spec.event === "data_fetch" || (spec.event === "page_view" && client.client_class !== "browser"));
      if (shouldGa && typeof context.waitUntil === "function") {
        context.waitUntil(sendGaHit(req, spec.path || pathname, spec.event, spec.fileType, gaId));
      }
    }
    return res;
  };

  // 0. CORS preflight for all endpoints
  if (req.method === "OPTIONS") {
    return new Response(null, { status: 204, headers: CORS_HEADERS });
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
      }), { event: "data_fetch", surface: "edge", path: mdAssetPath, fileType: "markdown" });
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
  let spec = null;
  if (fileType) {
    spec = { event: "data_fetch", surface: fileType === "api" ? "api" : "edge", path: pathname, fileType };
  } else if (contentType.includes("text/html")) {
    spec = { event: "page_view", surface: "edge", path: pathname, fileType: "html" };
  }
  if (spec) finish(res, spec);
  try {
    res.headers.set("Vary", "Accept");
  } catch (e) {
    // ignore immutable header errors
  }
  return res;
}
