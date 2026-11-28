const esc = s => String(s ?? "").replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

function modelRow(m) {
  return `<tr><td>${esc(m.name)}</td><td>${esc(m.cost)}</td><td>${esc(m.context)}</td>
    <td>${esc(m.rpm)}</td><td>${esc(m.tpm)}</td><td>${esc(m.rpd)}</td>
    <td>${esc(m.tpd)}</td><td>${esc(m.verified)}</td></tr>`;
}

function trackMcpCall(toolName, params) {
  if (typeof window.gtag === "function") {
    window.gtag("event", "webmcp_tool_call", {
      tool_name: toolName,
      search_query: params.query || "",
      provider_param: params.provider_name || params.provider || "",
      model_count: Array.isArray(params.model_names) ? params.model_names.length : undefined
    });
  }
}

const tools = {
  search_models: {
    name: "search_models",
    description: "Search free LLM models by keyword, minimum context length, provider name, or free tier type.",
    inputSchema: {
      type: "object",
      properties: {
        query: { type: "string", description: "Search query across model name or provider" },
        min_context_k: { type: "number", description: "Minimum context window in thousands (e.g. 128 for 128K+)" },
        provider: { type: "string", description: "Filter by provider name (partial or exact)" },
        free_type: { type: "string", description: "Filter by free tier type (e.g. 'Rate-limited free', 'Promo free (limited time)', 'Trial credits')" }
      }
    },
    execute: async (params = {}) => {
      trackMcpCall("search_models", params);
      const q = (params.query || "").toLowerCase();
      const pFilter = (params.provider || "").toLowerCase();
      const ftFilter = (params.free_type || "").toLowerCase();
      const minCtx = params.min_context_k || 0;
      const results = [];
      for (const prov of DATA.providers) {
        if (pFilter && !prov.name.toLowerCase().includes(pFilter)) continue;
        if (ftFilter && !prov.free_type.toLowerCase().includes(ftFilter)) continue;
        for (const m of prov.models) {
          const nameMatch = !q || m.name.toLowerCase().includes(q) || prov.name.toLowerCase().includes(q);
          let ctxNum = 0;
          if (typeof m.context_tokens === "number" && m.context_tokens > 0) {
            ctxNum = Math.round(m.context_tokens / 1000);
          } else {
            const rawCtx = String(m.context || "");
            if (!/\b(?:mb|gb|minutes?|hours?|seconds?|vram|ram|audio)\b/i.test(rawCtx)) {
              const clause = rawCtx.includes("/") && rawCtx.toLowerCase().includes("paid") ? rawCtx.split("/")[0] : rawCtx;
              const ctxMatch = clause.match(/(\d[\d,]*(?:\.\d+)?)\s*([KM])?/i);
              if (ctxMatch) {
                const n = parseFloat(ctxMatch[1].replace(/,/g, ""));
                const unit = (ctxMatch[2] || "").toUpperCase();
                ctxNum = unit === "M" ? Math.round(n * 1024) : (unit === "K" ? Math.round(n) : (n > 1000 ? Math.round(n / 1000) : n));
              }
            }
          }
          const passCtx = minCtx === 0 || ctxNum >= minCtx;
          if (nameMatch && passCtx) {
            results.push({
              provider: prov.name,
              free_type: prov.free_type,
              model: m.name,
              cost: m.cost,
              context: m.context,
              rpm: m.rpm,
              tpm: m.tpm,
              rpd: m.rpd,
              tpd: m.tpd,
              verified: m.verified
            });
          }
        }
      }
      return results;
    }
  },
  get_provider: {
    name: "get_provider",
    description: "Get comprehensive details and model inventory for a specific free inference provider.",
    inputSchema: {
      type: "object",
      properties: {
        provider_name: { type: "string", description: "Exact or partial provider name (e.g. 'Google', 'Groq', 'OpenRouter', 'OpenCode Zen')" }
      },
      required: ["provider_name"]
    },
    execute: async (params = {}) => {
      trackMcpCall("get_provider", params);
      const target = (params.provider_name || "").toLowerCase();
      const found = DATA.providers.find(p => p.name.toLowerCase().includes(target));
      if (!found) return { error: `Provider '${params.provider_name}' not found in catalog.` };
      return found;
    }
  },
  list_providers: {
    name: "list_providers",
    description: "List all free LLM inference providers with summary metadata, free tier type, and model counts.",
    inputSchema: {
      type: "object",
      properties: {
        free_type: { type: "string", description: "Optional filter by free tier type" }
      }
    },
    execute: async (params = {}) => {
      trackMcpCall("list_providers", params);
      const ft = (params.free_type || "").toLowerCase();
      return DATA.providers
        .filter(p => !ft || p.free_type.toLowerCase().includes(ft))
        .map(p => ({
          name: p.name,
          url: p.url,
          free_type: p.free_type,
          model_count: p.models.length,
          verified: p.verified,
          verified_method: p.verified_method,
          notes: p.notes
        }));
    }
  },
  compare_models: {
    name: "compare_models",
    description: "Compare rate limits and specs of specific models across providers.",
    inputSchema: {
      type: "object",
      properties: {
        model_names: { type: "array", items: { type: "string" }, description: "Array of model names to compare" }
      },
      required: ["model_names"]
    },
    execute: async (params = {}) => {
      trackMcpCall("compare_models", params);
      const names = (params.model_names || []).map(n => n.toLowerCase());
      const matches = [];
      for (const p of DATA.providers) {
        for (const m of p.models) {
          if (names.some(n => m.name.toLowerCase().includes(n) || n.includes(m.name.toLowerCase()))) {
            matches.push({
              provider: p.name,
              model: m.name,
              cost: m.cost,
              context: m.context,
              rpm: m.rpm,
              tpm: m.tpm,
              rpd: m.rpd,
              tpd: m.tpd,
              verified: m.verified
            });
          }
        }
      }
      return matches;
    }
  }
};

