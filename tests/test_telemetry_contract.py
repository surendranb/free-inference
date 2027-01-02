"""Telemetry Standard v1 contract tests (docs/telemetry.md)."""

import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "free-inference"
BINDING = "FI_EVENTS"
EDGE = ROOT / "functions" / "[[path]].js"
MODULE = ROOT / "functions" / "_telemetry.js"
DOC = ROOT / "docs" / "telemetry.md"
ROLLUP = ROOT / "scripts" / "telemetry_rollup.py"

CANONICAL_EVENTS = [
    "page_view", "data_fetch", "tool_call", "outbound_click", "apply_click",
    "subscribe", "mcp_initialize", "mcp_tool_call", "mcp_request", "pipeline_run",
]
LEGACY_NAMES = ["agent_asset_hit", "webmcp_tool_call", "$mcp_tool_call", "apply_redirect", "posthog", "POSTHOG"]
SHIM_SHA256 = "ba35f65786f2b52367e778b671392621ec31b2819abba49fb001fc95fbce058e"
CLASSIFIER_SHA256 = "306462ef0f5ca8e8870e06245ef8b2e4e3d4823d2bd1e6a66fad382a05bd6fc6"  # canonical: agent-directory-playbook telemetry/lib/classifier.js

NODE_HARNESS = r'''
import { onRequest } from "./fn.mjs";
import { BLOB_FIELDS, DOUBLE_FIELDS } from "./_telemetry.js";
import { classifyClient } from "./_classifier.js";

const SITE = "free-inference";
const BROWSER_UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 13_5) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36";

function makeCtx({ path = "/", ua = BROWSER_UA, accept = "text/html", env = {}, status = 200, cf = {}, headers = {} } = {}) {
  const events = [];
  const waits = [];
  const c = {
    events, waits,
    request: new Request("https://example.test" + path, {
      headers: {
        "user-agent": ua,
        accept,
        "accept-language": "en-GB,en;q=0.9",
        "cf-connecting-ip": "203.0.113.7",
        referer: "https://ref.example/from/page?token=secret",
        "sec-fetch-mode": "navigate",
        "sec-fetch-dest": "document",
        "sec-ch-ua": '"Chromium";v="131", "Not_A Brand";v="24"',
        "sec-ch-ua-mobile": "?0",
        "sec-ch-ua-platform": '"macOS"',
        "sec-gpc": "1",
        "cf-ray": "8d1234567890abcd-SIN",
        "cf-visitor": '{"scheme":"https"}',
        cookie: "session=secret-cookie-value; theme=dark",
        authorization: "Bearer super-secret-token",
        priority: "u=0, i",
        ...headers,
      },
    }),
    env: {
      ASSETS: { fetch: async () => new Response("# Markdown twin", { status: 200, headers: { "content-type": "text/markdown" } }) },
      ...env,
    },
    waitUntil(p) { waits.push(p); },
    async next() { return new Response("<html><body>ok</body></html>", { status, headers: { "content-type": "text/html", "cache-control": "public, max-age=60", "x-custom": "resp-header" } }); },
  };
  c.request.cf = {
    country: "IN", region: "Karnataka", regionCode: "KA", city: "Bengaluru", timezone: "Asia/Kolkata",
    asn: 24560, asOrganization: "Airtel", latitude: 12.97, longitude: 77.59, clientTcpRtt: 42,
    colo: "SIN", httpProtocol: "HTTP/2", tlsVersion: "TLSv1.3", tlsCipher: "AEAD-AES128-GCM-SHA256",
    clientAcceptEncoding: "gzip, br", postalCode: "560001", metroCode: "001", continent: "AS",
    isEUCountry: "0", verifiedBotCategory: "", botManagement: { score: 1, verifiedBot: false, ja3Hash: "abc123", ja4: "t13d1516h2_8daaf6152771_b186095e22b6" },
    ...cf,
  };
  if (!("FI_EVENTS" in env)) {
    c.env.FI_EVENTS = { writeDataPoint(p) { events.push(p); } };
  }
  return c;
}

async function run(opts = {}) {
  const ctx = makeCtx(opts);
  const res = await onRequest(ctx);
  await Promise.all(ctx.waits);
  return { status: res.status, events: ctx.events };
}

const out = {};
out.blobFields = BLOB_FIELDS.length;
out.doubleFields = DOUBLE_FIELDS.length;

const page = await run({ path: "/providers/groq/?utm_source=news&token=abc", ua: "ChatGPT-User/1.0" });
out.pageView = { status: page.status, event: page.events[0] || null };

const md = await run({ path: "/", accept: "text/markdown" });
out.markdown = md.events[0] || null;

const notFound = await run({ path: "/missing/", status: 404 });
out.notFound = notFound.events[0] || null;

let missingOk = true;
try {
  const r = await run({ env: { FI_EVENTS: undefined } });
  missingOk = r.status === 200;
} catch (e) {
  missingOk = false;
}
out.missingBindingOk = missingOk;

let throwOk = true;
try {
  const r = await run({ env: { FI_EVENTS: { writeDataPoint() { throw new Error("down"); } } } });
  throwOk = r.status === 200;
} catch (e) {
  throwOk = false;
}
out.failingBindingOk = throwOk;

out.classify = {};
const classifyCases = [
  ["ChatGPT-User", "ChatGPT-User/1.0", ""],
  ["Claude-User", "Claude-User (claude-code/2.1)", ""],
  ["ExaUser", "Mozilla/5.0 ExaUser", ""],
  ["ExaSearchBot", "Mozilla/5.0 ExaSearchBot", ""],
  ["GPTBot", "Mozilla/5.0 GPTBot/1.4", ""],
  ["Googlebot", "Mozilla/5.0 (compatible; Googlebot/2.1)", ""],
  ["browser", BROWSER_UA, ""],
  ["curl", "curl/8.7.1", ""],
  ["MCP", "node-fetch/1.0", "my-mcp-client"],
  ["internal", "freeinference-engine/1.0", ""],
];
for (const [name, ua, clientName] of classifyCases) {
  out.classify[name] = classifyClient(ua, clientName);
}
console.log(JSON.stringify(out));
'''


