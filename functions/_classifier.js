// Canonical Telemetry Standard v1 classifier (single source of truth).
// Mirrored 1:1 by lib/classifier.py; both are verified against fixtures/classifier_golden.json.
// Pure function of raw capture fields (ua, client_name, ip, host).

export const AUDIENCE_VALUES = ["human", "assistant", "indexer", "internal", "unknown"];
export const CLIENT_CLASSES = ["browser", "agent", "cli", "bot"];

const INTERNAL_UA_MARKERS = [
  "freeinference-engine", "freesandboxes-engine", "freedbs-engine", "freetraces-engine",
  "fdejobsboard-engine", "github-actions", "gh-action",
];
const INTERNAL_IP_RE = /^(127\.|::1$|10\.|192\.168\.|172\.(1[6-9]|2\d|3[01])\.)/i;

export const ASSISTANT_PATTERNS = [
  ["chatgpt-user", "ChatGPT-User", "openai"],
  ["claude-user", "Claude-User", "anthropic"],
  ["perplexity-user", "Perplexity-User", "perplexity"],
  ["exauser", "ExaUser", "exa"],
  ["duckassistbot", "DuckAssistBot", "duckduckgo"],
  ["meta-externalfetcher", "Meta-ExternalFetcher", "meta"],
  ["mistralai-user", "MistralAI-User", "mistral"],
  ["grok", "Grok/xAI", "xai"],
  ["claude-code", "Claude Code", "anthropic"],
  ["claudecode", "Claude Code", "anthropic"],
  ["opencode", "OpenCode", "opencode"],
  ["codex_cli", "Codex CLI", "openai"],
  ["codex-cli", "Codex CLI", "openai"],
  ["cursor-grokbot", "Cursor-GrokBot", "cursor"],
  ["muse-personalagent", "Muse-PersonalAgent", "meta"],
  ["freeapiscout", "FreeAPIScout", "internal"],
  ["hermes", "Hermes", "hermes"],
  ["pi/", "Pi Agent", "pi"],
  ["deepseek-harness", "deepseek-harness", "deepseek"],
];

export const INDEXER_AI_RAG = [
  ["oai-searchbot", "OAI-SearchBot", "openai"],
  ["perplexitybot", "PerplexityBot", "perplexity"],
  ["exasearchbot", "ExaSearchBot", "exa"],
  ["keenablebot", "KeenableBot", "keenable"],
  ["claude-searchbot", "Claude-SearchBot", "anthropic"],
  ["linkupbot", "LinkupBot", "linkup"],
  ["shapbot", "ShapBot", "parallel"],
  ["youbot", "YouBot", "you"],
  ["amazonbot", "Amazonbot", "amazon"],
  ["bravebot", "BraveBot", "brave"],
  ["duckassistbot", "DuckAssistBot", "duckduckgo"],
];
export const INDEXER_TRAINING = [
  ["gptbot", "GPTBot", "openai"],
  ["claudebot", "ClaudeBot", "anthropic"],
  ["ccbot", "CCBot", "commoncrawl"],
  ["bytespider", "Bytespider", "bytedance"],
  ["google-extended", "Google-Extended", "google"],
  ["reflectionbot", "Reflectionbot", "reflection"],
  ["meta-externalagent", "Meta-ExternalAgent", "meta"],
  ["diffbot", "Diffbot", "diffbot"],
];
export const INDEXER_SEARCH = [
  ["googlebot", "Googlebot", "google"],
  ["googleother", "GoogleOther", "google"],
  ["bingbot", "Bingbot", "bing"],
  ["applebot", "Applebot", "apple"],
  ["yandexbot", "YandexBot", "yandex"],
  ["duckduckbot", "DuckDuckBot", "duckduckgo"],
  ["baiduspider", "Baiduspider", "baidu"],
  ["petalbot", "PetalBot", "huawei"],
  ["sogou", "Sogou", "sogou"],
];

