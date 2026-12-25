"""Telemetry Standard v1 contract tests (docs/telemetry.md)."""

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
DOC = ROOT / "docs" / "telemetry.md"

CANONICAL_EVENTS = [
    "page_view", "data_fetch", "tool_call", "outbound_click", "apply_click",
    "subscribe", "mcp_initialize", "mcp_tool_call", "pipeline_run",
]
LEGACY_NAMES = ["agent_asset_hit", "webmcp_tool_call", "$mcp_tool_call", "consumerClass", "apply_redirect"]

NODE_HARNESS = r'''
import { onRequest } from "./fn.mjs";

const SITE = "free-inference";
const fetches = [];
globalThis.fetch = async (url, opts) => {
  fetches.push({ url: String(url), body: opts && opts.body ? String(opts.body) : "" });
  return new Response("{}", { status: 200 });
};

const BROWSER_UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 13_5) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36";

function makeCtx({ path = "/", ua = BROWSER_UA, accept = "text/html", env = {} } = {}) {
  const events = [];
  const waits = [];
  const c = {
    events, waits,
    request: new Request("https://example.test" + path, {
      headers: { "user-agent": ua, accept, "cf-connecting-ip": "203.0.113.7", "cf-ipcountry": "IN", referer: "https://ref.example/page?token=secret" },
    }),
    env: {
      ASSETS: { fetch: async () => new Response("# Markdown twin", { status: 200, headers: { "content-type": "text/markdown" } }) },
      ...env,
    },
    waitUntil(p) { waits.push(p); },
    async next() { return new Response("<html><body>ok</body></html>", { status: 200, headers: { "content-type": "text/html" } }); },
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

const page = await run();
out.pageView = { status: page.status, event: page.events[0] };

out.classes = {};
for (const [name, ua] of [
  ["browser", BROWSER_UA],
  ["agent", "Claude-User (claude-code/2.1.353; +https://support.anthropic.com/)"],
  ["cli", "curl/8.7.1"],
  ["bot", "Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)"],
]) {
  const r = await run({ ua });
  out.classes[name] = r.events[0] ? [r.events[0].indexes[0], r.events[0].blobs[5], r.events[0].blobs[6]] : null;
}

const md = await run({ path: "/", accept: "text/markdown" });
out.markdown = md.events[0] || null;

let missingOk = true;
try {
  const r = await run({ env: { FI_EVENTS: undefined } });
  missingOk = r.status === 200;
} catch (e) {
  missingOk = false;
}
out.missingBindingOk = missingOk;

const before = fetches.filter((f) => f.url.includes("/capture/")).length;
await run();
const afterNoKey = fetches.filter((f) => f.url.includes("/capture/")).length;
out.noKeyCaptureCount = afterNoKey - before;

const keyed = makeCtx({ env: { POSTHOG_API_KEY: "phc_test_key", POSTHOG_HOST: "https://us.i.posthog.com" } });
await onRequest(keyed);
await Promise.all(keyed.waits);
const capture = fetches.filter((f) => f.url.includes("/capture/"));
out.keyedCapture = capture.length ? { url: capture[capture.length - 1].url, body: JSON.parse(capture[capture.length - 1].body) } : null;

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
        self.assertIn("browser", doc)
        self.assertIn("agent", doc)
        self.assertIn("cli", doc)
        self.assertIn("bot", doc)

    def test_edge_function_declares_site_and_binding(self):
        src = EDGE.read_text()
        self.assertIn('export const TELEMETRY_SITE = "%s"' % SITE, src)
        self.assertIn('export const EVENTS_BINDING = "%s"' % BINDING, src)
        for legacy in LEGACY_NAMES:
            self.assertNotIn(legacy, src)
        self.assertIn('"page_view"', src)
        self.assertIn('"data_fetch"', src)

    def test_browser_helper_uses_canonical_event_names(self):
        app_js = ROOT / "static" / "app.js"
        if app_js.exists():
            src = app_js.read_text()
            self.assertNotIn("webmcp_tool_call", src)
            self.assertIn("tool_call", src)

    @unittest.skipUnless(shutil.which("node"), "node not installed")
    def test_edge_rows_follow_standard_and_never_block(self):
        self.assertTrue(EDGE.exists())
        with tempfile.TemporaryDirectory() as td:
            shutil.copy(EDGE, Path(td) / "fn.mjs")
            script = Path(td) / "run.mjs"
            harness = NODE_HARNESS.replace("FI_EVENTS", BINDING).replace("free-inference", SITE)
            script.write_text(harness)
            proc = subprocess.run(["node", str(script)], cwd=td, capture_output=True, text=True, timeout=60)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            data = json.loads(proc.stdout.strip().splitlines()[-1])

        ev = data["pageView"]["event"]
        self.assertIsNotNone(ev, "expected a canonical row for an HTML page")
        self.assertEqual(len(ev["blobs"]), 18)
        self.assertEqual(len(ev["doubles"]), 4)
        self.assertEqual(ev["blobs"][0], "page_view")
        self.assertEqual(ev["blobs"][1] in ("edge", "api"), True)
        self.assertEqual(ev["blobs"][5], "browser")
        self.assertEqual(ev["blobs"][6], "chrome")
        self.assertEqual(ev["indexes"], ["browser"])
        self.assertEqual(ev["blobs"][8], "ref.example")
        self.assertNotIn("token=secret", json.dumps(ev))

        self.assertEqual(data["classes"]["browser"][:2], ["browser", "browser"])
        self.assertEqual(data["classes"]["agent"][:3], ["agent", "agent", "claude"])
        self.assertEqual(data["classes"]["cli"][:3], ["cli", "cli", "curl"])
        self.assertEqual(data["classes"]["bot"][:3], ["bot", "bot", "googlebot"])

        md = data["markdown"]
        self.assertIsNotNone(md, "expected a canonical row for markdown negotiation")
        self.assertEqual(md["blobs"][0], "data_fetch")
        self.assertEqual(md["blobs"][4], "markdown")

        self.assertTrue(data["missingBindingOk"], "missing Analytics Engine binding must not break serving")
        self.assertEqual(data["noKeyCaptureCount"], 0, "PostHog must be a no-op without POSTHOG_API_KEY")
        keyed = data["keyedCapture"]
        self.assertIsNotNone(keyed, "expected a PostHog capture when POSTHOG_API_KEY is set")
        self.assertTrue(keyed["url"].endswith("/capture/"))
        self.assertEqual(keyed["body"]["properties"]["site"], SITE)
        self.assertEqual(keyed["body"]["properties"]["$process_person_profile"], False)
        self.assertNotIn("203.0.113.7", json.dumps(keyed["body"]))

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
