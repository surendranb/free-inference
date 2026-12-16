# Free Inference

Free AI & LLM inference you can build with: an API key, a CLI login, or inference bundled inside a coding tool or builder. Speech-to-text, voice synthesis, code, vision, and reasoning. The test is whether you can ship an artifact you keep — code, an app, an audio file, a site, a design, an agent, a skill. Chat-only free tiers are excluded on purpose.

> **2026-12-16** · 50 providers · 426 models
> Interactive site: https://freeinference.dev · Agent summary: https://freeinference.dev/llms.txt · Machine data: https://freeinference.dev/data/providers.json (validate against https://freeinference.dev/data/schema.json)

### Quick Navigation & Machine Access

- 🤖 **Agent Skill (`SKILL.md`)**: [https://freeinference.dev/skill.md](https://freeinference.dev/skill.md) (install: `curl -fsSL https://freeinference.dev/skill.md -o ~/.agents/skills/free-inference/SKILL.md`)
- 📋 **OpenAI Catalog Endpoint**: `GET https://freeinference.dev/v1/models`
- 📡 **Changelog RSS/Atom Feed**: [https://freeinference.dev/feed.xml](https://freeinference.dev/feed.xml)
- 📬 **Weekly Dispatch (Newsletter)**: [https://freeinference.dev/newsletter/](https://freeinference.dev/newsletter/)
- 💳 **No Credit Card or Subscription**: [https://freeinference.dev/free-llm-api-no-credit-card/](https://freeinference.dev/free-llm-api-no-credit-card/)
- ⚡ **OpenAI-Compatible Drop-in Endpoints**: [https://freeinference.dev/free-openai-compatible-api/](https://freeinference.dev/free-openai-compatible-api/)
- 🛠 **Free Coding & Cursor / Cline Keys**: [https://freeinference.dev/free-coding-api/](https://freeinference.dev/free-coding-api/) · [https://freeinference.dev/free-cursor-api/](https://freeinference.dev/free-cursor-api/)
- 🧠 **Top Model Guides**: [DeepSeek V3.2](https://freeinference.dev/free-deepseek-api/) · [Llama 3.3 70B](https://freeinference.dev/free-llama-api/) · [Qwen 3.8](https://freeinference.dev/free-qwen-api/) · [Gemini 3.5 Flash-Lite](https://freeinference.dev/free-gemini-api/) · [GLM-5 / 4.7](https://freeinference.dev/free-glm-api/)

## Providers

| Provider | Access | Free tier | Notable models | Notes |
| --- | --- | --- | --- | --- |
| [Synap by Linkrra](https://synap402.com/ai/account.html) | api_key | Rate-limited free | qwen3-coder-30b | Synap provides a no-card free tier for qwen3-coder-30b through an OpenAI-compatible API, granting 100,000 tokens and 50 requests per day upon Google or email sign-in. |
| [OpenCode Zen](https://opencode.ai/v2/docs/console/models/) | api_key | Promo free (limited time) | Big Pickle, Tidepool Alpha Free, Seaglass Alpha Free, Iceman Free, DeepSeek V4.1 Flash 1214 Free, Flint 1.1 Free, +7 more | OpenCode Zen maintains a zero-cost promotional tier covering experimental open models across multiple modalities. |
| [OpenRouter](https://openrouter.ai/models?max_price=0) | api_key | Rate-limited free | meta/muse-ember-1.1:free, ~recursive/flint-latest:free, recursive/flint-v1.1:free, scaledown/toolcall:free, liquid/lfm-3-1.7b:free, nvidia/nemotron-3.5-super-vl:free, +11 more | OpenRouter offers permanently free models with flexible context windows, translating to 50 requests/day (1,000 requests/day with + purchased credits). No credit card required. |
| [Google AI Studio (Gemini API)](https://ai.google.dev/gemini-api/docs/rate-limits) | api_key | Rate-limited free | gemma-4-26b-a4b-it, gemma-4-31b-it, gemini-flash-latest, gemini-flash-lite-latest, gemini-2.5-flash, gemini-2.5-flash-lite, +11 more | Google AI Studio offers free model access with generous rate limits. Premium models like Gemini 4 Argon, Carbon, and Neon are excluded from the free tier. No credit card required. |
| [Groq](https://console.groq.com/docs/rate-limits) | api_key | Rate-limited free | llama-3.3-70b-versatile, llama-3.1-8b-instant, openai/gpt-oss-120b, openai/gpt-oss-20b, openai/gpt-oss-safeguard-20b, qwen/qwen3.8-27b, +6 more | Groq continues to offer free access to its models without requiring a payment method on the Free tier. |
| [Cerebras](https://inference-docs.cerebras.ai/support/rate-limits) | api_key | Trial credits | inkling-2-small, gpt-oss-120b, qwen-3.8-27b | Trial credits expire 30 days after issuance. Access remains inactive until a payment method is verified. |
| [Cloudflare Workers AI](https://developers.cloudflare.com/workers-ai/platform/limits) | api_key | Rate-limited free | @cf/meta/llama-3.3-70b-instruct-fp8-fast, @cf/deepseek-ai/deepseek-r1-distill-qwen-32b, @cf/qwen/qwen2.5-72b-instruct, @cf/meta/llama-3.1-8b-instruct, @cf/openai/whisper | Workers AI free inference tier remains fully active with default limits per task type and no credit card required. |
| [Mistral La Plateforme](https://docs.mistral.ai) | api_key | Rate-limited free | mistral-small-latest, codestral-latest | Mistral provides a rate-limited free tier on La Plateforme for developers evaluating frontier and open models. Access is available via direct API key upon account registration. |
| [SambaNova Cloud](https://cloud.sambanova.ai/apis) | api_key | Rate-limited free | gemma-4-31B-it, gpt-oss-120b | SambaNova Cloud provides a free developer tier when no payment method is linked, offering access to preview models like gemma-4-31B-it and gpt-oss-120b with rate limits of 20 RPM, 20 RPD, and 200,000 TPD. |
| [NVIDIA NIM (build.nvidia.com)](https://build.nvidia.com) | api_key | Trial credits | bigcode/starcoder2-15b, fastino/gliner2-pii, google/gemma-3-12b-it, google/gemma-3-4b-it, minimaxai/minimax-m3.1-flash, moonshotai/kimi-k3.1-pro, +28 more | NVIDIA NIM offers free trial credits across catalog models with no credit card required. |
| [Z.AI (Zhipu)](https://z.ai) | api_key | Rate-limited free | GLM-4.7-Flash, GLM-4.5-Flash, GLM-4.6V-Flash | Z.AI offers free API access to flash-tier models without requiring a credit card. |
| [DeepInfra](https://docs.deepinfra.com/account/rate-limits) | api_key | Trial credits | deepseek-ai/DeepSeek-V3.1, Qwen/Qwen3-32B, Qwen/Qwen2.5-72B-Instruct, zai-org/GLM-4.7 | DeepInfra offers $5 signup trial credit across available models with no credit card required. |
| [GitHub Copilot (Free)](https://github.com/features/copilot) | login | Rate-limited free | Auto model selection only | Copilot Free is restricted to individual developers without organizational or enterprise access, limited to 2000 completions per month, and excludes Copilot Chat skills in IDEs. |
| [Kiro (AWS)](https://kiro.dev/pricing) | login | Rate-limited free | Auto, Claude Sonnet 5.5, Claude Sonnet 5, Claude Sonnet 4.6, Claude Sonnet 4.5, Claude Haiku 5.5, +12 more | Claude Sonnet 4.0 is EOL. Free tier users are restricted to 50 credits/month and specific models; paid tiers now include a 500 trial credit offer for first-time upgrades. |
| [Trae (ByteDance)](https://www.trae.ai/pricing) | bundled | Rate-limited free | Frontier models (bundled, auto-selected) | Free tier provides auto-mode usage with a one-time allowance, 5,000 monthly autocompletions, and 2 concurrent cloud tasks. No payment method required. |
| [Bolt.new](https://support.bolt.new/account-and-subscription/tokens) | bundled | Rate-limited free | Frontier models (bundled, auto-selected) | Free tier includes up to 1,000,000 tokens per month with a 300,000 daily token cap, plus free hosting up to 10 GB bandwidth and 333,333 requests. No credit card required. |
| [Lovable](https://docs.lovable.dev/introduction/credits-and-usage) | bundled | Rate-limited free | Lovable Agent (Fable 5.1) | Free tier includes 5 daily build credits (capped at 30 per month) and a daily chat allowance. Additional usage requires upgrading to a paid plan. |
| [v0 (Vercel)](https://v0.app/docs/pricing) | bundled | Rate-limited free (Free Trial) | GPT-6 Luna, GPT-6.1 Sol, GPT-6 Astra | The platform now uses a credit-based system. New users receive a one-time $5 credit grant. Daily message limits are no longer the primary constraint for the Free plan, as usage is now deducted from credit balances. |
| [Kaggle Notebooks](https://www.kaggle.com/docs/efficient-gpu-usage) | login | Rate-limited free | Open-weight models you load (GPU runtime) | Phone verification is required to unlock accelerators and internet access; no credit card required. |
| [Hugging Face Spaces](https://huggingface.co/docs/hub/spaces-overview) | login | Rate-limited free | Any Hugging Face model you load (ZeroGPU), GLM-4.7-Flash | Hugging Face Spaces provides free hosting for up to 2 Gradio Spaces with ZeroGPU compute access for personal accounts in good standing. |
| [Cursor (Hobby)](https://cursor.com/pricing) | bundled | Rate-limited free | Grok 4.7, Grok 4.6, Grok 4.5, Composer 2.5 | Cursor provides a complimentary Free tier for developers subject to monthly request allowances and rate limits. Third-party models are unavailable on Free and Plus tiers. |
| [Windsurf](https://docs.windsurf.com/windsurf/accounts/usage) | bundled | Rate-limited free | SWE-2 Flash Medium, SWE-2, SWE-2.1 | Quota-based system providing daily and weekly usage allowances with specific promotional free periods for SWE model variants. |
| [Devin (Free)](https://devin.ai/pricing) | bundled | Rate-limited free | SWE-2 (Free), Limited models (auto-selected) | Devin Free tier offers a light quota, limited model availability, unlimited inline edits, and unlimited Tab completions. No credit card required. |
| [Qoder](https://docs.qoder.com/account/pricing) | bundled | Rate-limited free (Free Trial) | Qwen4-Max, Qwen3.8-Max, Qwen3.8-Flash, DeepSeek-V4-Pro, DeepSeek-Flash, GLM-5.3, +4 more | Account login required, no credit card required. Includes a 14-day Pro trial with 300 credits for new users, followed by ongoing access to basic models with daily and monthly limits. |
| [Antigravity CLI (Google)](https://antigravity.google/pricing) | login | Rate-limited free | Gemini 4 Hydrogen, Nano Banana 2 | Free tier is available via Google account authentication without a payment instrument, supporting Gemini 4 Hydrogen as the default model. |
| [Google Colab](https://research.google.com/colaboratory/faq.html) | login | Rate-limited free | google/gemini-3.8-flash, google/gemini-3.5-flash-lite, Gemini (AI features) + GPU for your code | Colab offers free hosted Jupyter notebook runtimes with shared resources and integrated Gemini AI features. No credit card required. |
| [Figma (Starter)](https://www.figma.com/pricing/) | bundled | Rate-limited free | Figma Make, The Figma agent, Code layers, Nano Banana 3, GPT 2.6 Flare, GPT 2.6 Image Sunburst, +6 more | Starter tier includes 150 AI credits/day and up to 500/month. No credit card required. |
| [Canva (Free)](https://www.canva.com/en/pricing/) | bundled | Rate-limited free | craft_v1_2k, lucid_origin, z_image_turbo | Canva Free users receive a recurring monthly shared AI allowance across standard and premium tools via user-authenticated OAuth flows. |
| [Framer (Free)](https://www.framer.com/pricing) | bundled | Rate-limited free | Framer Agents | 500 AI credits are provided monthly for workspaces without active subscriptions. No credit card is required to sign up. |
| [Replit (Starter)](https://docs.replit.com/help/pricing-and-plans) | bundled | Rate-limited free | Frontier models (bundled, auto-selected) | Starter plan is deprecated for new signups as of November 2026, but existing builders keep a limited Free Mode allowance. |
| [Kilo Gateway](https://kilo.ai/gateway) | api_key | Rate-limited free | upstage/solar-mini-4-5-free, google/lyria-4, scaledown/toolcall-fast:free, recursive/flint-v1.1:free, scaledown/toolcall:free, nvidia/nemotron-3.5-super-vl:free, +10 more | Kilo Gateway offers free models with standard rate limits. No credit card required. |
| [Nous Portal](https://portal.nousresearch.com/api-docs) | api_key | Rate-limited free | upstage/solar-mini-4-5:free | Nous Portal offers free models with 50 requests/minute and 500,000 tokens/minute. Free account registration required, no credit card required. |
| [Cohere](https://docs.cohere.com/docs/rate-limits) | api_key | Rate-limited free | Command A+, Command A Reasoning, Command A Translate, Command A Vision, Command A, Command R+, +4 more | Trial keys are limited to 1,000 API calls per month and 20 requests per minute per model. |
| [Requesty](https://www.requesty.ai/pricing) | api_key | Rate-limited free | nvidia/nemotron-3.5-lightning-30b-a3b, nvidia/nemotron-3-ultra-550b-a55b, nvidia/nemotron-3-nano-omni-30b-a3b-reasoning, google/gemma-4-31b-it | Requesty offers free models with 200 requests/day per account. Email registration required, no credit card required. |
| [OVHcloud AI Endpoints](https://www.ovhcloud.com/en/public-cloud/ai-endpoints/) | api_key | Rate-limited free | solaria-3, qwen-3-5-397b, nemotron3-nano-30b, qwen3-vl-30b-a3b, nvr-tts-es-es, olala-v1-0-summarise, +22 more | OVHcloud offers free playground testing and open-source models with keyless access, rate-limited to 2 requests per minute per IP. |
| [SiliconFlow](https://siliconflow.cn) | api_key | Trial credits | deepseek-ai/DeepSeek-R1, deepseek-ai/DeepSeek-V3, deepseek-ai/deepseek-vl2, Qwen/Qwen2.5-Coder-32B-Instruct, Qwen/QVQ-72B-Preview, stabilityai/stable-diffusion-xl-base-1.0 | SiliconFlow provides trial credits upon developer account registration applicable across various models. No credit card is required for signup. |
| [DeepSeek Platform](https://api-docs.deepseek.com) | api_key | Trial credits | deepseek-flash, deepseek-v4-pro | DeepSeek offers an initial free grant balance upon developer account registration. Users access production deepseek-chat and deepseek-reasoner endpoints via OpenAI-compatible APIs without immediate paid top-ups. The platform automatically exhausts the granted balance first before requiring paid credits or subscription upgrades. |
| [Braintrust](https://www.braintrust.dev/pricing) | api_key | Trial credits | deepseek-v4.1-flash, deepseek-v4-flash-0731, glm-5.3-flash, glm-5.2, kimi-k3, jev, +7 more | Starter plan includes 10 Braintrust credits per month ($1/credit value). No credit card required. |
| [Deepgram](https://deepgram.com/pricing) | api_key | Trial credits | nova-3, nova-2, flux, aura | Deepgram provides free trial credits upon registration, unlocking public speech-to-text and text-to-speech models with no credit card required upfront. |
| [AssemblyAI](https://www.assemblyai.com/pricing) | api_key | Trial credits | AssemblyAI-TTS-1, AssemblyAI-TTS-1.1, AssemblyAI-STT-3.7, Universal-2, AssemblyAI-STT-3.7-Realtime-Agent, AssemblyAI-STT-3.7-Realtime, +2 more | New accounts receive $50 in free credits. No credit card is required to sign up and start making requests. LLM Gateway usage is excluded from the free tier. |
| [Dots Studio](https://dots.ai) | api_key | Rate-limited free (Free Trial) | dots3-note-prev | Current free trial period with no mandatory credit card; billing will be announced in advance before resuming. |
| [Liquid AI](https://console.liquid.ai) | api_key | Trial credits | lfm3-1.7b, lfm3-vl-2b, lfm3-audio-2b, lfm3-omni-2b, lfm2.5-24b-a2b, d1.3-ultra, +3 more | Personal workspace starts with a one-time $2 trial credit, valid for 364 days with no card required initially. |
| [Speka](https://speka.me) | api_key | Trial credits | deepseek-ai/deepseek-v4-flash, deepseek-ai/deepseek-v4-pro, nvidia/nemotron-3-super-120b-a12b, nvidia/nemotron-3-nano-30b-a3b, nvidia/llama-3.3-nemotron-super-49b-v1.5, nvidia/nvidia-nemotron-nano-9b-v2, +21 more | Speka provides a $1 lifetime usage credit upon signup with a rate limit of 2 RPM without requiring a credit card. |
| [Alibaba DashScope (Bailian)](https://www.alibabacloud.com/help/en/model-studio/developer-reference/get-api-key) | api_key | Trial credits | Qwen3.8 Max, Qwen3.8 Flash, Qwen3.7 Plus, Qwen3.7 Max, Qwen3.7 Flash, Qwen3.6 Plus, +11 more | Alibaba Cloud Model Studio provides new user free token quotas upon account activation, with support for Token Plan and Coding Plan options. |
| [ModelScope](https://modelscope.cn/docs/api-inference) | api_key | Rate-limited free | deepseek-ai/DeepSeek-V4-Flash-0731, deepseek-ai/DeepSeek-V4-Pro, deepseek-ai/DeepSeek-V4-Pro-0813, deepseek-ai/DeepSeek-V4.1-Flash, deepseek-ai/DeepSeek-V4.1-Flash-1017, deepseek-ai/DeepSeek-V4.1-Flash-1214, +36 more | ModelScope offers free hosted inference for community models via OpenAI-compatible endpoints, subject to standard rate limits. |
| [AMD Developer Cloud](https://cloud.amd.com/) | api_key | Trial credits | MiniCPM5-2B, Qwen3.8 Flash Next, DeepSeek V4 Flash 0731, MiniCPM-V 4.7 1B, MiniCPM-V 4.7 35B-A3B, Qwen3.8 27B, +4 more | AMD Token Lab provides a 10-point complimentary budget per API key valid for 30 days with a rate limit of 20 RPM. No credit card required. |
| [InferX](https://model.inferx.net/endpoints) | api_key | Rate-limited free | deepseek-v4-flash-0731, deepseek-v4.1-flash, deepseek-v4.1-flash-1017, glm-5.3, glm-5.3-flash, Agents-A1, +6 more | InferX provides zero-cost inference endpoints for open models with instant sign-in key provisioning. |
| [Kimi For Coding (Moonshot AI)](https://www.kimi.ai/code/docs/en/kimi-code/models.html) | api_key | Rate-limited free | Kimi K3.1 Pro Highspeed, Kimi K3-256K, Kimi K3.1 Pro, Kimi K3, kimi-for-coding, Kimi For Coding HighSpeed | Moonshot AI provides free developer inference for Kimi K3 and coding models with context windows up to 1M tokens. Developers query OpenAI-compatible coding endpoints supporting deep reasoning and agentic workflows. Credentials are retrieved via the Kimi coding portal, subject to community rate limits and peak-period concurrency throttling. |
| [SCNet](https://www.scnet.cn) | api_key | Rate-limited free | Kimi K2.7 Code, Qwen3.8 Flash, MiniMax-M2.5, DeepSeek V4 Flash, DeepSeek V4 Pro 0813, GLM-5.3, +6 more | SCNet provides national high-performance computing open inference tokens for domestic LLMs including Qwen 3.8 and DeepSeek V4 Flash. Developers access OpenAI-compatible chat endpoints with up to 1M token context windows. Registration on the SCNet developer portal provisions API keys upon identity verification, subject to national computing quota rules. |
| [AIHubMix](https://aihubmix.com) | api_key | Promo free (limited time) | coding-glm-5-turbo-free, coding-glm-5.3-flash-free, coding-glm-5.3-free, coding-glm-5.4-free, coding-kim-3-free, gemini-3-flash-preview-free, +10 more | AIHubMix provides promotional zero-cost endpoints accessible via self-service sign-up without credit cards, subject to global limits. |

## Models (per provider)

### Synap by Linkrra

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| qwen3-coder-30b | $0 (100,000 tokens/day account allowance) | 98.3K | 10 | Not published | 50 | 100000 | 2026-12-16 |

### OpenCode Zen

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Big Pickle | $0 | Unknown | Unknown | Unknown | Unknown | Unknown | 2026-12-16 |
| Tidepool Alpha Free | $0 | 1M | Unknown | Unknown | Unknown | Unknown | 2026-12-16 |
| Seaglass Alpha Free | $0 | 1M | Unknown | Unknown | Unknown | Unknown | 2026-12-16 |
| Iceman Free | $0 | Unknown | Unknown | Unknown | Unknown | Unknown | 2026-12-16 |
| DeepSeek V4.1 Flash 1214 Free | $0 | Unknown | Not published | Not published | Not published | Not published | 2026-12-16 |
| Flint 1.1 Free | $0 | Unknown | Unknown | Unknown | Unknown | Unknown | 2026-12-16 |
| Hy4 flash Free | $0 | 1M | Unknown | Unknown | Unknown | Unknown | 2026-12-16 |
| MiMo-V2.6-Flash Free | $0 | Unknown | Unknown | Unknown | Unknown | Unknown | 2026-12-16 |
| Nemotron 3.5 Lightning Free | $0 | Unknown | Unknown | Unknown | Unknown | Unknown | 2026-12-16 |
| Nemotron 3.5 Super VL Free | $0 | Unknown | Unknown | Unknown | Unknown | Unknown | 2026-12-16 |
| Jev 1.13 Free | $0 | Unknown | Unknown | Unknown | Unknown | Unknown | 2026-12-16 |
| Muse Ember 1.1 Free | $0 | Unknown | Unknown | Unknown | Unknown | Unknown | 2026-12-16 |
| SubQ Savant 1.4 Free | $0 | 4M | Unknown | Unknown | Unknown | Unknown | 2026-12-16 |

### OpenRouter

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| meta/muse-ember-1.1:free | $0 | 1M | 20 | Provider-dependent | 50 (below $10 credits) / 1,000 ($10+ credits) | Not published | 2026-12-15 |
| ~recursive/flint-latest:free | $0 | 256K | 20 | Provider-dependent | 50 (below $10 credits) / 1,000 ($10+ credits) | Not published | 2026-12-15 |
| recursive/flint-v1.1:free | $0 | 256K | 20 | Provider-dependent | 50 (below $10 credits) / 1,000 ($10+ credits) | Not published | 2026-12-15 |
| scaledown/toolcall:free | $0 | 1.0M | 20 | Provider-dependent | 50 (below $10 credits) / 1,000 ($10+ credits) | Not published | 2026-12-15 |
| liquid/lfm-3-1.7b:free | $0 | 256K | 20 | Provider-dependent | 50 (below $10 credits) / 1,000 ($10+ credits) | Not published | 2026-12-15 |
| nvidia/nemotron-3.5-super-vl:free | $0 | 1.0M | 20 | Provider-dependent | 50 (below $10 credits) / 1,000 ($10+ credits) | Not published | 2026-12-15 |
| nvidia/nemotron-3.5-lightning:free | $0 | 1.0M | 20 | Provider-dependent | 50 (below $10 credits) / 1,000 ($10+ credits) | Not published | 2026-12-15 |
| nvidia/nemotron-3-ultra-550b-a55b:free | $0 | 1.0M | 20 | Provider-dependent | 50 (below $10 credits) / 1,000 ($10+ credits) | Not published | 2026-12-15 |
| nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free | $0 | 250K | 20 | Provider-dependent | 50 (below $10 credits) / 1,000 ($10+ credits) | Not published | 2026-12-15 |
| google/gemma-4-26b-a4b-it:free | $0 | 256K | 20 | Provider-dependent | 50 (below $10 credits) / 1,000 ($10+ credits) | Not published | 2026-12-15 |
| google/gemma-4-31b-it:free | $0 | 256K | 20 | Provider-dependent | 50 (below $10 credits) / 1,000 ($10+ credits) | Not published | 2026-12-15 |
| google/lyria-3-pro-preview | $0 | 1M | 20 | Provider-dependent | 50 (below $10 credits) / 1,000 ($10+ credits) | Not published | 2026-12-15 |
| google/lyria-3-clip-preview | $0 | 1M | 20 | Provider-dependent | 50 (below $10 credits) / 1,000 ($10+ credits) | Not published | 2026-12-15 |
| ~z-ai/glm-latest:free | $0 | 1M | 20 | Provider-dependent | 50 (below $10 credits) / 1,000 ($10+ credits) | Not published | 2026-12-15 |
| z-ai/glm-5.3:free | $0 | 1M | 20 | Provider-dependent | 50 (below $10 credits) / 1,000 ($10+ credits) | Not published | 2026-12-15 |
| scaledown/toolcall-fast:free | $0 | 97.7K | 20 | Provider-dependent | 50 (below $10 credits) / 1,000 ($10+ credits) | Not published | 2026-12-15 |
| google/lyria-4 | $0 | 1M | 20 | Provider-dependent | 50 (below $10 credits) / 1,000 ($10+ credits) | Not published | 2026-12-16 |

### Google AI Studio (Gemini API)

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| gemma-4-26b-a4b-it | $0 | 256K | 30 | 16K | 14.4K | Not published | 2026-12-16 |
| gemma-4-31b-it | $0 | 256K | 30 | 16K | 14.4K | Not published | 2026-12-16 |
| gemini-flash-latest | $0 | 1024K | Varies by account | Varies by account | Varies by account | Not published | 2026-12-16 |
| gemini-flash-lite-latest | $0 | 1024K | Varies by account | Varies by account | Varies by account | Not published | 2026-12-16 |
| gemini-2.5-flash | $0 | 1024K | Varies by account | Varies by account | Varies by account | Not published | 2026-12-16 |
| gemini-2.5-flash-lite | $0 | 1024K | Varies by account | Varies by account | Varies by account | Not published | 2026-12-16 |
| gemini-3-flash-preview | $0 | 1024K | Varies by account | Varies by account | Varies by account | Not published | 2026-12-16 |
| gemini-3.1-flash-lite-preview | $0 | 1024K | Varies by account | Varies by account | Varies by account | Not published | 2026-12-16 |
| gemini-3.1-flash-lite | $0 | 1024K | Varies by account | Varies by account | Varies by account | Not published | 2026-12-16 |
| gemini-3.5-flash | $0 | 1024K | Varies by account | Varies by account | Varies by account | Not published | 2026-12-16 |
| gemini-3.5-flash-lite | $0 | 1024K | Varies by account | Varies by account | Varies by account | Not published | 2026-12-16 |
| gemini-3.6-flash | $0 | 1024K | Varies by account | Varies by account | Varies by account | Not published | 2026-12-16 |
| gemini-3.7-flash | $0 | 1024K | Varies by account | Varies by account | Varies by account | Not published | 2026-12-16 |
| gemini-3.8-flash | $0 | 1024K | Varies by account | Varies by account | Varies by account | Not published | 2026-12-16 |
| gemini-4-hydrogen | $0 | 1024K | Varies by account | Varies by account | Not published | Not published | 2026-12-16 |
| gemini-4-live | $0 | 128K | Not set | 65000 | Not set | Not published | 2026-12-16 |
| gemini-4-live-translate | $0 | 16K | Not set | 20000 | Not set | Not published | 2026-12-16 |

### Groq

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| llama-3.3-70b-versatile | $0 | 131K | 30 | 12K | 1,000 | 100K tokens/day | 2026-12-16 |
| llama-3.1-8b-instant | $0 | 131K | 30 | 6K | 14,400 | 500K tokens/day | 2026-12-16 |
| openai/gpt-oss-120b | $0 | 131K | 10 | 8K | 1,000 | 200K tokens/day | 2026-12-16 |
| openai/gpt-oss-20b | $0 | 131K | 10 | 8K | 1,000 | 200K tokens/day | 2026-12-16 |
| openai/gpt-oss-safeguard-20b | $0 | 131K | 3 | 2K | 1,000 | 200K tokens/day | 2026-12-16 |
| qwen/qwen3.8-27b | $0 | 131K | 10 | 8K | 1,000 | 2M tokens/day | 2026-12-16 |
| meta-llama/llama-prompt-guard-2-22m | $0 | 512 | 10 | 15K | 14,400 | 500K tokens/day | 2026-12-16 |
| meta-llama/llama-prompt-guard-2-86m | $0 | 512 | 10 | 15K | 14,400 | 500K tokens/day | 2026-12-16 |
| whisper-large-v3-turbo | $0 | 100MB audio | 10 | 7.2K ASH | 2,000 | 28.8K ASD | 2026-12-16 |
| whisper-large-v3 | $0 | 100MB audio | 10 | 7.2K ASH | 2,000 | 28.8K ASD | 2026-12-16 |
| canopylabs/orpheus-v1-english | $0 | 4K | 10 | 1.2K | 100 | 3.6K ASD | 2026-12-16 |
| canopylabs/orpheus-arabic-saudi | $0 | 4K | 10 | 1.2K | 100 | 3.6K ASD | 2026-12-16 |

### Cerebras

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| inkling-2-small | $5 trial credits (30-day, card required) | 64k free / 262k paid | 15 | 30K (Uncached), 150K (Total) | Not published | Not published | 2026-12-16 |
| gpt-oss-120b | $5 trial credits (30-day, card required) | 65k free / 131k paid | 5 | 30K (Uncached), 90K (Total) | Not published | 1M tokens/day (per model) | 2026-12-16 |
| qwen-3.8-27b | $5 trial credits (30-day, card required) | 64k free / 128k paid | 300 | 150K (Uncached), 750K (Total) | Not published | 1M tokens/day (per model) | 2026-12-16 |

### Cloudflare Workers AI

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| @cf/meta/llama-3.3-70b-instruct-fp8-fast | $0 | 128K | 300 | Model-dependent | Not published | 10,000 neurons/day | 2026-12-16 |
| @cf/deepseek-ai/deepseek-r1-distill-qwen-32b | $0 | 128K | 300 | Model-dependent | Not published | 10,000 neurons/day | 2026-12-16 |
| @cf/qwen/qwen2.5-72b-instruct | $0 | 128K | 300 | Model-dependent | Not published | 10,000 neurons/day | 2026-12-16 |
| @cf/meta/llama-3.1-8b-instruct | $0 | 128K | 300 | Model-dependent | Not published | 10,000 neurons/day | 2026-12-16 |
| @cf/openai/whisper | $0 | 25MB audio | 720 | Model-dependent | Not published | 10,000 neurons/day | 2026-12-16 |

### Mistral La Plateforme

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| mistral-small-latest | $0 | 256K | 60 | 500K | Not published | Not published | 2026-12-11 |
| codestral-latest | $0 | 256K | 30 | 300K | Not published | Not published | 2026-12-11 |

### SambaNova Cloud

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| gemma-4-31B-it | $0 (free tier) | 131072 | 20 | Not published or limited to TPD quota bounds of 200000 tokens per day maximum free tier limits per model setup explicitly documented as TPD: 200000, RPD: 20, RPM: 20 across daily usage bounds if specified, or specific model TPD cap applies via provider rules where TPD is 200000 for free tier limits per model setup, but kept exact to doc terms or unknown if per-minute token metric is absent from per-minute table columns directly, though TPD is 200000 according to free tier docs table specification headers explicitly documented as TPD: 200000, RPD: 20, RPM: 20. Wait, mapping standard fields: rpd is &#x27;20&#x27;, rpm is &#x27;20&#x27;, tpd is &#x27;200000&#x27;. Let&#x27;s provide tpd: &#x27;200000&#x27; and rpd: &#x27;20&#x27; and rpm: &#x27;20&#x27;. Let&#x27;s make sure fields are exact strings: rpd: &#x27;20&#x27;, tpd: &#x27;200000&#x27;, rpm: &#x27;20&#x27;. Let&#x27;s revise context fields correctly based on docs or payload 131072 tokens or 128k = 131072 context length from payload or table info. Let&#x27;s provide exact strings: context: &#x27;131072&#x27;, rpm: &#x27;20&#x27;, rpd: &#x27;20&#x27;, tpd: &#x27;200000&#x27;. Wait, let&#x27;s keep it strictly parseable schema compliance. Let&#x27;s simplify per schema constraints, tpm is not in schema but rpd, rpm, tpd are supported string properties if desired, wait, schema only defines properties: name, cost, context, modality, rpd, rpm, tpd, tpm. Let&#x27;s pass rpm: &#x27;20&#x27;, rpd: &#x27;20&#x27;, tpd: &#x27;200000&#x27;. Let&#x27;s check fields: name, cost, context, modality, rpm, rpd, tpd. | 20 | 200000 | 2026-12-16 |
| gpt-oss-120b | $0 (free tier) | 131072 | 20 | Not published or limited to TPD quota bounds of 200000 tokens per day maximum free tier limits per model setup explicitly documented as TPD: 200000, RPD: 20, RPM: 20 across daily usage bounds if specified, or specific model TPD cap applies via provider rules where TPD is 200000 for free tier limits per model setup, but kept exact to doc terms or unknown if per-minute token metric is absent from per-minute table columns directly, though TPD is 200000 according to free tier docs table specification headers explicitly documented as TPD: 200000, RPD: 20, RPM: 20. Wait, mapping standard fields: rpd is &#x27;20&#x27;, rpm is &#x27;20&#x27;, tpd is &#x27;200000&#x27;. Let&#x27;s provide tpd: &#x27;200000&#x27; and rpd: &#x27;20&#x27; and rpm: &#x27;20&#x27;. Let&#x27;s make sure fields are exact strings: rpd: &#x27;20&#x27;, tpd: &#x27;200000&#x27;, rpm: &#x27;20&#x27;. Let&#x27;s revise context fields correctly based on docs or payload 131072 tokens or 128k = 131072 context length from payload or table info. Let&#x27;s provide exact strings: context: &#x27;131072&#x27;, rpm: &#x27;20&#x27;, rpd: &#x27;20&#x27;, tpd: &#x27;200000&#x27;. Wait, let&#x27;s keep it strictly parseable schema compliance. Let&#x27;s simplify per schema constraints, tpm is not in schema but rpd, rpm, tpd are supported string properties if desired, wait, schema only defines properties: name, cost, context, modality, rpd, rpm, tpd, tpm. Let&#x27;s pass rpm: &#x27;20&#x27;, rpd: &#x27;20&#x27;, tpd: &#x27;200000&#x27;. Let&#x27;s check fields: name, cost, context, modality, rpm, rpd, tpd. | 20 | 200000 | 2026-12-16 |

### NVIDIA NIM (build.nvidia.com)

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| bigcode/starcoder2-15b | $0 (trial credits) | Model-dependent | ~40 | Not published | Not published | Not published | 2026-12-16 |
| fastino/gliner2-pii | $0 (trial credits) | Model-dependent | ~40 | Not published | Not published | Not published | 2026-12-16 |
| google/gemma-3-12b-it | $0 (trial credits) | 128K | ~40 | Not published | Not published | Not published | 2026-12-16 |
| google/gemma-3-4b-it | $0 (trial credits) | 128K | ~40 | Not published | Not published | Not published | 2026-12-16 |
| minimaxai/minimax-m3.1-flash | $0 (trial credits) | 256K | ~40 | Not published | Not published | ~1,000 credits at signup (up to ~5,000) | 2026-12-16 |
| moonshotai/kimi-k3.1-pro | $0 (trial credits) | 1.0M | ~40 | Not published | Not published | Not published | 2026-12-16 |
| nvidia/ai-synthetic-video-detector | $0 (trial credits) | Model-dependent | ~40 | Not published | Not published | Not published | 2026-12-16 |
| nvidia/cosmos-reason2-8b | $0 (trial credits) | Model-dependent | ~40 | Not published | Not published | Not published | 2026-12-16 |
| nvidia/embed-qa-4 | $0 (trial credits) | 8K | ~40 | Not published | Not published | Not published | 2026-12-16 |
| nvidia/ising-calibration-1.5-31b | $0 (trial credits) | Model-dependent | ~40 | Not published | Not published | Not published | 2026-12-16 |
| nvidia/llama-3.1-nemoguard-8b-topic-control | $0 (trial credits) | 125K | ~40 | Not published | Not published | Not published | 2026-12-16 |
| nvidia/llama-3.1-nemotron-safety-guard-8b-v3 | $0 (trial credits) | 125K | ~40 | Not published | Not published | ~1,000 credits at signup (up to ~5,000) | 2026-12-16 |
| nvidia/llama-3.2-nemoretriever-1b-vlm-embed-v1 | $0 (trial credits) | 8K | ~40 | Not published | Not published | Not published | 2026-12-16 |
| nvidia/llama-3.2-nv-embedqa-1b-v1 | $0 (trial credits) | 8K | ~40 | Not published | Not published | Not published | 2026-12-16 |
| nvidia/nemotron-3-nano-omni-30b-a3b-reasoning | $0 (trial credits) | 250K | ~40 | Not published | Not published | Not published | 2026-12-16 |
| nvidia/nemotron-3-ultra-550b-a55b | $0 (trial credits) | 1.0M | ~40 | Not published | Not published | ~1,000 credits at signup (up to ~5,000) | 2026-12-16 |
| nvidia/nemotron-3.5-bolt-e4b | $0 (trial credits) | 125K | ~40 | Not published | Not published | Not published | 2026-12-16 |
| nvidia/nemotron-3.5-decision-8b | $0 (trial credits) | Model-dependent | ~40 | Not published | Not published | Not published | 2026-12-16 |
| nvidia/nemotron-3.5-content-safety | $0 (trial credits) | 125K | ~40 | Not published | Not published | ~1,000 credits at signup (up to ~5,000) | 2026-12-16 |
| nvidia/nemotron-3.5-embed-1b | $0 (trial credits) | 8K | ~40 | Not published | Not published | Not published | 2026-12-16 |
| nvidia/nemotron-3.5-embed-8b | $0 (trial credits) | 8K | ~40 | Not published | Not published | Not published | 2026-12-16 |
| nvidia/nemotron-3.5-lightning-30b-a3b | $0 (trial credits) | 256K | ~40 | Not published | Not published | ~1,000 credits at signup (up to ~5,000) | 2026-12-16 |
| nvidia/nemotron-3.5-super-vl-120b-a12b | $0 (trial credits) | 1M | ~40 | Not published | Not published | ~1,000 credits at signup (up to ~5,000) | 2026-12-16 |
| nvidia/nv-embedqa-mistral-7b-v2 | $0 (trial credits) | 32K | ~40 | Not published | Not published | Not published | 2026-12-16 |
| nvidia/nvclip | $0 (trial credits) | Model-dependent | ~40 | Not published | Not published | Not published | 2026-12-16 |
| nvidia/riva-translate-4b-instruct-v2 | $0 (trial credits) | Model-dependent | ~40 | Not published | Not published | Not published | 2026-12-16 |
| perplexity-ai/pplx-decider-v1.3 | $0 (trial credits) | Model-dependent | ~40 | Not published | Not published | Not published | 2026-12-16 |
| poolside/laguna-xs-2.1 | $0 (trial credits) | 256K | ~40 | Not published | Not published | ~1,000 credits at signup (up to ~5,000) | 2026-12-16 |
| qwen/qwen4-35b-a3b | $0 (trial credits) | Model-dependent | ~40 | Not published | Not published | Not published | 2026-12-16 |
| snowflake/arctic-embed-l | $0 (trial credits) | 512 | ~40 | Not published | Not published | Not published | 2026-12-16 |
| stepfun-ai/step-5-preview | $0 (trial credits) | 1M | ~40 | Not published | Not published | ~1,000 credits at signup (up to ~5,000) | 2026-12-16 |
| thinkingmachines/inkling-2-mini | $0 (trial credits) | Model-dependent | ~40 | Not published | Not published | Not published | 2026-12-16 |
| thinkingmachines/inkling-2-small | $0 (trial credits) | Model-dependent | ~40 | Not published | Not published | Not published | 2026-12-16 |
| z-ai/glm-5.3-flash | $0 (trial credits) | 1.0M | ~40 | Not published | Not published | ~1,000 credits at signup (up to ~5,000) | 2026-12-16 |

### Z.AI (Zhipu)

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| GLM-4.7-Flash | $0 | 203K | 3 (burst) | Not published | 1,000 | Not published | 2026-12-16 |
| GLM-4.5-Flash | $0 | 203K | 3 (burst) | Not published | 1,000 | Not published | 2026-12-16 |
| GLM-4.6V-Flash | $0 | 125K | 3 (burst) | Not published | 1,000 | Not published | 2026-12-16 |

### DeepInfra

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| deepseek-ai/DeepSeek-V3.1 | $0 (trial credits) | Model-dependent | ~60 (varies by model) | Not published | Not published | $5 signup credits | 2026-12-16 |
| Qwen/Qwen3-32B | $0 (trial credits) | Model-dependent | ~60 (varies by model) | Not published | Not published | $5 signup credits | 2026-12-16 |
| Qwen/Qwen2.5-72B-Instruct | $0 (trial credits) | Model-dependent | ~60 (varies by model) | Not published | Not published | $5 signup credits | 2026-12-16 |
| zai-org/GLM-4.7 | $0 (trial credits) | Model-dependent | ~60 (varies by model) | Not published | Not published | $5 signup credits | 2026-12-16 |

### GitHub Copilot (Free)

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Auto model selection only | $0 | Not published | Not published | Not published | Not published | Not published | 2026-12-16 |

### Kiro (AWS)

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Auto | $0 | Not published | Not published | Not published | Not published | Not published | 2026-12-16 |
| Claude Sonnet 5.5 | $0 | 1M | Not published | Not published | Not published | Not published | 2026-12-16 |
| Claude Sonnet 5 | $0 | Not published | Not published | Not published | Not published | Not published | 2026-12-16 |
| Claude Sonnet 4.6 | $0 | Not published | Not published | Not published | Not published | Not published | 2026-12-16 |
| Claude Sonnet 4.5 | $0 | 200K | Not published | Not published | Not published | Not published | 2026-12-16 |
| Claude Haiku 5.5 | $0 | 1M | Not published | Not published | Not published | Not published | 2026-12-16 |
| Claude Haiku 4.5 | $0 | Not published | Not published | Not published | Not published | Not published | 2026-12-16 |
| Claude Opus 5.5 | $0 | 1M | Not published | Not published | Not published | Not published | 2026-12-16 |
| Claude Opus 5 | $0 | 1M | Not published | Not published | Not published | Not published | 2026-12-16 |
| Claude Opus 4.8 | $0 | 1M | Not published | Not published | Not published | Not published | 2026-12-16 |
| Claude Opus 4.7 | $0 | Not published | Not published | Not published | Not published | Not published | 2026-12-16 |
| Claude Opus 4.6 | $0 | Not published | Not published | Not published | Not published | Not published | 2026-12-16 |
| Claude Opus 4.5 | $0 | Not published | Not published | Not published | Not published | Not published | 2026-12-16 |
| MiniMax M2.5 | $0 | 200K | Not published | Not published | Not published | Not published | 2026-12-16 |
| GLM-5 | $0 | 200K | Not published | Not published | Not published | Not published | 2026-12-16 |
| DeepSeek 3.2 | $0 | 128K | Not published | Not published | Not published | Not published | 2026-12-16 |
| MiniMax M2.1 | $0 | 200K | Not published | Not published | Not published | Not published | 2026-12-16 |
| Qwen3 Coder Next | $0 | 256K | Not published | Not published | Not published | Not published | 2026-12-16 |

### Trae (ByteDance)

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Frontier models (bundled, auto-selected) | $0 (one-time allowance, 5,000 autocompletions/month) | Not published | Not published | Not published | Not published | Not published | 2026-12-14 |

### Bolt.new

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Frontier models (bundled, auto-selected) | $0 | Dynamic project context | Unspecified | Unspecified | Unspecified | 300,000 tokens/day (1,000,000 tokens/month) | 2026-12-16 |

### Lovable

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Lovable Agent (Fable 5.1) | $0 (5 daily build credits, capped at 30/month) | Not specified | Not published | Not published | Not published | 5 daily build credits (capped at 30/month on Free plan) | 2026-12-16 |

### v0 (Vercel)

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| GPT-6 Luna | $0 | unspecified | Not published | Not published | 7 messages | Not published | 2026-12-16 |
| GPT-6.1 Sol | $0 | unspecified | Not published | Not published | 7 messages | Not published | 2026-12-16 |
| GPT-6 Astra | $0 | unspecified | Not published | Not published | 7 messages | Not published | 2026-12-16 |

### Kaggle Notebooks

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Open-weight models you load (GPU runtime) | $0 | Model-dependent (16 GB P100 / 2x16 GB T4 VRAM, 29 GB RAM) | N/A | N/A | N/A | 30 GPU hours/week (resets weekly) | 2026-12-16 |

### Hugging Face Spaces

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Any Hugging Face model you load (ZeroGPU) | $0 | Model-dependent (up to 96 GB VRAM; 60s default / 120s max GPU duration per call) | Rate-limited (queue-based) | Not specified | Rate-limited (queue-based) | 5 minutes GPU time / day | 2026-12-16 |
| GLM-4.7-Flash | $0 | 195.3K | Rate-limited (queue-based) | Not specified | Rate-limited (queue-based) | 5 minutes GPU time / day | 2026-12-16 |

### Cursor (Hobby)

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Grok 4.7 | $0 | 500k | Rate-limited | Rate-limited | Rate-limited | Rate-limited | 2026-12-16 |
| Grok 4.6 | $0 | 500k | Rate-limited | Rate-limited | Rate-limited | Rate-limited | 2026-12-16 |
| Grok 4.5 | $0 | 500k | Rate-limited | Rate-limited | Rate-limited | Rate-limited | 2026-12-16 |
| Composer 2.5 | $0 | Not specified | Rate-limited | Rate-limited | Rate-limited | Rate-limited | 2026-12-16 |

### Windsurf

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SWE-2 Flash Medium | $0 (Free with no end date on Pro, Max, and Teams plans) | Standard | Not specified | Not specified | Not specified | Not specified | 2026-12-16 |
| SWE-2 | $0 (Free with no end date on Pro, Max, and Teams plans) | Standard | Not specified | Not specified | Not specified | Not specified | 2026-12-16 |
| SWE-2.1 | $0 (Free with no end date on Pro, Max, and Teams plans) | Standard | Not specified | Not specified | Not specified | Not specified | 2026-12-16 |

### Devin (Free)

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SWE-2 (Free) | $0 | Not published | Light quota | Not published | Not published | Not published | 2026-12-16 |
| Limited models (auto-selected) | $0 | Not published | Light quota | Not published | Not published | Not published | 2026-12-16 |

### Qoder

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Qwen4-Max | $0 (subject to credits/basic limits) | Not published | Not published | Not published | Not published | Not published | 2026-12-16 |
| Qwen3.8-Max | $0 (subject to credits/basic limits) | Not published | Not published | Not published | Not published | Not published | 2026-12-16 |
| Qwen3.8-Flash | $0 (subject to credits/basic limits) | Not published | Not published | Not published | Not published | Not published | 2026-12-16 |
| DeepSeek-V4-Pro | $0 (subject to credits/basic limits) | Not published | Not published | Not published | Not published | Not published | 2026-12-16 |
| DeepSeek-Flash | $0 (subject to credits/basic limits) | Not published | Not published | Not published | Not published | Not published | 2026-12-16 |
| GLM-5.3 | $0 (subject to credits/basic limits) | Not published | Not published | Not published | Not published | Not published | 2026-12-16 |
| GLM-5.3-Flash | $0 (subject to credits/basic limits) | Not published | Not published | Not published | Not published | Not published | 2026-12-16 |
| Kimi-K3.1-Pro | $0 (subject to credits/basic limits) | Not published | Not published | Not published | Not published | Not published | 2026-12-16 |
| Kimi-K2.8-Preview | $0 (subject to credits/basic limits) | Not published | Not published | Not published | Not published | Not published | 2026-12-16 |
| MiniMax-M3.1-Flash | $0 (subject to credits/basic limits) | Not published | Not published | Not published | Not published | Not published | 2026-12-16 |

### Antigravity CLI (Google)

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Gemini 4 Hydrogen | $0 | Standard | N/A | N/A | Not published | Not published | 2026-12-16 |
| Nano Banana 2 | $0 | Standard | N/A | N/A | Not published | Not published | 2026-12-16 |

### Google Colab

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| google/gemini-3.8-flash | $0 | Not published | Not published | Not published | Not published | Not published | 2026-12-15 |
| google/gemini-3.5-flash-lite | $0 | Not published | Not published | Not published | Not published | Not published | 2026-12-15 |
| Gemini (AI features) + GPU for your code | $0 | Not published | Not published | Not published | Not published | Not published | 2026-12-15 |

### Figma (Starter)

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Figma Make | $0 (150 AI credits/day, up to 500/mo) | Not published | Not published | Not published | Not published | Not published | 2026-12-14 |
| The Figma agent | $0 (150 AI credits/day, up to 500/mo) | Not published | Not published | Not published | Not published | Not published | 2026-12-14 |
| Code layers | $0 (150 AI credits/day, up to 500/mo) | Not published | Not published | Not published | Not published | Not published | 2026-12-14 |
| Nano Banana 3 | $0 (7 credits/image) | Not published | Not published | Not published | Not published | Not published | 2026-12-14 |
| GPT 2.6 Flare | $0 (9 credits/image) | Not published | Not published | Not published | Not published | Not published | 2026-12-14 |
| GPT 2.6 Image Sunburst | $0 (10 credits/image) | Not published | Not published | Not published | Not published | Not published | 2026-12-14 |
| GPT-5.6 Terra | $0 (Variable credits) | Not published | Not published | Not published | Not published | Not published | 2026-12-14 |
| GPT-6.1 Sol | $0 (Variable credits) | Not published | Not published | Not published | Not published | Not published | 2026-12-14 |
| Claude Sonnet 4.5 | $0 (Variable credits) | Not published | Not published | Not published | Not published | Not published | 2026-12-14 |
| Claude Opus 5.5 | $0 (Variable credits) | Not published | Not published | Not published | Not published | Not published | 2026-12-14 |
| Gemini 3.8 Flash | $0 (Promo credits) | Not published | Not published | Not published | Not published | Not published | 2026-12-14 |
| Gemini 4 Argon | $0 (Variable credits) | Not published | Not published | Not published | Not published | Not published | 2026-12-14 |

### Canva (Free)

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| craft_v1_2k | $0 (via user-authenticated allowance) | 1-10,000 characters prompt, 1-12 input images | 20 req/min (user-auth) | unknown | Not published | Not published | 2026-12-15 |
| lucid_origin | $0 (via user-authenticated allowance) | 1-10,000 characters prompt | 20 req/min (user-auth) | unknown | Not published | Not published | 2026-12-15 |
| z_image_turbo | $0 (via user-authenticated allowance) | 1-10,000 characters prompt | 20 req/min (user-auth) | unknown | Not published | Not published | 2026-12-15 |

### Framer (Free)

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Framer Agents | $0 (500 AI credits / month) | Canvas-native web design, layout, styling, CMS, and copy generation | Not specified | Not specified | Not specified | 500 credits | 2026-12-16 |

### Replit (Starter)

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Frontier models (bundled, auto-selected) | $0 | Not published | Not published | Not published | Not published | Not published | 2026-12-16 |

### Kilo Gateway

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| upstage/solar-mini-4-5-free | $0 | 512K | 20 | Provider-dependent | Not published | Not published | 2026-12-16 |
| google/lyria-4 | $0 | 1M | 20 | Provider-dependent | Not published | Not published | 2026-12-16 |
| scaledown/toolcall-fast:free | $0 | 97.7K | 20 | Provider-dependent | Not published | Not published | 2026-12-16 |
| recursive/flint-v1.1:free | $0 | 256K | 20 | Provider-dependent | 200/day | Not published | 2026-12-16 |
| scaledown/toolcall:free | $0 | 1.0M | 20 | Provider-dependent | 200/day | Not published | 2026-12-16 |
| nvidia/nemotron-3.5-super-vl:free | $0 | 1.0M | 20 | Provider-dependent | 200/day | Not published | 2026-12-16 |
| ~z-ai/glm-latest:free | $0 | 1M | 20 | Provider-dependent | Not published | Not published | 2026-12-16 |
| z-ai/glm-5.3:free | $0 | 1M | 20 | Provider-dependent | Not published | Not published | 2026-12-16 |
| nvidia/nemotron-3.5-lightning:free | $0 | 1.0M | 20 | Provider-dependent | 200/day | Not published | 2026-12-16 |
| nvidia/nemotron-3-ultra-550b-a55b:free | $0 | 1.0M | 20 | Provider-dependent | Not published | Not published | 2026-12-16 |
| nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free | $0 | 250K | 20 | Provider-dependent | Not published | Not published | 2026-12-16 |
| google/lyria-3-pro-preview | $0 | 1M | 20 | Provider-dependent | 200/day | Not published | 2026-12-16 |
| google/lyria-3-clip-preview | $0 | 1M | 20 | Provider-dependent | 200/day | Not published | 2026-12-16 |
| quiverai/arrow-2.5 | $0 | 128K | 20 | Provider-dependent | Not published | Not published | 2026-12-16 |
| subquadratic/subq-savant-1.4 | $0 | 4M | 20 | Provider-dependent | Not published | Not published | 2026-12-16 |
| stealth/glyph-cluster | $0 | 250K | 20 | Provider-dependent | 200/day | Not published | 2026-12-16 |

### Nous Portal

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| upstage/solar-mini-4-5:free | $0 | 512K | 50 | 500K | Not published | Not published | 2026-12-16 |

### Cohere

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Command A+ | $0 | 128k | 20 | N/A | N/A | N/A | 2026-12-16 |
| Command A Reasoning | $0 | 256k | 20 | N/A | N/A | N/A | 2026-12-16 |
| Command A Translate | $0 | 8k | 20 | Not published | Not published | Not published | 2026-12-16 |
| Command A Vision | $0 | 128k | 20 | Not published | Not published | Not published | 2026-12-16 |
| Command A | $0 | 256k | 20 | Not published | Not published | Not published | 2026-12-16 |
| Command R+ | $0 | 128k | 20 | N/A | N/A | N/A | 2026-12-16 |
| Command R | $0 | 128k | 20 | N/A | N/A | N/A | 2026-12-16 |
| Command R7B | $0 | 128k | 20 | N/A | N/A | N/A | 2026-12-16 |
| North Mini Code | $0 | 256k | 20 | N/A | N/A | N/A | 2026-12-16 |
| North Small Translate | $0 | 16k | 20 | N/A | N/A | N/A | 2026-12-16 |

### Requesty

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| nvidia/nemotron-3.5-lightning-30b-a3b | $0 | 1M | Not published | Not published | 200/day shared | Not published | 2026-12-16 |
| nvidia/nemotron-3-ultra-550b-a55b | $0 | 1M | Not published | Not published | 200/day shared | Not published | 2026-12-16 |
| nvidia/nemotron-3-nano-omni-30b-a3b-reasoning | $0 | 128K | Not published | Not published | 200/day shared | Not published | 2026-12-16 |
| google/gemma-4-31b-it | $0 | 256K | Not published | Not published | 200/day shared | Not published | 2026-12-16 |

### OVHcloud AI Endpoints

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| solaria-3 | $0 | Model-dependent | 2/min per IP | Not published | Not published | Not published | 2026-12-16 |
| qwen-3-5-397b | $0 | Model-dependent | 2/min per IP | Not published | Not published | Not published | 2026-12-16 |
| nemotron3-nano-30b | $0 | Model-dependent | 2/min per IP | Not published | Not published | Not published | 2026-12-16 |
| qwen3-vl-30b-a3b | $0 | Model-dependent | 2/min per IP | Not published | Not published | Not published | 2026-12-16 |
| nvr-tts-es-es | $0 | Model-dependent | 2/min per IP | Not published | Not published | Not published | 2026-12-16 |
| olala-v1-0-summarise | $0 | Model-dependent | 2/min per IP | Not published | Not published | Not published | 2026-12-16 |
| clef-flash | $0 | Model-dependent | 2/min per IP | Not published | Not published | Not published | 2026-12-16 |
| gpt-oss-20b | $0 | Model-dependent | 2/min per IP | Not published | Not published | Not published | 2026-12-16 |
| nvr-tts-it-it | $0 | Model-dependent | 2/min per IP | Not published | Not published | Not published | 2026-12-16 |
| qwen-3-5-9b | $0 | Model-dependent | 2/min per IP | Not published | Not published | Not published | 2026-12-16 |
| qwen-3-8-27b | $0 | Model-dependent | 2/min per IP | Not published | Not published | Not published | 2026-12-16 |
| olala-v1-0-translate | $0 | 8K | 2/min per IP | Not published | Not published | Not published | 2026-12-16 |
| whisper-large-v3 | $0 | Model-dependent | 2/min per IP | Not published | Not published | Not published | 2026-12-16 |
| qwen3-6-35b-a3b | $0 | Model-dependent | 2/min per IP | Not published | Not published | Not published | 2026-12-16 |
| deepseek-v4-1-flash-1017 | $0 | Model-dependent | 2/min per IP | Not published | Not published | Not published | 2026-12-16 |
| laguna-xs-2-1 | $0 | Model-dependent | 2/min per IP | Not published | Not published | Not published | 2026-12-16 |
| qwen-guard-gen-8b | $0 | 32K | 2/min per IP | Not published | Not published | Not published | 2026-12-16 |
| olala-v1-0-mini-7a1b | $0 | Model-dependent | 2/min per IP | Not published | Not published | Not published | 2026-12-16 |
| mistral-small-3-2-24b-instruct-2506 | $0 | Model-dependent | 2/min per IP | Not published | Not published | Not published | 2026-12-16 |
| nvr-tts-de-de | $0 | Model-dependent | 2/min per IP | Not published | Not published | Not published | 2026-12-16 |
| nvr-tts-en-us | $0 | Model-dependent | 2/min per IP | Not published | Not published | Not published | 2026-12-16 |
| nemotron3-omni-30b | $0 | Model-dependent | 2/min per IP | Not published | Not published | Not published | 2026-12-16 |
| whisper-large-v3-turbo | $0 | Model-dependent | 2/min per IP | Not published | Not published | Not published | 2026-12-16 |
| gemma-4-26b-a4b | $0 | Model-dependent | 2/min per IP | Not published | Not published | Not published | 2026-12-16 |
| qwen3-embedding-8b | $0 | Model-dependent | 2/min per IP | Not published | Not published | Not published | 2026-12-16 |
| gpt-oss-120b | $0 | Model-dependent | 2/min per IP | Not published | Not published | Not published | 2026-12-16 |
| qwen-guard-gen-06b | $0 | 32K | 2/min per IP | Not published | Not published | Not published | 2026-12-16 |
| bge-m3 | $0 | Model-dependent | 2/min per IP | Not published | Not published | Not published | 2026-12-16 |

### SiliconFlow

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| deepseek-ai/DeepSeek-R1 | $0 (trial credits) | 64k | N/A | N/A | Not published | Not published | 2026-12-16 |
| deepseek-ai/DeepSeek-V3 | $0 (trial credits) | 64k | N/A | N/A | Not published | Not published | 2026-12-16 |
| deepseek-ai/deepseek-vl2 | $0 (trial credits) | 64k | N/A | N/A | Not published | Not published | 2026-12-16 |
| Qwen/Qwen2.5-Coder-32B-Instruct | $0 (trial credits) | 32k | N/A | N/A | Not published | Not published | 2026-12-16 |
| Qwen/QVQ-72B-Preview | $0 (trial credits) | 32k | N/A | N/A | Not published | Not published | 2026-12-16 |
| stabilityai/stable-diffusion-xl-base-1.0 | $0 (trial credits) | N/A | N/A | N/A | Not published | Not published | 2026-12-16 |

### DeepSeek Platform

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| deepseek-flash | $0 (granted balance) | 1M | Not published | Not published | Not published | Not published | 2026-12-14 |
| deepseek-v4-pro | $0 (granted balance) | 1M | Not published | Not published | Not published | Not published | 2026-12-14 |

### Braintrust

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| deepseek-v4.1-flash | $0 (10 Braintrust credits/mo) | 128K | Not published | Not published | Not published | Not published | 2026-12-16 |
| deepseek-v4-flash-0731 | $0 (10 Braintrust credits/mo) | 128K | Not published | Not published | Not published | Not published | 2026-12-16 |
| glm-5.3-flash | $0 (10 Braintrust credits/mo) | 128K | Not published | Not published | Not published | Not published | 2026-12-16 |
| glm-5.2 | $0 (10 Braintrust credits/mo) | 128K | Not published | Not published | Not published | Not published | 2026-12-16 |
| kimi-k3 | $0 (10 Braintrust credits/mo) | 128K | Not published | Not published | Not published | Not published | 2026-12-16 |
| jev | $0 (10 Braintrust credits/mo) | 256K | Not published | Not published | Not published | Not published | 2026-12-16 |
| gpt-6-luna | $0 (10 Braintrust credits/mo) | 128K | Not published | Not published | Not published | Not published | 2026-12-16 |
| gpt-6-sol | $0 (10 Braintrust credits/mo) | 128K | Not published | Not published | Not published | Not published | 2026-12-16 |
| gpt-6.1-sol | $0 (10 Braintrust credits/mo) | 128K | Not published | Not published | Not published | Not published | 2026-12-16 |
| gpt-6-astra | $0 (10 Braintrust credits/mo) | 128K | Not published | Not published | Not published | Not published | 2026-12-16 |
| gpt-5.6-luna | $0 (10 Braintrust credits/mo) | 128K | Not published | Not published | Not published | Not published | 2026-12-16 |
| gpt-5.6-terra | $0 (10 Braintrust credits/mo) | 128K | Not published | Not published | Not published | Not published | 2026-12-16 |
| gpt-5.6-sol | $0 (10 Braintrust credits/mo) | 128K | Not published | Not published | Not published | Not published | 2026-12-16 |

### Deepgram

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| nova-3 | $0 (trial credits) | N/A | 150 (streaming) | N/A | N/A | N/A | 2026-12-16 |
| nova-2 | $0 (trial credits) | N/A | 150 (streaming) | N/A | N/A | N/A | 2026-12-16 |
| flux | $0 (trial credits) | N/A | 150 (streaming) | N/A | N/A | N/A | 2026-12-16 |
| aura | $0 (trial credits) | N/A | 45 (streaming) | N/A | N/A | N/A | 2026-12-16 |

### AssemblyAI

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AssemblyAI-TTS-1 | $0 (trial credits) | Unknown | Not published | Not published | Not published | Not published | 2026-12-16 |
| AssemblyAI-TTS-1.1 | $0 (trial credits) | Unknown | Not published | Not published | Not published | Not published | 2026-12-16 |
| AssemblyAI-STT-3.7 | $0 (trial credits) | Unknown | Not published | Not published | Not published | 43000 minutes | 2026-12-16 |
| Universal-2 | $0 (trial credits) | Unknown | Not published | Not published | Not published | Not published | 2026-12-16 |
| AssemblyAI-STT-3.7-Realtime-Agent | $0 (trial credits) | Unknown | Not published | Not published | Not published | Not published | 2026-12-16 |
| AssemblyAI-STT-3.7-Realtime | $0 (trial credits) | Unknown | Not published | Not published | Not published | Not published | 2026-12-16 |
| Universal-3.6 Pro Realtime | $0 (trial credits) | Unknown | Not published | Not published | Not published | Not published | 2026-12-16 |
| Dictation API | $0 (trial credits) | Unknown | Not published | Not published | Not published | Not published | 2026-12-16 |

### Dots Studio

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| dots3-note-prev | $0 (free trial) | 524288 | 60 | 1500000 | Not published | Not published | 2026-12-12 |

### Liquid AI

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| lfm3-1.7b | $0 (trial) | 262,144 | Published on portal | Not published | Not published | Not published | 2026-12-16 |
| lfm3-vl-2b | $0 (trial) | 128,000 | Published on portal | Not published | Not published | Not published | 2026-12-16 |
| lfm3-audio-2b | $0 (trial) | 32,768 | Published on portal | Not published | Not published | Not published | 2026-12-16 |
| lfm3-omni-2b | $0 (trial) | 32,768 | Published on portal | Not published | Not published | Not published | 2026-12-16 |
| lfm2.5-24b-a2b | $0 (trial) | 131,072 | Published on portal | Not published | Not published | Not published | 2026-12-16 |
| d1.3-ultra | $0 (trial) | 65,536 | Published on portal | Not published | Not published | Not published | 2026-12-16 |
| d1.3 | $0 (trial) | 65,536 | Published on portal | Not published | Not published | Not published | 2026-12-16 |
| d1.2-ultra | $0 (trial) | 65,536 | Published on portal | Not published | Not published | Not published | 2026-12-16 |
| d1.2 | $0 (trial) | 65,536 | Published on portal | Not published | Not published | Not published | 2026-12-16 |

### Speka

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| deepseek-ai/deepseek-v4-flash | $0 (lifetime credit allowance) | Model-dependent | 2 | Not published | Not published | Not published | 2026-12-01 |
| deepseek-ai/deepseek-v4-pro | $0 (lifetime credit allowance) | Model-dependent | 2 | Not published | Not published | Not published | 2026-12-01 |
| nvidia/nemotron-3-super-120b-a12b | $0 (lifetime credit allowance) | Model-dependent | 2 | Not published | Not published | Not published | 2026-12-01 |
| nvidia/nemotron-3-nano-30b-a3b | $0 (lifetime credit allowance) | Model-dependent | 2 | Not published | Not published | Not published | 2026-12-01 |
| nvidia/llama-3.3-nemotron-super-49b-v1.5 | $0 (lifetime credit allowance) | Model-dependent | 2 | Not published | Not published | Not published | 2026-12-01 |
| nvidia/nvidia-nemotron-nano-9b-v2 | $0 (lifetime credit allowance) | Model-dependent | 2 | Not published | Not published | Not published | 2026-12-01 |
| nvidia/nemotron-3-ultra-550b-a55b | $0 (lifetime credit allowance) | Model-dependent | 2 | Not published | Not published | Not published | 2026-12-01 |
| meta/llama-3.3-70b-instruct | $0 (lifetime credit allowance) | Model-dependent | 2 | Not published | Not published | Not published | 2026-12-01 |
| meta/llama-3.1-8b-instruct | $0 (lifetime credit allowance) | Model-dependent | 2 | Not published | Not published | Not published | 2026-12-01 |
| meta/llama-3.2-3b-instruct | $0 (lifetime credit allowance) | Model-dependent | 2 | Not published | Not published | Not published | 2026-12-01 |
| mistralai/mistral-nemotron | $0 (lifetime credit allowance) | Model-dependent | 2 | Not published | Not published | Not published | 2026-12-01 |
| mistralai/mistral-medium-3.5-128b | $0 (lifetime credit allowance) | Model-dependent | 2 | Not published | Not published | Not published | 2026-12-01 |
| z-ai/glm-5.2 | $0 (lifetime credit allowance) | Model-dependent | 2 | Not published | Not published | Not published | 2026-12-01 |
| minimaxai/minimax-m3 | $0 (lifetime credit allowance) | Model-dependent | 2 | Not published | Not published | Not published | 2026-12-01 |
| stepfun-ai/step-3.7-flash | $0 (lifetime credit allowance) | Model-dependent | 2 | Not published | Not published | Not published | 2026-12-01 |
| openai/gpt-oss-120b | $0 (lifetime credit allowance) | Model-dependent | 2 | Not published | Not published | Not published | 2026-12-01 |
| openai/gpt-oss-20b | $0 (lifetime credit allowance) | Model-dependent | 2 | Not published | Not published | Not published | 2026-12-01 |
| poolside/laguna-xs-2.1 | $0 (lifetime credit allowance) | Model-dependent | 2 | Not published | Not published | Not published | 2026-12-01 |
| meta/llama-3.2-90b-vision-instruct | $0 (lifetime credit allowance) | Model-dependent | 2 | Not published | Not published | Not published | 2026-12-01 |
| nvidia/nemotron-nano-12b-v2-vl | $0 (lifetime credit allowance) | Model-dependent | 2 | Not published | Not published | Not published | 2026-12-01 |
| meta/llama-3.2-11b-vision-instruct | $0 (lifetime credit allowance) | Model-dependent | 2 | Not published | Not published | Not published | 2026-12-01 |
| nvidia/nv-embedqa-e5-v5 | $0 (lifetime credit allowance) | Model-dependent | 2 | Not published | Not published | Not published | 2026-12-01 |
| nvidia/llama-nemotron-embed-1b-v2 | $0 (lifetime credit allowance) | Model-dependent | 2 | Not published | Not published | Not published | 2026-12-01 |
| nvidia/nemotron-3-embed-1b | $0 (lifetime credit allowance) | Model-dependent | 2 | Not published | Not published | Not published | 2026-12-01 |
| nvidia/nv-embed-v1 | $0 (lifetime credit allowance) | Model-dependent | 2 | Not published | Not published | Not published | 2026-12-01 |
| black-forest-labs/flux.1-dev | $0 (lifetime credit allowance) | Model-dependent | 2 | Not published | Not published | Not published | 2026-12-01 |
| black-forest-labs/flux.1-schnell | $0 (lifetime credit allowance) | Model-dependent | 2 | Not published | Not published | Not published | 2026-12-01 |

### Alibaba DashScope (Bailian)

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Qwen3.8 Max | $0 (promo free tokens) | 1.0M | 60 | Not published | Free tier token grant | Not published | 2026-12-16 |
| Qwen3.8 Flash | $0 (promo free tokens) | 1.0M | 60 | Not published | Free tier token grant | Not published | 2026-12-16 |
| Qwen3.7 Plus | $0 (promo free tokens) | 1.0M | 60 | Not published | Free tier token grant | Not published | 2026-12-16 |
| Qwen3.7 Max | $0 (promo free tokens) | 1.0M | 60 | Not published | Free tier token grant | Not published | 2026-12-16 |
| Qwen3.7 Flash | $0 (promo free tokens) | 1.0M | 60 | Not published | Not published | Not published | 2026-12-16 |
| Qwen3.6 Plus | $0 (promo free tokens) | 1.0M | 60 | Not published | Free tier token grant | Not published | 2026-12-16 |
| Qwen3.6 Flash | $0 (promo free tokens) | 1.0M | 60 | Not published | Free tier token grant | Not published | 2026-12-16 |
| DeepSeek V4 Pro | $0 (promo free tokens) | 1.0M | 60 | Not published | Free tier token grant | Not published | 2026-12-16 |
| DeepSeek V4.1 Flash 1017 | $0 (promo free tokens) | 1.0M | 60 | Not published | Free tier token grant | Not published | 2026-12-16 |
| GLM-5.3 | $0 (promo free tokens) | 1.0M | 60 | Not published | Free tier token grant | Not published | 2026-12-16 |
| MiniMax-M2.5 | $0 (promo free tokens) | 192K | 60 | Not published | Free tier token grant | Not published | 2026-12-16 |
| Kimi K2.7 Code | $0 (promo free tokens) | 256K | 60 | Not published | Free tier token grant | Not published | 2026-12-16 |
| Kimi K2.6 | $0 (promo free tokens) | 256K | 60 | Not published | Free tier token grant | Not published | 2026-12-16 |
| Wan2.7 Image | $0 (promo free tokens) | 8K | 60 | Not published | Free tier token grant | Not published | 2026-12-16 |
| Wan2.7 Image Pro | $0 (promo free tokens) | 8K | 60 | Not published | Free tier token grant | Not published | 2026-12-16 |
| Qwen Image 2.0 | $0 (promo free tokens) | 8K | 60 | Not published | Free tier token grant | Not published | 2026-12-16 |
| Qwen Image 2.0 Pro | $0 (promo free tokens) | 8K | 60 | Not published | Free tier token grant | Not published | 2026-12-16 |

### ModelScope

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| deepseek-ai/DeepSeek-V4-Flash-0731 | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-16 |
| deepseek-ai/DeepSeek-V4-Pro | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-16 |
| deepseek-ai/DeepSeek-V4-Pro-0813 | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-16 |
| deepseek-ai/DeepSeek-V4.1-Flash | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-16 |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-16 |
| deepseek-ai/DeepSeek-V4.1-Flash-1214 | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-16 |
| early-access/EA-29B-A4B | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-16 |
| MedAIBase/AntAngelMed | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-16 |
| meituan-longcat/LongCat-Flash-Lite | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-16 |
| MiniMax/MiniMax-M1-80k | $0 | 80K | 30 | Not published | Not published | Not published | 2026-12-16 |
| MiniMax/MiniMax-M3 | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-16 |
| mistralai/Mistral-Large-Instruct-2407 | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-16 |
| moonshotai/Kimi-K3.1-Pro | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-16 |
| MusePublic/Qwen-Image-Edit | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-16 |
| nex-agi/Nex-N2.5-mini | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-16 |
| nex-agi/Nex-N2.5-Pro | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-16 |
| opencompass/CompassJudger-1-32B-Instruct | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-16 |
| OpenGVLab/InternVL3_5-241B-A28B | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-16 |
| PaddlePaddle/ERNIE-4.5-0.3B-PT | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-16 |
| PaddlePaddle/ERNIE-4.5-21B-A3B-PT | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-16 |
| PaddlePaddle/ERNIE-4.5-300B-A47B-PT | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-16 |
| PaddlePaddle/ERNIE-4.5-VL-28B-A3B-PT | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-16 |
| Qwen/Qwen3.5-122B-A10B | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-16 |
| Qwen/Qwen3.5-27B | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-16 |
| Qwen/Qwen3.5-35B-A3B | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-16 |
| Qwen/Qwen3.5-397B-A17B | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-16 |
| Qwen/Qwen3.8-27B | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-16 |
| Qwen/Qwen3.8-Flash-Next | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-16 |
| Qwen/Qwen4-35B-A3B | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-16 |
| Shanghai_AI_Laboratory/Intern-S1 | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-16 |
| Shanghai_AI_Laboratory/Intern-S1-mini | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-16 |
| Shanghai_AI_Laboratory/Intern-S2-Preview | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-16 |
| stepfun-ai/Step-3.5-Flash | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-16 |
| stepfun-ai/Step-3.7-Flash | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-16 |
| stepfun-ai/Step-5-Preview | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-16 |
| XGenerationLab/XiYanSQL-QwenCoder-32B-2412 | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-16 |
| XGenerationLab/XiYanSQL-QwenCoder-32B-2504 | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-16 |
| XingChen-AGI/Xing4.0-29B-A4B | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-16 |
| XingChen-AGI/Xing4.0-29B-Intent | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-16 |
| XingChen-AGI/Xing4.1-Preview | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-16 |
| ZhipuAI/GLM-4.7-Flash | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-16 |
| ZhipuAI/GLM-5.2 | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-16 |

### AMD Developer Cloud

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| MiniCPM5-2B | $0 | 128K | 20 | Not published | 1,000 | Not published | 2026-12-11 |
| Qwen3.8 Flash Next | $0 | 256K | 20 | Not published | 1,000 | Not published | 2026-12-11 |
| DeepSeek V4 Flash 0731 | $0 | 1M | 20 | Not published | 1,000 | Not published | 2026-12-11 |
| MiniCPM-V 4.7 1B | $0 | 256K | 20 | Not published | 1,000 | Not published | 2026-12-11 |
| MiniCPM-V 4.7 35B-A3B | $0 | 256K | 20 | Not published | 1,000 | Not published | 2026-12-11 |
| Qwen3.8 27B | $0 | 256K | 20 | Not published | 1,000 | Not published | 2026-12-11 |
| MiMo-V2.6-Flash | $0 | 1M | 20 | Not published | 1,000 | Not published | 2026-12-11 |
| DeepSeek V4.1 Flash | $0 | 1M | 20 | Not published | 1,000 | Not published | 2026-12-11 |
| Gemma 4 31B IT | $0 | 256K | 20 | Not published | 1,000 | Not published | 2026-12-11 |
| GLM-5.3-Flash | $0 | 256K | 20 | Not published | 1,000 | Not published | 2026-12-11 |

### InferX

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| deepseek-v4-flash-0731 | $0 | 262.1K | 60 | Not published | Not published | Not published | 2026-12-08 |
| deepseek-v4.1-flash | $0 | 1.0M | 60 | Not published | Not published | Not published | 2026-12-08 |
| deepseek-v4.1-flash-1017 | $0 | 1.0M | 60 | Not published | Not published | Not published | 2026-12-08 |
| glm-5.3 | $0 | 1.0M | 60 | Not published | Not published | Not published | 2026-12-08 |
| glm-5.3-flash | $0 | 262.1K | 60 | Not published | Not published | Not published | 2026-12-08 |
| Agents-A1 | $0 | 262.0K | 60 | Not published | 2,000 | Not published | 2026-12-08 |
| Devstral-2-123B-Instruct-2512-int4-AutoRound | $0 | 128.0K | 60 | Not published | 2,000 | Not published | 2026-12-08 |
| gemma-4-31B-it-fp8 | $0 | 262.1K | 60 | Not published | 2,000 | Not published | 2026-12-08 |
| gpt-oss-20b | $0 | 20.0K | 60 | Not published | Not published | Not published | 2026-12-08 |
| Qwen3-Coder-Next-FP8 | $0 | 256.1K | 60 | Not published | 2,000 | Not published | 2026-12-08 |
| Qwen3.6-35B-A3B-FP8 | $0 | 262.0K | 60 | Not published | 2,000 | Not published | 2026-12-08 |
| Qwen3.8-27B-FP8 | $0 | 262.0K | 60 | Not published | Not published | Not published | 2026-12-08 |

### Kimi For Coding (Moonshot AI)

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Kimi K3.1 Pro Highspeed | $0 | 1M | 60 | Not published | 1,000 | Not published | 2026-11-13 |
| Kimi K3-256K | $0 | 256K | 60 | Not published | 1,000 | Not published | 2026-11-13 |
| Kimi K3.1 Pro | $0 | 1M | 60 | Not published | 1,000 | Not published | 2026-11-13 |
| Kimi K3 | $0 | 1M | 60 | Not published | 1,000 | Not published | 2026-11-13 |
| kimi-for-coding | $0 | 1M | 60 | Not published | 1,000 | Not published | 2026-11-13 |
| Kimi For Coding HighSpeed | $0 | 256K | 60 | Not published | 1,000 | Not published | 2026-11-13 |

### SCNet

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Kimi K2.7 Code | $0 | 256K | 60 | Not published | 1,000 | Not published | 2026-11-14 |
| Qwen3.8 Flash | $0 | 1.0M | 60 | Not published | 1,000 | Not published | 2026-11-14 |
| MiniMax-M2.5 | $0 | 200K | 60 | Not published | 1,000 | Not published | 2026-11-14 |
| DeepSeek V4 Flash | $0 | 1.0M | 60 | Not published | 1,000 | Not published | 2026-11-14 |
| DeepSeek V4 Pro 0813 | $0 | 1.0M | 60 | Not published | 1,000 | Not published | 2026-11-14 |
| GLM-5.3 | $0 | 1.0M | 60 | Not published | 1,000 | Not published | 2026-11-14 |
| MiniMax-M3 | $0 | 1M | 60 | Not published | 1,000 | Not published | 2026-11-14 |
| MiniMax-M2.7 | $0 | 200K | 60 | Not published | 1,000 | Not published | 2026-11-14 |
| Qwen3.8 Max | $0 | 1.0M | 60 | Not published | 1,000 | Not published | 2026-11-14 |
| DeepSeek V4 Pro | $0 | 1.0M | 60 | Not published | 1,000 | Not published | 2026-11-14 |
| Kimi K2.6 | $0 | 256K | 60 | Not published | 1,000 | Not published | 2026-11-14 |
| Kimi K2.5 | $0 | 256K | 60 | Not published | 1,000 | Not published | 2026-11-14 |

### AIHubMix

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| coding-glm-5-turbo-free | $0 | Not published | 10 | Not published | Not published | Not published | 2026-12-16 |
| coding-glm-5.3-flash-free | $0 | Not published | 10 | Not published | Not published | Not published | 2026-12-16 |
| coding-glm-5.3-free | $0 | Not published | 10 | Not published | Not published | Not published | 2026-12-16 |
| coding-glm-5.4-free | $0 | Not published | 10 | Not published | Not published | Not published | 2026-12-16 |
| coding-kim-3-free | $0 | Not published | 10 | Not published | Not published | Not published | 2026-12-16 |
| gemini-3-flash-preview-free | $0 | Not published | 10 | Not published | Not published | Not published | 2026-12-16 |
| gemini-3.1-flash-image-preview-free | $0 | Not published | 10 | Not published | Not published | Not published | 2026-12-16 |
| gpt-4.1-free | $0 | Not published | 10 | Not published | Not published | Not published | 2026-12-16 |
| gpt-4.1-mini-free | $0 | Not published | 10 | Not published | Not published | Not published | 2026-12-16 |
| gpt-4.1-nano-free | $0 | Not published | 10 | Not published | Not published | Not published | 2026-12-16 |
| gpt-4o-free | $0 | Not published | 10 | Not published | Not published | Not published | 2026-12-16 |
| k2.6-code-preview-free | $0 | Not published | 10 | Not published | Not published | Not published | 2026-12-16 |
| qwen3.6-plus-preview-free | $0 | Not published | 10 | Not published | Not published | Not published | 2026-12-16 |
| step-3.7-flash-free | $0 | Not published | 10 | Not published | Not published | Not published | 2026-12-16 |
| wan3.0-video-free | $0 | Not published | 10 | Not published | Not published | Not published | 2026-12-16 |
| wan3.0-video-prime-free | $0 | Not published | 10 | Not published | Not published | Not published | 2026-12-16 |
## Definitions

| Term | Meaning |
| --- | --- |
| RPM | Requests per minute — API calls in any 60-second window. |
| TPM | Tokens per minute — input + output tokens across all calls in a minute. |
| RPD | Requests per day — hard daily cap, resets on the provider's clock. |
| Day tokens | Daily or periodic token/compute quota (some providers meter a token pool per day, month, or one-time credits instead). |
| Timeout | Max request duration before the provider kills the connection. |
| Context | Maximum context window available on the free tier. |

## What counts as free

- **API-accessible** — an endpoint callable from a harness, agent, or CLI (key or keyless). Web-chat-only free tiers (ChatGPT, Claude.ai, Gemini app, deepseek.com, Grok, Copilot) are excluded on purpose.
- **Strictly $0** — most providers require no credit card; tiers that require card verification (for example, Cerebras) are explicitly flagged (`card_required: true`). Expiring trial credits are flagged rather than presented as standing free tiers.
- Shapes: rate-limited free (forever, throttled), promo free (limited time), trial credits (one-time or recurring grants).

## Caveats

Limits change without notice and vary per model, account age, region, peak hours. Treat this as a map, not a contract — verify before you architect on it.

## Maintain this catalog

Edit [`data/providers.json`](data/providers.json) (single source of truth), run `python3 build.py` to regenerate this README plus the site, open a PR with a primary-source link and verification date. Unverifiable rows are rejected. See [CONTRIBUTING.md](CONTRIBUTING.md).