export const GENERIC_ASSISTANT = [
  ["chatgpt", "ChatGPT", "openai"],
  ["openai", "OpenAI", "openai"],
  ["gpt-", "OpenAI", "openai"],
  ["claude", "Claude", "anthropic"],
  ["anthropic", "Anthropic", "anthropic"],
  ["gemini", "Gemini", "google"],
  ["antigravity", "Antigravity", "google"],
  ["cursor", "Cursor", "cursor"],
  ["cline", "Cline", "cline"],
  ["windsurf", "Windsurf", "windsurf"],
  ["codex", "Codex", "openai"],
  ["copilot", "Copilot", "github"],
  ["langchain", "LangChain", "langchain"],
  ["llamaindex", "LlamaIndex", "llamaindex"],
];

export const BOT_MARKERS = [
  "bot", "crawl", "spider", "slurp", "headless", "scrape", "monitor", "checker",
  "scanner", "shodan", "censys", "facebookexternalhit", "discordbot", "slackbot",
  "preview", "archiver", "fetcher",
];
export const CLI_MARKERS = [
  ["curl", "curl"], ["wget", "wget"], ["httpie", "httpie"], ["python", "python"],
  ["requests", "python"], ["httpx", "python"], ["urllib", "python"], ["aiohttp", "python"],
  ["node-fetch", "node"], ["undici", "node"], ["axios", "node"], ["bun/", "bun"],
  ["deno", "deno"], ["go-http-client", "go"], ["java/", "java"], ["okhttp", "java"],
  ["ruby", "ruby"], ["php", "php"],
];
export const BROWSER_MARKERS = [
  ["edg/", "edge"], ["chrome", "chrome"], ["crios", "chrome"], ["chromium", "chrome"],
  ["firefox", "firefox"], ["fxios", "firefox"], ["safari", "safari"],
];

export function classifyClient(ua = "", client_name = "", ip = "", host = "") {
  const rawUa = ua === undefined || ua === null ? "" : String(ua);
  const u = `${rawUa} ${client_name || ""}`.toLowerCase();

  if (INTERNAL_UA_MARKERS.some((m) => u.includes(m)) || (ip && INTERNAL_IP_RE.test(String(ip)))) {
    return { audience: "internal", client_class: "bot", client_family: "internal", harness: "Internal" };
  }
  if (client_name) return { audience: "assistant", client_class: "agent", client_family: "mcp", harness: String(client_name).slice(0, 64) };
  for (const [key, harness, family] of ASSISTANT_PATTERNS) {
    if (u.includes(key)) return { audience: "assistant", client_class: "agent", client_family: family, harness };
  }
  if (u.includes("mcp") || u.includes("modelcontextprotocol")) {
    return { audience: "assistant", client_class: "agent", client_family: "mcp", harness: "MCP Client" };
  }
  for (const [key, harness, family] of INDEXER_AI_RAG) {
    if (u.includes(key)) return { audience: "indexer", client_class: "bot", client_family: family, harness };
  }
  for (const [key, harness, family] of INDEXER_TRAINING) {
    if (u.includes(key)) return { audience: "indexer", client_class: "bot", client_family: family, harness };
  }
  for (const [key, harness, family] of INDEXER_SEARCH) {
    if (u.includes(key)) return { audience: "indexer", client_class: "bot", client_family: family, harness };
  }
  for (const [key, harness, family] of GENERIC_ASSISTANT) {
    if (u.includes(key)) return { audience: "assistant", client_class: "agent", client_family: family, harness };
  }
  if (BOT_MARKERS.some((m) => u.includes(m))) {
    return { audience: "indexer", client_class: "bot", client_family: "other", harness: "Bot" };
  }
  for (const [key, harness] of CLI_MARKERS) {
    if (u.includes(key)) return { audience: "unknown", client_class: "cli", client_family: "cli", harness };
  }
  for (const [key, family] of BROWSER_MARKERS) {
    if (u.includes(key)) return { audience: "human", client_class: "browser", client_family: family, harness: "Browser" };
  }
  return { audience: "unknown", client_class: "bot", client_family: "other", harness: "Unknown" };
}