class TelemetryStandardContract(unittest.TestCase):
    def test_spec_present_and_canonical(self):
        self.assertTrue(DOC.exists(), "docs/telemetry.md missing")
        doc = DOC.read_text()
        self.assertIn("Telemetry Standard v1", doc)
        for event in CANONICAL_EVENTS:
            self.assertIn(event, doc)
        self.assertIn(SITE, doc)
        self.assertIn(BINDING, doc)
        for field in ["schema_version", "event_id", "session_id", "actor", "query", "url", "referer", "user_agent", "ip", "country", "region", "city", "timezone", "asn_org"]:
            self.assertIn(field, doc)
        for audience in ["human", "assistant", "indexer", "internal"]:
            self.assertIn(audience, doc)
        for layer in ["Bronze", "Silver", "Gold", "R2", "D1"]:
            self.assertIn(layer, doc)
        self.assertNotIn("posthog", doc.lower())

    def test_shared_module_vendored(self):
        self.assertTrue(MODULE.exists(), "functions/_telemetry.js missing")
        src = MODULE.read_text()
        self.assertIn('export const TELEMETRY_STANDARD = "v1"', src)
        self.assertIn('export const TELEMETRY_SCHEMA_NUMBER = 1', src)
        for field in ["query", "url", "referer", "user_agent", "ip", "country", "region", "city", "timezone", "asn_org", "detail"]:
            self.assertIn('"%s"' % field, src)
        self.assertIn("export function emitRequestEvent", src)
        self.assertNotIn("deriveClient", src, "capture shim must not classify")
        self.assertEqual(src.count("blobs: ["), 1)
        self.assertEqual(src.count("doubles: ["), 1)
        self.assertEqual(hashlib.sha256(MODULE.read_bytes()).hexdigest(), SHIM_SHA256, "capture shim must be byte-identical to agent-directory-playbook telemetry/edge/_telemetry.js")
        cls = ROOT / "functions" / "_classifier.js"
        self.assertTrue(cls.exists(), "functions/_classifier.js missing")
        self.assertEqual(hashlib.sha256(cls.read_bytes()).hexdigest(), CLASSIFIER_SHA256, "classifier must be byte-identical to agent-directory-playbook telemetry/lib/classifier.js")
        self.assertIn("export function classifyClient", cls.read_text())

    def test_edge_function_uses_shared_logger(self):
        src = EDGE.read_text()
        self.assertIn('from "./_telemetry.js"', src)
        self.assertIn('TELEMETRY_SITE = "%s"' % SITE, src)
        self.assertIn('EVENTS_BINDING = "%s"' % BINDING, src)
        for legacy in LEGACY_NAMES:
            self.assertNotIn(legacy, src)
        self.assertIn('"page_view"', src)
        self.assertIn('"data_fetch"', src)

    def test_no_per_repo_pipeline(self):
        self.assertFalse((ROOT / "scripts" / "telemetry_rollup.py").exists(), "pipeline lives in surendranb/agent-directory-playbook (telemetry/)")
        self.assertFalse((ROOT / ".github" / "workflows" / "telemetry-rollup.yml").exists(), "pipeline workflow lives in surendranb/agent-directory-playbook")

    def test_browser_helper_uses_canonical_event_names(self):
        app_js = ROOT / "static" / "app.js"
        if app_js.exists():
            src = app_js.read_text()
            self.assertNotIn("webmcp_tool_call", src)
            self.assertNotIn("posthog", src.lower())
            self.assertIn("tool_call", src)

    @unittest.skipUnless(shutil.which("node"), "node not installed")
    def test_edge_rows_follow_raw_standard_and_never_block(self):
        self.assertTrue(EDGE.exists())
        with tempfile.TemporaryDirectory() as td:
            shutil.copy(EDGE, Path(td) / "fn.mjs")
            shutil.copy(MODULE, Path(td) / "_telemetry.js")
            shutil.copy(ROOT / "functions" / "_classifier.js", Path(td) / "_classifier.js")
            script = Path(td) / "run.mjs"
            harness = NODE_HARNESS.replace("FI_EVENTS", BINDING).replace("free-inference", SITE)
            script.write_text(harness)
            proc = subprocess.run(["node", str(script)], cwd=td, capture_output=True, text=True, timeout=60)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            data = json.loads(proc.stdout.strip().splitlines()[-1])

        self.assertEqual(data["blobFields"], 20)
        self.assertEqual(data["doubleFields"], 8)
        ev = data["pageView"]["event"]
        self.assertIsNotNone(ev, "expected a raw row for an HTML page")
        blobs, doubles = ev["blobs"], ev["doubles"]
        self.assertEqual(len(blobs), 20)
        self.assertEqual(len(doubles), 8)
        self.assertEqual(ev["indexes"], ["page_view"])
        self.assertEqual(blobs[0], "page_view")
        self.assertEqual(blobs[2], "/providers/groq/")
        self.assertEqual(blobs[3], "utm_source=news&token=abc", "raw query string must be captured")
        self.assertIn("token=abc", blobs[4], "full URL including query string must be captured")
        self.assertEqual(blobs[6], "html")
        self.assertEqual(blobs[8], "text/html")
        self.assertEqual(blobs[9], "en-GB,en;q=0.9")
        self.assertIn("mode=navigate", blobs[10])
        self.assertEqual(blobs[11], "https://ref.example/from/page?token=secret", "full referer must be captured")
        self.assertEqual(blobs[12], "ChatGPT-User/1.0", "raw user agent must be captured")
        self.assertEqual(blobs[13], "203.0.113.7", "client IP must be captured")
        self.assertEqual(blobs[14], "IN")
        self.assertEqual(blobs[15], "Karnataka")
        self.assertEqual(blobs[16], "Bengaluru")
        self.assertEqual(blobs[17], "Asia/Kolkata")
        self.assertEqual(blobs[18], "Airtel")
        detail = json.loads(blobs[19])
        self.assertEqual(detail["site"], SITE)
        self.assertEqual(detail["schema_version"], 1)
        self.assertTrue(detail["event_id"])
        self.assertTrue(detail["ts"])
        self.assertEqual(detail["cf_ray"], "8d1234567890abcd-SIN")
        raw = detail["raw"]
        self.assertEqual(raw["cf"]["colo"], "SIN")
        self.assertEqual(raw["cf"]["httpProtocol"], "HTTP/2")
        self.assertEqual(raw["cf"]["botManagement"]["ja3Hash"], "abc123")
        self.assertEqual(raw["cf"]["botManagement"]["ja4"], "t13d1516h2_8daaf6152771_b186095e22b6")
        self.assertEqual(raw["cf"]["regionCode"], "KA")
        self.assertEqual(raw["cf"]["isEUCountry"], "0")
        self.assertEqual(raw["headers"]["sec-ch-ua"], '"Chromium";v="131", "Not_A Brand";v="24"')
        self.assertEqual(raw["headers"]["sec-gpc"], "1")
        self.assertEqual(raw["headers"]["priority"], "u=0, i")
        self.assertEqual(raw["headers"]["cf-ray"], "8d1234567890abcd-SIN")
        self.assertEqual(raw["headers"]["cf-visitor"], '{"scheme":"https"}')
        self.assertEqual(raw["headers"]["cookie"], "[present]")
        self.assertEqual(raw["headers"]["x-cookie-names"], "session,theme")
        self.assertNotIn("secret-cookie-value", json.dumps(detail))
        self.assertEqual(raw["headers"]["authorization"], "[present]")
        self.assertNotIn("super-secret-token", json.dumps(detail))
        self.assertEqual(raw["response"]["status"], 200)
        self.assertEqual(raw["response"]["headers"]["cache-control"], "public, max-age=60")
        self.assertEqual(raw["response"]["headers"]["x-custom"], "resp-header")
        self.assertIn("bytes", raw["response"])
        self.assertIn("latency_ms", raw["response"])
        self.assertEqual(doubles[0], 200)
        self.assertEqual(doubles[3], 24560, "ASN double captured")
        self.assertEqual(doubles[4], 12.97)
        self.assertEqual(doubles[5], 77.59)

        md = data["markdown"]
        self.assertIsNotNone(md, "expected a raw row for markdown negotiation")
        self.assertIn(md["blobs"][2], ("/", "/index.md"))
        self.assertEqual(md["blobs"][6], "markdown")
        self.assertNotEqual(md["blobs"][0], "page_view")

        nf = data["notFound"]
        self.assertIsNotNone(nf, "404 requests must still be captured as raw rows")
        self.assertEqual(nf["doubles"][0], 404)

        self.assertTrue(data["missingBindingOk"], "missing Analytics Engine binding must not break serving")
        self.assertTrue(data["failingBindingOk"], "failing Analytics Engine binding must not break serving")

        c = data["classify"]
        self.assertEqual((c["ChatGPT-User"]["audience"], c["ChatGPT-User"]["client_class"], c["ChatGPT-User"]["client_family"], c["ChatGPT-User"]["harness"]), ("assistant", "agent", "openai", "ChatGPT-User"))
        self.assertEqual((c["Claude-User"]["audience"], c["Claude-User"]["harness"]), ("assistant", "Claude-User"))
        self.assertEqual(c["ExaUser"]["audience"], "assistant")
        self.assertEqual(c["ExaSearchBot"]["audience"], "indexer")
        self.assertEqual(c["GPTBot"]["audience"], "indexer")
        self.assertEqual(c["Googlebot"]["audience"], "indexer")
        self.assertEqual((c["browser"]["audience"], c["browser"]["client_class"]), ("human", "browser"))
        self.assertEqual((c["curl"]["audience"], c["curl"]["client_class"]), ("unknown", "cli"))
        self.assertEqual((c["MCP"]["audience"], c["MCP"]["client_family"], c["MCP"]["harness"]), ("assistant", "mcp", "my-mcp-client"))
        self.assertEqual(c["internal"]["audience"], "internal")

    def test_pipeline_tracer_emits_standard_resource(self):
        sys.path.insert(0, str(ROOT))
        try:
            from core import telemetry
        except Exception as exc:  # pragma: no cover
            self.skipTest("core.telemetry unavailable: %s" % exc)
        captured = {}

        class FakeResp:
            status = 200

            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

        def fake_urlopen(req, timeout=15):
            captured["payload"] = json.loads(req.data.decode("utf-8"))
            return FakeResp()

        tr = telemetry.ArizeTracer(
            endpoint="https://otlp.example.test/v1/traces",
            space_id="space",
            api_key="key",
            project_name=SITE,
            service_name=SITE + "-engine",
        )
        orig = telemetry.urllib.request.urlopen
        telemetry.urllib.request.urlopen = fake_urlopen
        try:
            tid = tr.start_trace("pipeline.run")
            tr.log_span(tid, "stage1", 1.0, 2.0, {"count": 1})
            res = tr.flush()
        finally:
            telemetry.urllib.request.urlopen = orig
        if "payload" not in captured:
            self.fail("tracer did not export any OTLP payload")
        if isinstance(res, dict):
            self.assertIn(res.get("status"), ("ok", "skipped"), res)
        else:
            self.assertTrue(res, "flush must report success")
        payload = captured["payload"]
        res_attrs = {a["key"]: list(a["value"].values())[0] for a in payload["resourceSpans"][0]["resource"]["attributes"]}
        self.assertEqual(res_attrs.get("site"), SITE)
        self.assertEqual(res_attrs.get("telemetry.standard"), "v1")
        span = payload["resourceSpans"][0]["scopeSpans"][0]["spans"][0]
        attrs = {a["key"]: list(a["value"].values())[0] for a in span["attributes"]}
        self.assertEqual(attrs.get("event"), "pipeline_run")
        self.assertEqual(attrs.get("run_id"), tid[:12])


if __name__ == "__main__":
    unittest.main()