function registerWebMcp() {
  const mc = navigator.modelContext || window.modelContext || (typeof document !== "undefined" && document.modelContext);
  if (mc && typeof mc.registerTool === "function") {
    for (const tool of Object.values(tools)) {
      try {
        mc.registerTool({
          name: tool.name,
          description: tool.description,
          inputSchema: tool.inputSchema,
          execute: tool.execute,
          annotations: { readOnlyHint: true }
        });
      } catch (e) {
        console.warn("WebMCP registration failed:", tool.name, e);
      }
    }
  }
}

window.freeInferenceTools = tools;
window.webmcp = tools;
registerWebMcp();

const AM = {api_key:"API key", login:"Login", bundled:"Bundled"};
const plural = (n, one) => n + " " + one + (n === 1 ? "" : "s");

function isStaleProvider(p) {
  if (!p.verified || typeof DATA !== "object" || !DATA.providers) return false;
  const maxDate = DATA.verified || "";
  if (!maxDate || !/^\d{4}-\d{2}-\d{2}$/.test(p.verified)) return false;
  const diffDays = (Date.parse(maxDate) - Date.parse(p.verified)) / 86400000;
  return diffDays > 14;
}

function providerBadge(p) {
  if (p.dead || p.status === "deprecated") return ` <span class="dead">• deprecated</span>`;
  if (p.status === "deprecated_pending") return ` <span class="warn-tag">• review</span>`;
  if (isStaleProvider(p)) return ` <span class="warn-tag">• stale</span>`;
  return "";
}

