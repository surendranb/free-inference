# Free Inference

Free AI & LLM inference you can build with: an API key, a CLI login, or inference bundled inside a coding tool or builder. Speech-to-text, voice synthesis, code, vision, and reasoning. The test is whether you can ship an artifact you keep — code, an app, an audio file, a site, a design, an agent, a skill. Chat-only free tiers are excluded on purpose.

> **2026-12-28** · 53 providers · 405 models
> Interactive site: https://freeinference.dev · Agent summary: https://freeinference.dev/llms.txt · Machine data: https://freeinference.dev/data/providers.json (validate against https://freeinference.dev/data/schema.json)

### Quick Navigation & Machine Access

- 🤖 **Agent Skill (`SKILL.md`)**: [https://freeinference.dev/skill.md](https://freeinference.dev/skill.md) (install: `curl -fsSL https://freeinference.dev/skill.md -o ~/.agents/skills/free-inference/SKILL.md`)
- 📋 **OpenAI Catalog Endpoint**: `GET https://freeinference.dev/v1/models`
- 📡 **Changelog RSS/Atom Feed**: [https://freeinference.dev/feed.xml](https://freeinference.dev/feed.xml)
- 📬 **Weekly Dispatch (Newsletter)**: [https://freeinference.dev/newsletter/](https://freeinference.dev/newsletter/)
- 💳 **No Credit Card or Subscription**: [https://freeinference.dev/free-llm-api-no-credit-card/](https://freeinference.dev/free-llm-api-no-credit-card/)
- ⚡ **OpenAI-Compatible Drop-in Endpoints**: [https://freeinference.dev/free-openai-compatible-api/](https://freeinference.dev/free-openai-compatible-api/)
- 🎯 **Decision Models (System One / Decisions API)**: [https://freeinference.dev/free-decision-models/](https://freeinference.dev/free-decision-models/)
- 🛠 **Free Coding & Cursor / Cline Keys**: [https://freeinference.dev/free-coding-api/](https://freeinference.dev/free-coding-api/) · [https://freeinference.dev/free-cursor-api/](https://freeinference.dev/free-cursor-api/)
- 🧠 **Top Model Guides**: [DeepSeek V3.2](https://freeinference.dev/free-deepseek-api/) · [Llama 3.3 70B](https://freeinference.dev/free-llama-api/) · [Qwen 3.8](https://freeinference.dev/free-qwen-api/) · [Gemini 3.5 Flash-Lite](https://freeinference.dev/free-gemini-api/) · [GLM-5 / 4.7](https://freeinference.dev/free-glm-api/)

## Providers

| Provider | Access | Free tier | Notable models | Notes |
| --- | --- | --- | --- | --- |
| [AIHubMix](https://aihubmix.com) | api_key | Promo free (limited time) | coding-glm-5-turbo-free, coding-glm-5.3-flash-free, coding-glm-5.3-free, coding-glm-5.4-free, coding-kim-3-free, gemini-3-flash-preview-free, +10 more | AIHubMix provides promotional zero-cost endpoints accessible via self-service sign-up without credit cards, subject to global limits. |
| [Alibaba DashScope (Bailian)](https://www.alibabacloud.com/help/en/model-studio/developer-reference/get-api-key) | api_key | Trial credits | qwen3.8-max, qwen3.8-flash, qwen3.7-plus, MiniMax-M2.5, wan2.7-image, qwen4-max | Free quota is automatically granted upon account activation with identity verification, but post-quota pay-as-you-go billing is enabled by default unless worry-free mode is toggled. |
| [AMD Developer Cloud](https://cloud.amd.com/) | api_key | Trial credits | MiniCPM5-2B, DeepSeek-V4-Flash-0731, DeepSeek-V4.1-Flash-1214, MiniCPM-V-4.7-1B, MiniCPM-V-4.7-35B-A3B, Qwen3.8-27B, +4 more | AMD Token Lab provides a 5-point complimentary budget per API key valid for 30 days with a rate limit of 30 RPM. No credit card required. |
| [Antigravity CLI (Google)](https://antigravity.google/pricing) | login | Rate-limited free | Gemini Helium, Gemini Hydrogen | Free tier is available via Google account authentication without a payment instrument, supporting Gemini Helium and Gemini Hydrogen. |
| [AssemblyAI](https://www.assemblyai.com/pricing) | api_key | Trial credits | AssemblyAI-TTS-1, AssemblyAI-TTS-1.1, AssemblyAI-STT-3.7, Universal-2, AssemblyAI-STT-3.7-Realtime-Agent, AssemblyAI-STT-3.7-Realtime, +2 more | New accounts receive $50 in free credits covering Pre-recorded STT, Real-time STT, Speech Understanding, and Streaming TTS. No credit card is required to start. |
| [Bolt.new](https://support.bolt.new/account-and-subscription/tokens) | bundled | Rate-limited free | Bolt Agent (Standard/Max) | Free tier includes up to 1,000,000 tokens per month with a 300,000 daily token cap, plus free hosting up to 10 GB bandwidth and 333,333 requests. No credit card required. |
| [Braintrust](https://www.braintrust.dev/pricing) | api_key | Trial credits | deepseek-v4.1-flash, deepseek-v4-flash-0731, glm-5.3-flash, glm-5.2, kimi-k3, jev, +7 more | The Starter plan provides 10 Braintrust credits per month for built-in inference features. One Braintrust credit represents $1 of usage. On Starter, credit-consuming usage stops when credits run out unless on-demand usage is enabled. |
| [Canva (Free)](https://www.canva.com/en/pricing/) | bundled | Rate-limited free | craft_v1_2k, lucid_origin, z_image_turbo | Canva Free users receive a recurring monthly shared AI allowance across standard and premium tools via user-authenticated OAuth flows. |
| [Cerebras](https://inference-docs.cerebras.ai/support/rate-limits) | api_key | Rate-limited free (Free Trial) | inkling-2-small, gpt-oss-120b, qwen-3.8-27b | Trial credits expire 30 days after issuance. Access is inactive until a payment method is verified. |
| [Cloudflare Workers AI](https://developers.cloudflare.com/workers-ai/platform/limits) | api_key | Rate-limited free | @cf/meta/llama-3.3-70b-instruct-fp8-fast, whisper, @cf/cloudflare/clef, @cf/cloudflare/clef-2, @cf/cloudflare/clef-flash, @cf/cloudflare/clef-omni | Workers AI free inference tier remains fully active with default limits per task type and no credit card required. Decision models (Clef, Clef 2, Clef Flash, Clef Omni) run inside the 10,000 neurons/day free allowance. |
| [Cohere](https://docs.cohere.com/docs/rate-limits) | api_key | Rate-limited free | Command A+, Command A Reasoning, Command A Translate, Command A Vision, Command A, Command R+, +4 more | Trial keys are limited to 1,000 API calls per month. |
| [Cursor (Hobby)](https://cursor.com/pricing) | bundled | Rate-limited free | Grok 4.7, Grok 4.6, Grok 4.5, Composer 2.5 | The free tier provides limited usage of Grok Build's own models. Third-party models are not available on the free tier. |
| [Deepgram](https://deepgram.com/pricing) | api_key | Trial credits | nova-3, flux | Deepgram provides $200 in free non-expiring credit upon registration with no credit card required. |
| [DeepInfra](https://docs.deepinfra.com/account/rate-limits) | api_key | Trial credits | deepseek-ai/DeepSeek-V3.1, Qwen/Qwen3-32B, Qwen/Qwen2.5-72B-Instruct, zai-org/GLM-4.7 | DeepInfra offers $5 signup trial credit across available models with no credit card required. |
| [DeepSeek Platform](https://api-docs.deepseek.com) | api_key | Trial credits | deepseek-flash, deepseek-v4-pro | DeepSeek offers an initial free grant balance upon developer account registration. Users access production deepseek-chat and deepseek-reasoner endpoints via OpenAI-compatible APIs without immediate paid top-ups. The platform automatically exhausts the granted balance first before requiring paid credits or subscription upgrades. |
| [Devin (Free)](https://devin.ai/pricing) | bundled | Rate-limited free | Free SWE model | Devin Free tier offers a light quota to code with agents, limited model availability, unlimited inline edits, and unlimited Tab completions. 2 concurrent sessions in Free mode per user. Limited-time promotion for ChatGPT plan holders: $200 Cloud credit for 30 days, no card needed. |
| [Dots Studio](https://dots.ai) | api_key | Rate-limited free (Free Trial) | dots3-note-prev | Access requires a +86 phone number or Xiaohongshu app authentication. |
| [Figma (Starter)](https://www.figma.com/pricing/) | bundled | Rate-limited free | Figma Make, The Figma agent, Code layers, Nano Banana 3, GPT 2.6 Flare, GPT 2.6 Image Sunburst | Starter tier provides 150 AI credits/day and up to 500/month. No credit card required. |
| [Framer (Free)](https://www.framer.com/pricing) | bundled | Rate-limited free | Framer Agents | 500 AI credits are provided monthly for workspaces without active subscriptions. No credit card is required to sign up. |
| [GitHub Copilot (Free)](https://github.com/features/copilot) | login | Rate-limited free | Auto model selection | Copilot Free is restricted to individual developers without organizational or enterprise access, limited to 2000 completions per month, and excludes Copilot Chat skills in IDEs. |
| [Google AI Studio (Gemini API)](https://ai.google.dev/gemini-api/docs/rate-limits) | api_key | Rate-limited free | gemini-3.5-flash-lite, gemini-3.1-flash-lite, gemma-4-26b-a4b-it, gemma-4-31b-it, gemini-4-hydrogen, gemini-3.5-flash, +16 more | Google AI Studio offers free model access with generous rate limits, including the Gemini Decision 1 & 2 decision models (262K context, multimodal input, 200 RPM / 50K TPM / 10K RPD). Premium models like Gemini Carbon and Neon are excluded from the free tier. No credit card required. |
| [Google Colab](https://research.google.com/colaboratory/faq.html) | login | Rate-limited free | google/gemini-3.8-flash, google/gemini-3.5-flash-lite | Colab offers free hosted Jupyter notebook runtimes with shared resources and integrated Gemini AI features. |
| [Groq](https://console.groq.com/docs/rate-limits) | api_key | Rate-limited free | canopylabs/orpheus-arabic-saudi, canopylabs/orpheus-v1-english, meta-llama/llama-prompt-guard-2-22m, meta-llama/llama-prompt-guard-2-86m, openai/gpt-oss-120b, openai/gpt-oss-20b, +4 more | Groq maintains a card-free free tier with specific base limits, while offering paid Developer plan upgrades for higher capacity. |
| [Hugging Face Spaces](https://huggingface.co/docs/hub/spaces-overview) | login | Rate-limited free | Any Hugging Face model you load (ZeroGPU) | Hugging Face Spaces provides free hosting for up to 2 Gradio Spaces with ZeroGPU compute access for personal accounts in good standing. |
| [InferX](https://model.inferx.net/endpoints) | api_key | Rate-limited free | deepseek-v4-flash-0731, deepseek-v4.1-flash, deepseek-v4.1-flash-1017, glm-5.3, glm-5.3-flash, Agents-A1, +6 more | InferX provides zero-cost inference endpoints for open models with instant sign-in key provisioning. |
| [Kaggle Notebooks](https://www.kaggle.com/docs/efficient-gpu-usage) | login | Rate-limited free | Open-weight models you load (GPU runtime) | Phone verification is required to unlock accelerators and internet access; no credit card required. |
| [Kilo Gateway](https://kilo.ai/gateway) | api_key | Rate-limited free | upstage/solar-mini-4-5-free, prime-intellect/intellect-4:free, google/lyria-4, ~recursive/flint-latest:free, recursive/flint-v1.1:free, scaledown/toolcall:free, +10 more | Kilo Gateway offers free models with standard rate limits. No credit card required. |
| [Kimi For Coding (Moonshot AI)](https://www.kimi.ai/code/docs/en/kimi-code/models.html) | api_key | Rate-limited free | Kimi K3.1 Pro Highspeed, Kimi K3-256K, Kimi K3.1 Pro, Kimi K3, kimi-for-coding, Kimi For Coding HighSpeed | Moonshot AI provides free developer inference for Kimi K3 and coding models with context windows up to 1M tokens. Developers query OpenAI-compatible coding endpoints supporting deep reasoning and agentic workflows. Credentials are retrieved via the Kimi coding portal, subject to community rate limits and peak-period concurrency throttling. |
| [Kiro (AWS)](https://kiro.dev/pricing) | login | Rate-limited free | Claude Sonnet 4.5, Claude Haiku 4.5, DeepSeek 3.2, MiniMax M2.5, GLM-5, MiniMax M2.1, +1 more | Free tier users are limited to 50 credits per month and have access to the specified free tier models when signing up with social logins or AWS Builder ID. |
| [Liquid AI](https://console.liquid.ai) | api_key | Trial credits | lfm3-1.7b, lfm3-vl-2b, lfm3-audio-2b, lfm3-omni-2b, lfm2.5-24b-a2b, d1.3-ultra, +1 more | Personal workspace starts with a one-time $2 trial credit, valid for 364 days with no card required initially. |
| [Lovable](https://docs.lovable.dev/introduction/credits-and-usage) | bundled | Rate-limited free | Fable 5.1 (Frontier model) | Lovable provides a rate-limited free tier for developers with daily build and chat allowances, requiring no upfront credit card. |
| [Mistral La Plateforme](https://docs.mistral.ai) | api_key | Rate-limited free | mistral-small-latest, codestral-latest | Mistral provides a rate-limited free tier on La Plateforme for developers evaluating frontier and open models. Access is available via direct API key upon account registration. |
| [ModelScope](https://modelscope.cn/docs/api-inference) | api_key | Rate-limited free | deepseek-ai/DeepSeek-V4-Flash-0731, deepseek-ai/DeepSeek-V4-Pro, deepseek-ai/DeepSeek-V4-Pro-0813, deepseek-ai/DeepSeek-V4.1-Flash, deepseek-ai/DeepSeek-V4.1-Flash-1017, deepseek-ai/DeepSeek-V4.1-Flash-1214, +36 more | ModelScope offers free hosted inference for community models via OpenAI-compatible endpoints, subject to standard rate limits. |
| [Nous Portal](https://portal.nousresearch.com/api-docs) | api_key | Rate-limited free | upstage/solar-mini-4-5:free | Nous Portal offers free models with 50 requests/minute and 500,000 tokens/minute. Free account registration required, no credit card required. |
| [NVIDIA NIM (build.nvidia.com)](https://build.nvidia.com) | api_key | Trial credits | bigcode/starcoder2-15b, fastino/gliner2-pii, google/gemma-3-12b-it, google/gemma-3-4b-it, minimaxai/minimax-m3.1-flash, moonshotai/kimi-k3.1-pro, +27 more | NVIDIA NIM offers free trial credits across catalog models with no credit card required. |
| [Omni Hub AI](https://omni-hub-api.vercel.app/) | bundled | Rate-limited free | @cf/black-forest-labs/flux-1-schnell, @cf/black-forest-labs/flux-2-dev, @cf/black-forest-labs/flux-2-klein-4b, @cf/black-forest-labs/flux-2-klein-9b, @cf/deepgram/flux, airforce/flux-1.1-pro, +8 more | Free zero-key OpenAI-compatible API. No signup or API key required. |
| [OpenCode Zen](https://opencode.ai/v2/docs/console/models/) | api_key | Promo free (limited time) | Big Pickle, Muse Ember 1.1 Free, Tidepool Alpha Free, Iceman Free, DeepSeek V4.1 Flash 1214 Free, Flint 1.1 Free, +5 more | OpenCode Zen maintains a zero-cost promotional tier covering experimental open models across multiple modalities. |
| [OpenCSG](https://opencsg.com/academy/hackathon/b71a9b25-cd68-4632-bc0b-22833e18517a) | api_key | Trial credits | deepseek-v4.1-flash-1017 | One-time signup/trial credits, not a permanent free tier. Registration plus real-name verification grants a CNY 30 token voucher. Vouchers valid 3 months, no card required. |
| [OpenRouter](https://openrouter.ai/models?max_price=0) | api_key | Rate-limited free | prime-intellect/intellect-4:free, google/lyria-4, scaledown/toolcall:free, ~recursive/flint-latest:free, recursive/flint-v1.1:free, liquid/lfm-3-1.7b:free, +16 more | OpenRouter offers permanently free models with flexible context windows, translating to 50 requests/day (1,000 requests/day with + purchased credits). No credit card required. |
| [OVHcloud AI Endpoints](https://www.ovhcloud.com/en/public-cloud/ai-endpoints/) | api_key | Rate-limited free | solaria-3, qwen-3-5-397b, nemotron3-nano-30b, qwen3-vl-30b-a3b, nvr-tts-es-es, olala-v1-0-summarise, +22 more | OVHcloud offers free playground testing for models via their AI Endpoints service, rate-limited to 2 requests per minute per IP. |
| [Qoder](https://docs.qoder.com/account/pricing) | bundled | Rate-limited free (Free Trial) | Basic models | Account login required, no credit card required. Includes a 14-day Pro trial with 300 credits for new users, followed by ongoing access to basic models with daily and monthly limits. |
| [Replit (Starter)](https://docs.replit.com/help/pricing-and-plans) | bundled | Rate-limited free | Intelligent model routing (auto-selected) | Starter plan is deprecated for new signups as of November 2026. Existing Starter builders keep a limited Free Mode allowance. |
| [Requesty](https://www.requesty.ai/pricing) | api_key | Rate-limited free | nvidia/nemotron-3.5-lightning-30b-a3b, nvidia/nemotron-3-ultra-550b-a55b, nvidia/nemotron-3-nano-omni-30b-a3b-reasoning, google/gemma-4-31b-it | Requesty offers free models with 200 requests/day per account. Email registration required, no credit card required. |
| [SambaNova Cloud](https://cloud.sambanova.ai/apis) | api_key | Rate-limited free | gpt-oss-120b, gemma-4-31B-it | SambaNova Cloud provides a free developer tier when no payment method is linked. |
| [SCNet](https://www.scnet.cn) | api_key | Promo free (limited time) | Kimi K2.7 Code, Qwen3.8 Flash, MiniMax-M2.5, DeepSeek V4 Flash, DeepSeek V4 Pro 0813, GLM-5.3, +6 more | SCNet offers time-limited promotional free token grants (100M tokens for new users, daily login bonuses, and off-peak free usage) instead of a permanent rate-limited free tier. Real-name verification is required. |
| [SiliconFlow](https://siliconflow.cn) | api_key | Trial credits | deepseek-ai/DeepSeek-R1, deepseek-ai/DeepSeek-V3, deepseek-ai/deepseek-vl2, Qwen/Qwen2.5-Coder-32B-Instruct, Qwen/QVQ-72B-Preview, stabilityai/stable-diffusion-xl-base-1.0 | SiliconFlow provides trial credits upon developer account registration applicable across various models. No credit card is required for signup. |
| [Speka](https://speka.me) | api_key | Trial credits | deepseek-ai/deepseek-v4-flash, deepseek-ai/deepseek-v4-pro, nvidia/nemotron-3-super-120b-a12b, nvidia/nemotron-3-nano-30b-a3b, nvidia/llama-3.3-nemotron-super-49b-v1.5, nvidia/nvidia-nemotron-nano-9b-v2, +21 more | Speka provides a $1 lifetime usage credit upon signup with a rate limit of 2 RPM without requiring a credit card. |
| [Synap by Linkrra](https://synap402.com/ai/account.html) | api_key | Rate-limited free | qwen3-coder-30b | Synap provides a no-card free tier for qwen3-coder-30b through an OpenAI-compatible API, granting 100,000 tokens and 50 requests per day upon Google, GitHub or email sign-in. |
| [Trae (ByteDance)](https://www.trae.ai/pricing) | bundled | Rate-limited free | Frontier models (bundled, auto-selected) | Free tier provides auto-mode usage with a limited allowance and 5,000 monthly autocompletions. No payment method required. Documentation contains conflicting information on whether the allowance is one-time or monthly. |
| [v0 (Vercel)](https://v0.app/docs/pricing) | bundled | Rate-limited free (Free Trial) | GPT-6 Luna, GPT-6.1 Sol, GPT-6 Astra | New users who sign up under the one-time Free credit offer receive $5 once per user, and the Free plan includes a daily message limit of 7 messages. |
| [Windsurf](https://docs.windsurf.com/windsurf/accounts/usage) | bundled | Rate-limited free | SWE-2 Flash Medium, SWE-2, SWE-2.1 | Transitioned to a quota-based daily/weekly usage allowance system in March 2026. |
| [Z.AI (Zhipu)](https://z.ai) | api_key | Rate-limited free | GLM-4.7-Flash, GLM-4.5-Flash, GLM-4.6V-Flash | Z.AI offers free API access to flash-tier models without requiring a credit card. |
| [System Duo](https://app.vllm-sr.ai/) | api_key | Rate-limited free | mobius-1, mobius-1-flash | System Duo is vLLM-SR's free decision-model API: a one-click API key with no account and no credit card, 20 RPM / 60K TPM / 756K RPD for research use. Mobius models speak the System One protocol at POST /v1/systemone or /v1/decisions. |

## Models (per provider)

### AIHubMix

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| coding-glm-5-turbo-free | $0 | Not published | 10 | Not published | Not published | Not published | 2026-12-27 |
| coding-glm-5.3-flash-free | $0 | Not published | 10 | Not published | Not published | Not published | 2026-12-27 |
| coding-glm-5.3-free | $0 | Not published | 10 | Not published | Not published | Not published | 2026-12-27 |
| coding-glm-5.4-free | $0 | Not published | 10 | Not published | Not published | Not published | 2026-12-27 |
| coding-kim-3-free | $0 | Not published | 10 | Not published | Not published | Not published | 2026-12-27 |
| gemini-3-flash-preview-free | $0 | Not published | 10 | Not published | Not published | Not published | 2026-12-27 |
| gemini-3.1-flash-image-preview-free | $0 | Not published | 10 | Not published | Not published | Not published | 2026-12-27 |
| gpt-4.1-free | $0 | Not published | 10 | Not published | Not published | Not published | 2026-12-27 |
| gpt-4.1-mini-free | $0 | Not published | 10 | Not published | Not published | Not published | 2026-12-27 |
| gpt-4.1-nano-free | $0 | Not published | 10 | Not published | Not published | Not published | 2026-12-27 |
| gpt-4o-free | $0 | Not published | 10 | Not published | Not published | Not published | 2026-12-27 |
| k2.6-code-preview-free | $0 | Not published | 10 | Not published | Not published | Not published | 2026-12-27 |
| qwen3.6-plus-preview-free | $0 | Not published | 10 | Not published | Not published | Not published | 2026-12-27 |
| step-3.7-flash-free | $0 | Not published | 10 | Not published | Not published | Not published | 2026-12-27 |
| wan3.0-video-free | $0 | Not published | 10 | Not published | Not published | Not published | 2026-12-27 |
| wan3.0-video-prime-free | $0 | Not published | 10 | Not published | Not published | Not published | 2026-12-27 |

### Alibaba DashScope (Bailian)

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| qwen3.8-max | $0 (1 million tokens free quota) | 1000000 | Not published | Not published | Not published | Not published | 2026-12-26 |
| qwen3.8-flash | $0 (1 million tokens free quota) | 1000000 | Not published | Not published | Not published | Not published | 2026-12-26 |
| qwen3.7-plus | $0 (1 million tokens free quota) | 1000000 | Not published | Not published | Not published | Not published | 2026-12-26 |
| MiniMax-M2.5 | $0 (1 million tokens free quota) | 192K | Not published | Not published | Not published | Not published | 2026-12-26 |
| wan2.7-image | $0 (50 images free quota) | 8K | Not published | Not published | Not published | Not published | 2026-12-26 |
| qwen4-max | $0 (1 million tokens free quota) | Not published | Not published | Not published | Not published | Not published | 2026-12-26 |

### AMD Developer Cloud

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| MiniCPM5-2B | $0 | 131K | 30 | Not published | Not published | Not published | 2026-12-24 |
| DeepSeek-V4-Flash-0731 | $0 | 1.0M | 30 | Not published | Not published | Not published | 2026-12-24 |
| DeepSeek-V4.1-Flash-1214 | $0 | 1.0M | 30 | Not published | Not published | Not published | 2026-12-24 |
| MiniCPM-V-4.7-1B | $0 | 200K | 30 | Not published | Not published | Not published | 2026-12-24 |
| MiniCPM-V-4.7-35B-A3B | $0 | 262K | 30 | Not published | Not published | Not published | 2026-12-24 |
| Qwen3.8-27B | $0 | 262K | 30 | Not published | Not published | Not published | 2026-12-24 |
| Gemma-4-31B-IT | $0 | 262K | 30 | Not published | Not published | Not published | 2026-12-24 |
| Qwen4-35B-A3B | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-24 |
| Clef | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-24 |
| d3-flash | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-24 |

### Antigravity CLI (Google)

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Gemini Helium | $0 | 512K tokens | Not published | Not published | Not published | Not published | 2026-12-27 |
| Gemini Hydrogen | $0 | Standard | Not published | Not published | Not published | Not published | 2026-12-27 |

### AssemblyAI

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AssemblyAI-TTS-1 | $0 (trial credits) | Not published | Not published | Not published | Not published | Not published | 2026-12-27 |
| AssemblyAI-TTS-1.1 | $0 (trial credits) | Not published | Not published | Not published | Not published | Not published | 2026-12-27 |
| AssemblyAI-STT-3.7 | $0 (trial credits) | Not published | 5 parallel transcriptions | Not published | Not published | Not published | 2026-12-27 |
| Universal-2 | $0 (trial credits) | Not published | 5 parallel transcriptions | Not published | Not published | Not published | 2026-12-27 |
| AssemblyAI-STT-3.7-Realtime-Agent | $0 (trial credits) | Not published | Not published | Not published | Not published | Not published | 2026-12-27 |
| AssemblyAI-STT-3.7-Realtime | $0 (trial credits) | Not published | Not published | Not published | Not published | Not published | 2026-12-27 |
| Universal-3.6 Pro Realtime | $0 (trial credits) | Not published | Not published | Not published | Not published | Not published | 2026-12-27 |
| Dictation API | $0 (trial credits) | Not published | Not published | Not published | Not published | Not published | 2026-12-27 |

### Bolt.new

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Bolt Agent (Standard/Max) | $0 | Not published | Not published | Not published | Not published | 300,000 tokens/day | 2026-12-27 |

### Braintrust

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| deepseek-v4.1-flash | $0 (10 Braintrust credits/mo) | 128K | Not published | Not published | Not published | Not published | 2026-12-27 |
| deepseek-v4-flash-0731 | $0 (10 Braintrust credits/mo) | 128K | Not published | Not published | Not published | Not published | 2026-12-27 |
| glm-5.3-flash | $0 (10 Braintrust credits/mo) | 128K | Not published | Not published | Not published | Not published | 2026-12-27 |
| glm-5.2 | $0 (10 Braintrust credits/mo) | 128K | Not published | Not published | Not published | Not published | 2026-12-27 |
| kimi-k3 | $0 (10 Braintrust credits/mo) | 128K | Not published | Not published | Not published | Not published | 2026-12-27 |
| jev | $0 (10 Braintrust credits/mo) | 256K | Not published | Not published | Not published | Not published | 2026-12-27 |
| gpt-6-luna | $0 (10 Braintrust credits/mo) | 128K | Not published | Not published | Not published | Not published | 2026-12-27 |
| gpt-6-sol | $0 (10 Braintrust credits/mo) | 128K | Not published | Not published | Not published | Not published | 2026-12-27 |
| gpt-6.1-sol | $0 (10 Braintrust credits/mo) | 128K | Not published | Not published | Not published | Not published | 2026-12-27 |
| gpt-6-astra | $0 (10 Braintrust credits/mo) | 128K | Not published | Not published | Not published | Not published | 2026-12-27 |
| gpt-5.6-luna | $0 (10 Braintrust credits/mo) | 128K | Not published | Not published | Not published | Not published | 2026-12-27 |
| gpt-5.6-terra | $0 (10 Braintrust credits/mo) | 128K | Not published | Not published | Not published | Not published | 2026-12-27 |
| gpt-5.6-sol | $0 (10 Braintrust credits/mo) | 128K | Not published | Not published | Not published | Not published | 2026-12-27 |

### Canva (Free)

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| craft_v1_2k | $0 (via user-authenticated allowance) | 10000 characters (prompt max) | 20 | Not published | Not published | Not published | 2026-12-27 |
| lucid_origin | $0 (via user-authenticated allowance) | 10000 characters (prompt max) | 20 | Not published | Not published | Not published | 2026-12-27 |
| z_image_turbo | $0 (via user-authenticated allowance) | 10000 characters (prompt max) | 20 | Not published | Not published | Not published | 2026-12-27 |

### Cerebras

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| inkling-2-small | $0 ($5 trial credits) | 64K | 15 | 30K | Not published | 1M | 2026-12-27 |
| gpt-oss-120b | $0 ($5 trial credits) | 65k | 5 | 30K | Not published | 1M | 2026-12-27 |
| qwen-3.8-27b | $0 ($5 trial credits) | 64k | 300 | 150K | Not published | Not published | 2026-12-27 |

### Cloudflare Workers AI

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| @cf/meta/llama-3.3-70b-instruct-fp8-fast | $0 | 128K | 300 | Not published | Not published | Not published | 2026-12-27 |
| whisper | $0 | 25MB audio | 720 | Not published | Not published | Not published | 2026-12-27 |
| @cf/cloudflare/clef | $0 | 64K | 300 | Not published | Not published | 10K neurons/day | 2026-12-28 |
| @cf/cloudflare/clef-2 | $0 | 64K | 300 | Not published | Not published | 10K neurons/day | 2026-12-28 |
| @cf/cloudflare/clef-flash | $0 | 24K | 300 | Not published | Not published | 10K neurons/day | 2026-12-28 |
| @cf/cloudflare/clef-omni | $0 | 64K | 300 | Not published | Not published | 10K neurons/day | 2026-12-28 |

### Cohere

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Command A+ | $0 | 128k | 20 | Not published | 1,000 | Not published | 2026-12-27 |
| Command A Reasoning | $0 | 256k | 20 | Not published | 1,000 | Not published | 2026-12-27 |
| Command A Translate | $0 | 8k | 20 | Not published | 1,000 | Not published | 2026-12-27 |
| Command A Vision | $0 | 128k | 20 | Not published | 1,000 | Not published | 2026-12-27 |
| Command A | $0 | 256k | 20 | Not published | 1,000 | Not published | 2026-12-27 |
| Command R+ | $0 | 128k | 20 | Not published | 1,000 | Not published | 2026-12-27 |
| Command R | $0 | 128k | 20 | Not published | 1,000 | Not published | 2026-12-27 |
| Command R7B | $0 | 128k | 20 | Not published | 1,000 | Not published | 2026-12-27 |
| North Mini Code | $0 | 256k | 20 | Not published | 1,000 | Not published | 2026-12-27 |
| North Small Translate | $0 | 16k | Not published | Not published | Not published | Not published | 2026-12-27 |

### Cursor (Hobby)

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Grok 4.7 | $0 | 256k | Not published | Not published | Not published | Not published | 2026-12-27 |
| Grok 4.6 | $0 | 500k | Not published | Not published | Not published | Not published | 2026-12-27 |
| Grok 4.5 | $0 | 500k | Not published | Not published | Not published | Not published | 2026-12-27 |
| Composer 2.5 | $0 | Not published | Not published | Not published | Not published | Not published | 2026-12-27 |

### Deepgram

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| nova-3 | $0 (trial credits) | Not published | Not published | Not published | Not published | Not published | 2026-12-27 |
| flux | $0 (trial credits) | Not published | Not published | Not published | Not published | Not published | 2026-12-27 |

### DeepInfra

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| deepseek-ai/DeepSeek-V3.1 | $0 (trial credits) | Model-dependent | ~60 (varies by model) | Not published | Not published | $5 signup credits | 2026-12-27 |
| Qwen/Qwen3-32B | $0 (trial credits) | Model-dependent | ~60 (varies by model) | Not published | Not published | $5 signup credits | 2026-12-27 |
| Qwen/Qwen2.5-72B-Instruct | $0 (trial credits) | Model-dependent | ~60 (varies by model) | Not published | Not published | $5 signup credits | 2026-12-27 |
| zai-org/GLM-4.7 | $0 (trial credits) | Model-dependent | ~60 (varies by model) | Not published | Not published | $5 signup credits | 2026-12-27 |

### DeepSeek Platform

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| deepseek-flash | $0 (granted balance) | 1M | Not published | Not published | Not published | Not published | 2026-12-05 |
| deepseek-v4-pro | $0 (granted balance) | 1M | Not published | Not published | Not published | Not published | 2026-12-05 |

### Devin (Free)

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Free SWE model | $0 | Not published | Not published | Not published | Not published | Not published | 2026-12-27 |

### Dots Studio

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| dots3-note-prev | $0 (free trial) | 524288 | 60 | 1500000 | Not published | Not published | 2026-12-23 |

### Figma (Starter)

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Figma Make | Variable AI credits | Not published | Not published | Not published | 150 AI credits/day | 500 AI credits/month | 2026-12-27 |
| The Figma agent | Variable AI credits | Not published | Not published | Not published | 150 AI credits/day | 500 AI credits/month | 2026-12-27 |
| Code layers | Variable AI credits | Not published | Not published | Not published | 150 AI credits/day | 500 AI credits/month | 2026-12-27 |
| Nano Banana 3 | 7 AI credits/image | Not published | Not published | Not published | 150 AI credits/day | 500 AI credits/month | 2026-12-27 |
| GPT 2.6 Flare | 9 AI credits/image | Not published | Not published | Not published | 150 AI credits/day | 500 AI credits/month | 2026-12-27 |
| GPT 2.6 Image Sunburst | 10 AI credits/image | Not published | Not published | Not published | 150 AI credits/day | 500 AI credits/month | 2026-12-27 |

### Framer (Free)

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Framer Agents | $0 (500 AI credits / month) | Canvas-native web design, layout, styling, CMS, and copy generation | Not published | Not published | Not published | 500 credits | 2026-12-27 |

### GitHub Copilot (Free)

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Auto model selection | $0 | Not published | Not published | Not published | Not published | 2000 completions per month | 2026-12-27 |

### Google AI Studio (Gemini API)

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| gemini-3.5-flash-lite | $0 | 1024K | Varies by account | Varies by account | Varies by account | Not published | 2026-12-27 |
| gemini-3.1-flash-lite | $0 | 1024K | Varies by account | Varies by account | Varies by account | Not published | 2026-12-27 |
| gemma-4-26b-a4b-it | $0 | 256K | 30 | 16K | 14.4K | Not published | 2026-12-27 |
| gemma-4-31b-it | $0 | 256K | 30 | 16K | 14.4K | Not published | 2026-12-27 |
| gemini-4-hydrogen | $0 | 1024K | Varies by account | Varies by account | Not published | Not published | 2026-12-27 |
| gemini-3.5-flash | $0 | 1024K | Varies by account | Varies by account | Varies by account | Not published | 2026-12-27 |
| gemini-3-flash-preview | $0 | 1024K | Varies by account | Varies by account | Varies by account | Not published | 2026-12-27 |
| gemini-3.1-flash-lite-preview | $0 | 1024K | Varies by account | Varies by account | Varies by account | Not published | 2026-12-27 |
| gemini-3.6-flash | $0 | 1024K | Varies by account | Varies by account | Varies by account | Not published | 2026-12-27 |
| gemini-3.8-flash | $0 | 1024K | Varies by account | Varies by account | Varies by account | Not published | 2026-12-27 |
| gemini-flash-latest | $0 | 1024K | Varies by account | Varies by account | Varies by account | Not published | 2026-12-27 |
| gemini-flash-lite-latest | $0 | 1024K | Varies by account | Varies by account | Varies by account | Not published | 2026-12-27 |
| gemini-2.5-flash | $0 | 1024K | Varies by account | Varies by account | Varies by account | Not published | 2026-12-27 |
| gemini-2.5-flash-lite | $0 | 1024K | Varies by account | Varies by account | Varies by account | Not published | 2026-12-27 |
| gemini-4-live | $0 | 128K | Not set | 65,000 | Not set | Not published | 2026-12-27 |
| gemini-4-live-translate | $0 | 16K | Not set | 20,000 | Not set | Not published | 2026-12-27 |
| gemini-helium | $0 | 1024K | Varies by account | Varies by account | Varies by account | Not published | 2026-12-27 |
| gemini-transcribe-1 | $0 | 1024K | 30 | 100,000 | 300 | Not published | 2026-12-27 |
| gemini-transcribe-live-1 | $0 | 32K | Not set | 50,000 | Not set | Not published | 2026-12-27 |
| gemini-live-1 | $0 | 128K | 5 | 65,000 | 20 | Not published | 2026-12-27 |
| gemini-decision-1 | $0 | 262K | 200 | 50K | 10K | Not published | 2026-12-28 |
| gemini-decision-2 | $0 | 262K | 200 | 50K | 10K | Not published | 2026-12-28 |

### Google Colab

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| google/gemini-3.8-flash | $0 | Not published | Not published | Not published | Not published | Not published | 2026-12-24 |
| google/gemini-3.5-flash-lite | $0 | Not published | Not published | Not published | Not published | Not published | 2026-12-24 |

### Groq

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| canopylabs/orpheus-arabic-saudi | $0 | 4000 | 10 | 1.2K | 100 | 3.6K | 2026-12-27 |
| canopylabs/orpheus-v1-english | $0 | 4000 | 10 | 1.2K | 100 | 3.6K | 2026-12-27 |
| meta-llama/llama-prompt-guard-2-22m | $0 | 512 | 10 | 15K | 100 | 500K | 2026-12-27 |
| meta-llama/llama-prompt-guard-2-86m | $0 | 512 | 10 | 15K | 100 | 500K | 2026-12-27 |
| openai/gpt-oss-120b | $0 | 131072 | 10 | 8K | 100 | 200K | 2026-12-27 |
| openai/gpt-oss-20b | $0 | 131072 | 10 | 8K | 100 | 200K | 2026-12-27 |
| openai/gpt-oss-safeguard-20b | $0 | 131072 | 3 | 2K | 100 | 200K | 2026-12-27 |
| qwen/qwen3.8-27b | $0 | 131072 | 10 | 8K | 100 | 200K | 2026-12-27 |
| whisper-large-v3 | $0 | 100MB audio | 10 | Not published | 100 | Not published | 2026-12-27 |
| whisper-large-v3-turbo | $0 | 100MB audio | 10 | Not published | 100 | Not published | 2026-12-27 |

### Hugging Face Spaces

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Any Hugging Face model you load (ZeroGPU) | $0 | Model-dependent | Rate-limited (queue-based) | Not published | Not published | 5 minutes GPU time / day | 2026-12-27 |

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

### Kaggle Notebooks

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Open-weight models you load (GPU runtime) | $0 | Model-dependent (NVIDIA Tesla P100 VRAM) | Not published | Not published | Not published | 30 hours/week | 2026-12-27 |

### Kilo Gateway

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| upstage/solar-mini-4-5-free | $0 | 512K | 20 | Provider-dependent | Not published | Not published | 2026-12-27 |
| prime-intellect/intellect-4:free | $0 | 1M | 20 | Provider-dependent | Not published | Not published | 2026-12-27 |
| google/lyria-4 | $0 | 1M | 20 | Provider-dependent | Not published | Not published | 2026-12-27 |
| ~recursive/flint-latest:free | $0 | 256K | 20 | Provider-dependent | Not published | Not published | 2026-12-27 |
| recursive/flint-v1.1:free | $0 | 256K | 20 | Provider-dependent | 200/day | Not published | 2026-12-27 |
| scaledown/toolcall:free | $0 | 1.0M | 20 | Provider-dependent | 200/day | Not published | 2026-12-27 |
| liquid/lfm-3-1.7b:free | $0 | 256K | 20 | Provider-dependent | 200/day | Not published | 2026-12-27 |
| particle-ai/particle-1:free | $0 | 1M | 20 | Provider-dependent | Not published | Not published | 2026-12-27 |
| nvidia/nemotron-3.5-super-vl:free | $0 | 1.0M | 20 | Provider-dependent | 200/day | Not published | 2026-12-27 |
| nvidia/nemotron-3.5-lightning:free | $0 | 1.0M | 20 | Provider-dependent | 200/day | Not published | 2026-12-27 |
| nvidia/nemotron-3-ultra-550b-a55b:free | $0 | 1.0M | 20 | Provider-dependent | Not published | Not published | 2026-12-27 |
| nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free | $0 | 250K | 20 | Provider-dependent | Not published | Not published | 2026-12-27 |
| google/lyria-3-pro-preview | $0 | 1M | 20 | Provider-dependent | 200/day | Not published | 2026-12-27 |
| google/lyria-3-clip-preview | $0 | 1M | 20 | Provider-dependent | 200/day | Not published | 2026-12-27 |
| reflection/beam-contributor | $0 | 1M | 20 | Provider-dependent | Not published | Not published | 2026-12-27 |
| stealth/glyph-cluster | $0 | 250K | 20 | Provider-dependent | 200/day | Not published | 2026-12-27 |

### Kimi For Coding (Moonshot AI)

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Kimi K3.1 Pro Highspeed | $0 | 1M | 60 | Not published | 1,000 | Not published | 2026-11-13 |
| Kimi K3-256K | $0 | 256K | 60 | Not published | 1,000 | Not published | 2026-11-13 |
| Kimi K3.1 Pro | $0 | 1M | 60 | Not published | 1,000 | Not published | 2026-11-13 |
| Kimi K3 | $0 | 1M | 60 | Not published | 1,000 | Not published | 2026-11-13 |
| kimi-for-coding | $0 | 1M | 60 | Not published | 1,000 | Not published | 2026-11-13 |
| Kimi For Coding HighSpeed | $0 | 256K | 60 | Not published | 1,000 | Not published | 2026-11-13 |

### Kiro (AWS)

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Claude Sonnet 4.5 | $0 | 200K | Not published | Not published | Not published | Not published | 2026-12-27 |
| Claude Haiku 4.5 | $0 | 200K | Not published | Not published | Not published | Not published | 2026-12-27 |
| DeepSeek 3.2 | $0 | 128K | Not published | Not published | Not published | Not published | 2026-12-27 |
| MiniMax M2.5 | $0 | 200K | Not published | Not published | Not published | Not published | 2026-12-27 |
| GLM-5 | $0 | 200K | Not published | Not published | Not published | Not published | 2026-12-27 |
| MiniMax M2.1 | $0 | 200K | Not published | Not published | Not published | Not published | 2026-12-27 |
| Qwen3 Coder Next | $0 | 256K | Not published | Not published | Not published | Not published | 2026-12-27 |

### Liquid AI

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| lfm3-1.7b | $0 (trial) | 262144 | Not published | Not published | Not published | Not published | 2026-12-27 |
| lfm3-vl-2b | $0 (trial) | 128000 | Not published | Not published | Not published | Not published | 2026-12-27 |
| lfm3-audio-2b | $0 (trial) | 32000 | Not published | Not published | Not published | Not published | 2026-12-27 |
| lfm3-omni-2b | $0 (trial) | 32000 | Not published | Not published | Not published | Not published | 2026-12-27 |
| lfm2.5-24b-a2b | $0 (trial) | 131072 | Not published | Not published | Not published | Not published | 2026-12-27 |
| d1.3-ultra | $0 (trial) | 65536 | Not published | Not published | Not published | Not published | 2026-12-27 |
| d1.2-ultra | $0 (trial) | 65536 | Not published | Not published | Not published | Not published | 2026-12-27 |

### Lovable

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Fable 5.1 (Frontier model) | $0 | Not published | Not published | Not published | Not published | 5 daily build credits (capped at 30/month on Free plan) | 2026-12-27 |

### Mistral La Plateforme

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| mistral-small-latest | $0 | 256K | 60 | 500K | Not published | Not published | 2026-12-10 |
| codestral-latest | $0 | 256K | 30 | 300K | Not published | Not published | 2026-12-10 |

### ModelScope

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| deepseek-ai/DeepSeek-V4-Flash-0731 | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-27 |
| deepseek-ai/DeepSeek-V4-Pro | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-27 |
| deepseek-ai/DeepSeek-V4-Pro-0813 | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-27 |
| deepseek-ai/DeepSeek-V4.1-Flash | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-27 |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-27 |
| deepseek-ai/DeepSeek-V4.1-Flash-1214 | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-27 |
| early-access/EA-29B-A4B | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-27 |
| MedAIBase/AntAngelMed | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-27 |
| meituan-longcat/LongCat-Flash-Lite | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-27 |
| MiniMax/MiniMax-M1-80k | $0 | 80K | 30 | Not published | Not published | Not published | 2026-12-27 |
| MiniMax/MiniMax-M3 | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-27 |
| mistralai/Mistral-Large-Instruct-2407 | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-27 |
| moonshotai/Kimi-K3.1-Pro | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-27 |
| MusePublic/Qwen-Image-Edit | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-27 |
| nex-agi/Nex-N2.5-mini | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-27 |
| nex-agi/Nex-N2.5-Pro | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-27 |
| opencompass/CompassJudger-1-32B-Instruct | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-27 |
| OpenGVLab/InternVL3_5-241B-A28B | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-27 |
| PaddlePaddle/ERNIE-4.5-0.3B-PT | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-27 |
| PaddlePaddle/ERNIE-4.5-21B-A3B-PT | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-27 |
| PaddlePaddle/ERNIE-4.5-300B-A47B-PT | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-27 |
| PaddlePaddle/ERNIE-4.5-VL-28B-A3B-PT | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-27 |
| Qwen/Qwen3.5-122B-A10B | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-27 |
| Qwen/Qwen3.5-27B | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-27 |
| Qwen/Qwen3.5-35B-A3B | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-27 |
| Qwen/Qwen3.5-397B-A17B | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-27 |
| Qwen/Qwen3.8-27B | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-27 |
| Qwen/Qwen3.8-Flash-Next | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-27 |
| Qwen/Qwen4-35B-A3B | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-27 |
| Shanghai_AI_Laboratory/Intern-S1 | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-27 |
| Shanghai_AI_Laboratory/Intern-S1-mini | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-27 |
| Shanghai_AI_Laboratory/Intern-S2-Preview | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-27 |
| stepfun-ai/Step-3.5-Flash | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-27 |
| stepfun-ai/Step-3.7-Flash | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-27 |
| stepfun-ai/Step-5-Preview | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-27 |
| XGenerationLab/XiYanSQL-QwenCoder-32B-2412 | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-27 |
| XGenerationLab/XiYanSQL-QwenCoder-32B-2504 | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-27 |
| XingChen-AGI/Xing4.0-29B-A4B | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-27 |
| XingChen-AGI/Xing4.0-29B-Intent | $0 | ModelScope offers free hosted inference for community models via OpenAI-compatible endpoints, subject to standard rate limits. | 30 | Not published | Not published | Not published | 2026-12-27 |
| XingChen-AGI/Xing4.1-Preview | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-27 |
| ZhipuAI/GLM-4.7-Flash | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-27 |
| ZhipuAI/GLM-5.2 | $0 | Not published | 30 | Not published | Not published | Not published | 2026-12-27 |

### Nous Portal

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| upstage/solar-mini-4-5:free | $0 | 512K | 50 | 500K | Not published | Not published | 2026-12-27 |

### NVIDIA NIM (build.nvidia.com)

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| bigcode/starcoder2-15b | $0 (trial credits) | Model-dependent | ~40 | Not published | Not published | Not published | 2026-12-27 |
| fastino/gliner2-pii | $0 (trial credits) | Model-dependent | ~40 | Not published | Not published | Not published | 2026-12-27 |
| google/gemma-3-12b-it | $0 (trial credits) | 128K | ~40 | Not published | Not published | Not published | 2026-12-27 |
| google/gemma-3-4b-it | $0 (trial credits) | 128K | ~40 | Not published | Not published | Not published | 2026-12-27 |
| minimaxai/minimax-m3.1-flash | $0 (trial credits) | 256K | ~40 | Not published | Not published | ~1,000 credits at signup (up to ~5,000) | 2026-12-27 |
| moonshotai/kimi-k3.1-pro | $0 (trial credits) | 1.0M | ~40 | Not published | Not published | Not published | 2026-12-27 |
| nvidia/ai-synthetic-video-detector | $0 (trial credits) | Model-dependent | ~40 | Not published | Not published | Not published | 2026-12-27 |
| nvidia/cosmos-reason2-8b | $0 (trial credits) | Model-dependent | ~40 | Not published | Not published | Not published | 2026-12-27 |
| nvidia/embed-qa-4 | $0 (trial credits) | 8K | ~40 | Not published | Not published | Not published | 2026-12-27 |
| nvidia/ising-calibration-1.5-31b | $0 (trial credits) | Model-dependent | ~40 | Not published | Not published | Not published | 2026-12-27 |
| nvidia/llama-3.1-nemoguard-8b-topic-control | $0 (trial credits) | 125K | ~40 | Not published | Not published | Not published | 2026-12-27 |
| nvidia/llama-3.1-nemotron-safety-guard-8b-v3 | $0 (trial credits) | 125K | ~40 | Not published | Not published | ~1,000 credits at signup (up to ~5,000) | 2026-12-27 |
| nvidia/llama-3.2-nemoretriever-1b-vlm-embed-v1 | $0 (trial credits) | 8K | ~40 | Not published | Not published | Not published | 2026-12-27 |
| nvidia/llama-3.2-nv-embedqa-1b-v1 | $0 (trial credits) | 8K | ~40 | Not published | Not published | Not published | 2026-12-27 |
| nvidia/nemotron-3-nano-omni-30b-a3b-reasoning | $0 (trial credits) | 250K | ~40 | Not published | Not published | Not published | 2026-12-27 |
| nvidia/nemotron-3-ultra-550b-a55b | $0 (trial credits) | 1.0M | ~40 | Not published | Not published | ~1,000 credits at signup (up to ~5,000) | 2026-12-27 |
| nvidia/nemotron-3.5-bolt-e4b | $0 (trial credits) | 125K | ~40 | Not published | Not published | Not published | 2026-12-27 |
| nvidia/nemotron-3.5-decision-8b | $0 (trial credits) | Not published | Not published | Not published | Not published | Not published | 2026-12-27 |
| nvidia/nemotron-3.5-embed-1b | $0 (trial credits) | 8K | ~40 | Not published | Not published | Not published | 2026-12-27 |
| nvidia/nemotron-3.5-embed-8b | $0 (trial credits) | 8K | ~40 | Not published | Not published | Not published | 2026-12-27 |
| nvidia/nemotron-3.5-lightning-30b-a3b | $0 (trial credits) | 256K | ~40 | Not published | Not published | ~1,000 credits at signup (up to ~5,000) | 2026-12-27 |
| nvidia/nemotron-3.5-super-vl-120b-a12b | $0 (trial credits) | 1M | ~40 | Not published | Not published | ~1,000 credits at signup (up to ~5,000) | 2026-12-27 |
| nvidia/nv-embedqa-mistral-7b-v2 | $0 (trial credits) | 32K | ~40 | Not published | Not published | Not published | 2026-12-27 |
| nvidia/nvclip | $0 (trial credits) | Model-dependent | ~40 | Not published | Not published | Not published | 2026-12-27 |
| nvidia/riva-translate-4b-instruct-v2 | $0 (trial credits) | Model-dependent | ~40 | Not published | Not published | Not published | 2026-12-27 |
| perplexity-ai/pplx-decider-v1.3 | $0 (trial credits) | Model-dependent | ~40 | Not published | Not published | Not published | 2026-12-27 |
| poolside/laguna-xs-2.1 | $0 (trial credits) | 256K | ~40 | Not published | Not published | ~1,000 credits at signup (up to ~5,000) | 2026-12-27 |
| qwen/qwen4-35b-a3b | $0 (trial credits) | Not published | Not published | Not published | Not published | Not published | 2026-12-27 |
| snowflake/arctic-embed-l | $0 (trial credits) | 512 | ~40 | Not published | Not published | Not published | 2026-12-27 |
| stepfun-ai/step-5-preview | $0 (trial credits) | 1M | ~40 | Not published | Not published | ~1,000 credits at signup (up to ~5,000) | 2026-12-27 |
| thinkingmachines/inkling-2-mini | $0 (trial credits) | Model-dependent | ~40 | Not published | Not published | Not published | 2026-12-27 |
| thinkingmachines/inkling-2-small | $0 (trial credits) | Model-dependent | ~40 | Not published | Not published | Not published | 2026-12-27 |
| z-ai/glm-5.3-flash | $0 (trial credits) | 1.0M | ~40 | Not published | Not published | ~1,000 credits at signup (up to ~5,000) | 2026-12-27 |

### Omni Hub AI

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| @cf/black-forest-labs/flux-1-schnell | $0 | Not published | Not published | Not published | Not published | Not published | 2026-12-27 |
| @cf/black-forest-labs/flux-2-dev | $0 | Not published | Not published | Not published | Not published | Not published | 2026-12-27 |
| @cf/black-forest-labs/flux-2-klein-4b | $0 | Not published | Not published | Not published | Not published | Not published | 2026-12-27 |
| @cf/black-forest-labs/flux-2-klein-9b | $0 | Not published | Not published | Not published | Not published | Not published | 2026-12-27 |
| @cf/deepgram/flux | $0 | Not published | Not published | Not published | Not published | Not published | 2026-12-27 |
| airforce/flux-1.1-pro | $0 | Not published | Not published | Not published | Not published | Not published | 2026-12-27 |
| airforce/flux.1-kontext-pro | $0 | Not published | Not published | Not published | Not published | Not published | 2026-12-27 |
| image/Flux.1-Schnell fp8 (Compact) | $0 | Not published | Not published | Not published | Not published | Not published | 2026-12-27 |
| image/flux-3d | $0 | Not published | Not published | Not published | Not published | Not published | 2026-12-27 |
| image/flux-anime | $0 | Not published | Not published | Not published | Not published | Not published | 2026-12-27 |
| image/flux-realism | $0 | Not published | Not published | Not published | Not published | Not published | 2026-12-27 |
| g4f-space/AnyProvider:flux | $0 | Not published | Not published | Not published | Not published | Not published | 2026-12-27 |
| llm7/flux-2-pro | $0 | Not published | Not published | Not published | Not published | Not published | 2026-12-27 |
| google/gemini-4-hydrogen | $0 | Not published | Not published | Not published | Not published | Not published | 2026-12-27 |

### OpenCode Zen

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Big Pickle | $0 | Not published | Not published | Not published | Not published | Not published | 2026-12-27 |
| Muse Ember 1.1 Free | $0 | Not published | Not published | Not published | Not published | Not published | 2026-12-27 |
| Tidepool Alpha Free | $0 | 1M | Not published | Not published | Not published | Not published | 2026-12-27 |
| Iceman Free | $0 | Not published | Not published | Not published | Not published | Not published | 2026-12-27 |
| DeepSeek V4.1 Flash 1214 Free | $0 | Not published | Not published | Not published | Not published | Not published | 2026-12-27 |
| Flint 1.1 Free | $0 | Not published | Not published | Not published | Not published | Not published | 2026-12-27 |
| Hy4.1 flash Free | $0 | Not published | Not published | Not published | Not published | Not published | 2026-12-27 |
| MiMo-V2.6-Flash Free | $0 | Not published | Not published | Not published | Not published | Not published | 2026-12-27 |
| Nemotron 3.5 Lightning Free | $0 | Not published | Not published | Not published | Not published | Not published | 2026-12-27 |
| Nemotron 3.5 Super VL Free | $0 | Not published | Not published | Not published | Not published | Not published | 2026-12-27 |
| Jev 1.13 Free | $0 | Not published | Not published | Not published | Not published | Not published | 2026-12-27 |

### OpenCSG

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| deepseek-v4.1-flash-1017 | Trial credits (CNY 30 token voucher) | Not published | Not published | Not published | Not published | Not published | 2026-12-27 |

### OpenRouter

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| prime-intellect/intellect-4:free | $0 | 1M | 20 | Provider-dependent | 50 (below $10 credits) / 1,000 ($10+ credits) | Not published | 2026-12-27 |
| google/lyria-4 | $0 | 1M | 20 | Provider-dependent | 50 (below $10 credits) / 1,000 ($10+ credits) | Not published | 2026-12-27 |
| scaledown/toolcall:free | $0 | 1M | 20 | Provider-dependent | 50 (below $10 credits) / 1,000 ($10+ credits) | Not published | 2026-12-27 |
| ~recursive/flint-latest:free | $0 | 256K | 20 | Provider-dependent | 50 (below $10 credits) / 1,000 ($10+ credits) | Not published | 2026-12-27 |
| recursive/flint-v1.1:free | $0 | 256K | 20 | Provider-dependent | 50 (below $10 credits) / 1,000 ($10+ credits) | Not published | 2026-12-27 |
| liquid/lfm-3-1.7b:free | $0 | 256K | 20 | Provider-dependent | 50 (below $10 credits) / 1,000 ($10+ credits) | Not published | 2026-12-27 |
| nvidia/nemotron-3.5-super-vl:free | $0 | 1M | 20 | Provider-dependent | 50 (below $10 credits) / 1,000 ($10+ credits) | Not published | 2026-12-27 |
| ~z-ai/glm-latest:free | $0 | 1M | 20 | Provider-dependent | 50 (below $10 credits) / 1,000 ($10+ credits) | Not published | 2026-12-27 |
| z-ai/glm-5.3:free | $0 | 1M | 20 | Provider-dependent | 50 (below $10 credits) / 1,000 ($10+ credits) | Not published | 2026-12-27 |
| nvidia/nemotron-3.5-lightning:free | $0 | 1M | 20 | Provider-dependent | 50 (below $10 credits) / 1,000 ($10+ credits) | Not published | 2026-12-27 |
| nvidia/nemotron-3-ultra-550b-a55b:free | $0 | 1M | 20 | Provider-dependent | 50 (below $10 credits) / 1,000 ($10+ credits) | Not published | 2026-12-27 |
| nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free | $0 | 250K | 20 | Provider-dependent | 50 (below $10 credits) / 1,000 ($10+ credits) | Not published | 2026-12-27 |
| google/gemma-4-26b-a4b-it:free | $0 | 256K | 20 | Provider-dependent | 50 (below $10 credits) / 1,000 ($10+ credits) | Not published | 2026-12-27 |
| google/gemma-4-31b-it:free | $0 | 256K | 20 | Provider-dependent | 50 (below $10 credits) / 1,000 ($10+ credits) | Not published | 2026-12-27 |
| google/lyria-3-pro-preview | $0 | 1M | 20 | Provider-dependent | 50 (below $10 credits) / 1,000 ($10+ credits) | Not published | 2026-12-27 |
| google/lyria-3-clip-preview | $0 | 1M | 20 | Provider-dependent | 50 (below $10 credits) / 1,000 ($10+ credits) | Not published | 2026-12-27 |
| particle-ai/particle-1:free | $0 | 1M | 20 | Provider-dependent | 50 (below $10 credits) / 1,000 ($10+ credits) | Not published | 2026-12-27 |
| perplexity/pplx-decider-v1.3:free | $0 | 262K | 20 | Provider-dependent | 50 (below $10 credits) / 1,000 ($10+ credits) | Not published | 2026-12-28 |
| perplexity/pplx-decider-flash-v1.3:free | $0 | 262K | 20 | Provider-dependent | 50 (below $10 credits) / 1,000 ($10+ credits) | Not published | 2026-12-28 |
| langchain/raven-1:free | $0 | 5M | 20 | Provider-dependent | 50 (below $10 credits) / 1,000 ($10+ credits) | Not published | 2026-12-28 |
| antdigital/lingdt-decision-fast-1.0:free | $0 | 32K | 20 | Provider-dependent | 50 (below $10 credits) / 1,000 ($10+ credits) | Not published | 2026-12-28 |
| respan/span-01-lite:free | $0 | Not published | 20 | Provider-dependent | 50 (below $10 credits) / 1,000 ($10+ credits) | Not published | 2026-12-28 |

### OVHcloud AI Endpoints

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| solaria-3 | $0 | Model-dependent | 2/min per IP | Not published | Not published | Not published | 2026-12-27 |
| qwen-3-5-397b | $0 | Model-dependent | 2/min per IP | Not published | Not published | Not published | 2026-12-27 |
| nemotron3-nano-30b | $0 | Model-dependent | 2/min per IP | Not published | Not published | Not published | 2026-12-27 |
| qwen3-vl-30b-a3b | $0 | Model-dependent | 2/min per IP | Not published | Not published | Not published | 2026-12-27 |
| nvr-tts-es-es | $0 | Model-dependent | 2/min per IP | Not published | Not published | Not published | 2026-12-27 |
| olala-v1-0-summarise | $0 | Model-dependent | 2/min per IP | Not published | Not published | Not published | 2026-12-27 |
| clef-flash | $0 | Model-dependent | 2/min per IP | Not published | Not published | Not published | 2026-12-27 |
| gpt-oss-20b | $0 | Model-dependent | 2/min per IP | Not published | Not published | Not published | 2026-12-27 |
| nvr-tts-it-it | $0 | Model-dependent | 2/min per IP | Not published | Not published | Not published | 2026-12-27 |
| qwen-3-5-9b | $0 | Model-dependent | 2/min per IP | Not published | Not published | Not published | 2026-12-27 |
| qwen-3-8-27b | $0 | Model-dependent | 2/min per IP | Not published | Not published | Not published | 2026-12-27 |
| olala-v1-0-translate | $0 | 8K | 2/min per IP | Not published | Not published | Not published | 2026-12-27 |
| whisper-large-v3 | $0 | Model-dependent | 2/min per IP | Not published | Not published | Not published | 2026-12-27 |
| qwen3-6-35b-a3b | $0 | Model-dependent | 2/min per IP | Not published | Not published | Not published | 2026-12-27 |
| deepseek-v4-1-flash-1017 | $0 | Model-dependent | 2/min per IP | Not published | Not published | Not published | 2026-12-27 |
| laguna-xs-2-1 | $0 | Model-dependent | 2/min per IP | Not published | Not published | Not published | 2026-12-27 |
| qwen-guard-gen-8b | $0 | 32K | 2/min per IP | Not published | Not published | Not published | 2026-12-27 |
| olala-v1-0-mini-7a1b | $0 | Model-dependent | 2/min per IP | Not published | Not published | Not published | 2026-12-27 |
| mistral-small-3-2-24b-instruct-2506 | $0 | Model-dependent | 2/min per IP | Not published | Not published | Not published | 2026-12-27 |
| nvr-tts-de-de | $0 | Model-dependent | 2/min per IP | Not published | Not published | Not published | 2026-12-27 |
| nvr-tts-en-us | $0 | Model-dependent | 2/min per IP | Not published | Not published | Not published | 2026-12-27 |
| nemotron3-omni-30b | $0 | Model-dependent | 2/min per IP | Not published | Not published | Not published | 2026-12-27 |
| whisper-large-v3-turbo | $0 | Model-dependent | 2/min per IP | Not published | Not published | Not published | 2026-12-27 |
| gemma-4-26b-a4b | $0 | Model-dependent | 2/min per IP | Not published | Not published | Not published | 2026-12-27 |
| qwen3-embedding-8b | $0 | Model-dependent | 2/min per IP | Not published | Not published | Not published | 2026-12-27 |
| gpt-oss-120b | $0 | Model-dependent | 2/min per IP | Not published | Not published | Not published | 2026-12-27 |
| qwen-guard-gen-06b | $0 | 32K | 2/min per IP | Not published | Not published | Not published | 2026-12-27 |
| bge-m3 | $0 | Model-dependent | 2/min per IP | Not published | Not published | Not published | 2026-12-27 |

### Qoder

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Basic models | $0 | Not published | Not published | Not published | Subject to daily limits | Subject to monthly limits | 2026-12-27 |

### Replit (Starter)

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Intelligent model routing (auto-selected) | $0 | Not published | Not published | Not published | Not published | Not published | 2026-12-27 |

### Requesty

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| nvidia/nemotron-3.5-lightning-30b-a3b | $0 | 1M | Not published | Not published | 200/day shared | Not published | 2026-12-27 |
| nvidia/nemotron-3-ultra-550b-a55b | $0 | 1M | Not published | Not published | 200/day shared | Not published | 2026-12-27 |
| nvidia/nemotron-3-nano-omni-30b-a3b-reasoning | $0 | 128K | Not published | Not published | 200/day shared | Not published | 2026-12-27 |
| google/gemma-4-31b-it | $0 | 256K | Not published | Not published | 200/day shared | Not published | 2026-12-27 |

### SambaNova Cloud

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| gpt-oss-120b | $0 (free tier) | 131072 | 20 | Not published | 20 | 200000 | 2026-12-27 |
| gemma-4-31B-it | $0 (free tier) | 131072 | 20 | Not published | 20 | 200000 | 2026-12-27 |

### SCNet

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Kimi K2.7 Code | $0 (100M free tokens promo) | 256K | Not published | Not published | Not published | Not published | 2026-12-20 |
| Qwen3.8 Flash | $0 (100M free tokens promo) | 1.0M | Not published | Not published | Not published | Not published | 2026-12-20 |
| MiniMax-M2.5 | $0 (100M free tokens promo) | 128K | Not published | Not published | Not published | Not published | 2026-12-20 |
| DeepSeek V4 Flash | $0 (100M free tokens promo) | 1.0M | Not published | Not published | Not published | Not published | 2026-12-20 |
| DeepSeek V4 Pro 0813 | $0 (100M free tokens promo) | 1.0M | Not published | Not published | Not published | Not published | 2026-12-20 |
| GLM-5.3 | $0 (100M free tokens promo) | 1.0M | Not published | Not published | Not published | Not published | 2026-12-20 |
| MiniMax-M3 | $0 (100M free tokens promo) | 1M | Not published | Not published | Not published | Not published | 2026-12-20 |
| MiniMax-M2.7 | $0 (100M free tokens promo) | 200K | Not published | Not published | Not published | Not published | 2026-12-20 |
| Qwen3.8 Max | $0 (100M free tokens promo) | 1.0M | Not published | Not published | Not published | Not published | 2026-12-20 |
| DeepSeek V4 Pro | $0 (100M free tokens promo) | 1.0M | Not published | Not published | Not published | Not published | 2026-12-20 |
| Kimi K2.6 | $0 (100M free tokens promo) | 256K | Not published | Not published | Not published | Not published | 2026-12-20 |
| Kimi K2.5 | $0 (100M free tokens promo) | 256K | Not published | Not published | Not published | Not published | 2026-12-20 |

### SiliconFlow

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| deepseek-ai/DeepSeek-R1 | $0 (trial credits) | 64k | Not published | Not published | Not published | Not published | 2026-12-27 |
| deepseek-ai/DeepSeek-V3 | $0 (trial credits) | 64k | Not published | Not published | Not published | Not published | 2026-12-27 |
| deepseek-ai/deepseek-vl2 | $0 (trial credits) | 64k | Not published | Not published | Not published | Not published | 2026-12-27 |
| Qwen/Qwen2.5-Coder-32B-Instruct | $0 (trial credits) | 32k | Not published | Not published | Not published | Not published | 2026-12-27 |
| Qwen/QVQ-72B-Preview | $0 (trial credits) | 32k | Not published | Not published | Not published | Not published | 2026-12-27 |
| stabilityai/stable-diffusion-xl-base-1.0 | $0 (trial credits) | Not published | Not published | Not published | Not published | Not published | 2026-12-27 |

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

### Synap by Linkrra

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| qwen3-coder-30b | $0 (100,000 tokens/day account allowance) | 98.3K | 10 | Not published | 50 | 100000 | 2026-12-27 |

### Trae (ByteDance)

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Frontier models (bundled, auto-selected) | $0 (limited allowance, 5,000 autocompletions/month) | Not published | Not published | Not published | Not published | Not published | 2026-12-25 |

### v0 (Vercel)

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| GPT-6 Luna | $0 | Not published | Not published | Not published | 7 messages | Not published | 2026-12-27 |
| GPT-6.1 Sol | $0 | Not published | Not published | Not published | 7 messages | Not published | 2026-12-27 |
| GPT-6 Astra | $0 | Not published | Not published | Not published | 7 messages | Not published | 2026-12-27 |

### Windsurf

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SWE-2 Flash Medium | $0 (Free with no end date in Devin Desktop and Devin CLI on Pro, Max, and Teams plans) | Standard | Not published | Not published | Not published | Not published | 2026-12-27 |
| SWE-2 | $0 (Free with no end date in Devin Desktop and Devin CLI on Pro, Max, and Teams plans) | Standard | Not published | Not published | Not published | Not published | 2026-12-27 |
| SWE-2.1 | $0 (Free with no end date in Devin Desktop and Devin CLI on Pro, Max, and Teams plans) | Standard | Not published | Not published | Not published | Not published | 2026-12-27 |

### Z.AI (Zhipu)

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| GLM-4.7-Flash | $0 | 203K | Not published | Not published | Not published | Not published | 2026-12-27 |
| GLM-4.5-Flash | $0 | 203K | Not published | Not published | Not published | Not published | 2026-12-27 |
| GLM-4.6V-Flash | $0 | 125K | Not published | Not published | Not published | Not published | 2026-12-27 |

### System Duo

| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| mobius-1 | $0 | Not published | 20 | 60K | 756K | Not published | 2026-12-28 |
| mobius-1-flash | $0 | Not published | 20 | 60K | 756K | Not published | 2026-12-28 |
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