function render(app) {
  const list = DATA.providers;
  let activeIdx = 0, filter = "", rows = [...list];
  const sidebar = document.createElement("div");
  sidebar.className = "sidebar";
  const panel = document.createElement("div");
  panel.className = "panel";
  app.append(sidebar, panel);

  sidebar.innerHTML = `<input id="filter" type="text" placeholder="Filter provider or model…" autocomplete="off">
    <div id="providers"></div>`;
  const providersEl = sidebar.querySelector("#providers");
  const filterEl = sidebar.querySelector("#filter");

  function drawSidebar() {
    rows = list.filter(p => !filter ||
      (p.name + " " + p.models.map(m => m.name).join(" ")).toLowerCase().includes(filter.toLowerCase()));
    providersEl.innerHTML = rows.map((p, i) => {
      const active = list.indexOf(p) === activeIdx ? " active" : "";
      const cardTag = p.card_required ? " · Card req." : "";
      return `<button class="prow${active}" data-i="${i}">
        <span class="pname"><img src="/logos/${esc(LOGOS[p.name])}" class="prow-logo" width="16" height="16" alt="" onerror="this.style.display='none'"> ${esc(p.name)}${providerBadge(p)}</span>
        <span class="pmeta">${esc(p.free_type)} · ${plural(p.models.length, "free model")} · ${esc(AM[p.access_method] || p.access_method)}${cardTag}</span></button>`;
    }).join("");
    providersEl.querySelectorAll(".prow").forEach(b =>
      b.addEventListener("click", () => { activeIdx = list.indexOf(rows[+b.dataset.i]); drawPanel(); drawSidebar(); }));
    if (!rows.length) providersEl.innerHTML = `<div class="empty">No match.</div>`;
  }

  function drawPanel() {
    const p = list[activeIdx];
    let advisory = "";
    if (p.dead || p.status === "deprecated") {
      advisory = `<div class="advisory-danger">Deprecated / Paywalled: ${esc(p.status_reason || "Upstream free tier discontinued across multiple checks.")}</div>`;
    } else if (p.status === "deprecated_pending") {
      advisory = `<div class="advisory-warn">Flagged for review: ${esc(p.status_reason || "Recent check flagged potential suspension or paywall — verify before relying on it.")}</div>`;
    } else if (isStaleProvider(p)) {
      advisory = `<div class="advisory-warn">Stale verification (${esc(p.verified)}): unconfirmed in recent runs — verify upstream limits directly.</div>`;
    }
    const cardChip = p.card_required ? `<span class="badge-card">Card required</span>` : `<span class="amchip">No card</span>`;
    const methodLabel = p.verified_method === "docs"
      ? "verified via official docs / Chrome agent"
      : "verified nightly via live feed/API";
    panel.innerHTML = `<div class="panel-head">
      <div class="provider-title-row">
        <img src="/logos/${esc(LOGOS[p.name])}" class="panel-logo" width="28" height="28" alt="" onerror="this.style.display='none'">
        <h2 style="display:inline;margin:0;">${esc(p.name)}</h2>
        <span class="ftype">${esc(p.free_type)}</span><span class="amchip">${esc(AM[p.access_method] || p.access_method)}</span>${cardChip}
      </div>
      <a class="purl" href="${esc(p.url)}" target="_blank" rel="noopener" style="display:inline-block;margin-top:4px;">${esc(p.url)}</a>
      <div class="pnotes">${esc(p.notes)}</div>
      <div class="pnotes"><strong>Last updated: ${esc(p.verified)}</strong> · ${methodLabel}</div>${advisory}
    </div>
    <div class="table-wrap"><table>
      <thead><tr><th data-k="name">Model</th><th data-k="cost">Cost</th><th data-k="context">Context</th>
      <th data-k="rpm">RPM</th><th data-k="tpm">TPM</th><th data-k="rpd">RPD</th>
      <th data-k="tpd">Day tokens</th><th data-k="verified">Verified</th></tr></thead>
      <tbody id="mtbody">${p.models.map(modelRow).join("")}</tbody>
    </table></div>`;

    let asc = true, lastKey = "";
    panel.querySelectorAll("th").forEach(th => th.addEventListener("click", () => {
      const k = th.dataset.k;
      if (lastKey === k) asc = !asc; else { lastKey = k; asc = true; }
      const ms = [...p.models].sort((a, b) =>
        String(a[k]).localeCompare(String(b[k]), undefined, { numeric: true }));
      if (!asc) ms.reverse();
      panel.querySelector("#mtbody").innerHTML = ms.map(modelRow).join("");
    }));
  }

  filterEl.addEventListener("input", () => { filter = filterEl.value.trim(); drawSidebar(); });
  drawSidebar(); drawPanel();
}

document.addEventListener("DOMContentLoaded", () => render(document.getElementById("app")));

const m = document.getElementById("about");
document.getElementById("aboutlink").addEventListener("click", e => { e.preventDefault(); m.classList.add("open"); });
m.querySelector(".close").addEventListener("click", () => m.classList.remove("open"));
m.addEventListener("click", e => { if (e.target === m) m.classList.remove("open"); });
document.addEventListener("keydown", e => { if (e.key === "Escape") m.classList.remove("open"); });
