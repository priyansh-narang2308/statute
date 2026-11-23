# 03 — Zero-Cash Technology Stack

**Rule:** if anything below starts to require payment, stop and use the fallback. Never substitute a paid service silently.

**Column key:**
- **Free?** — whether the tool is genuinely free
- **Limit** — usage limits that apply
- **Reg?** — whether account registration is needed
- **Card?** — whether a credit card is needed
- **Accidental-charge risk** — whether usage can cause a charge we didn't intend

| Component | Purpose | Free? | Limit | Reg? | Card? | Accidental-charge risk | Free fallback |
|---|---|---|---|---|---|---|---|
| Python 3.13 + venv (installed) | All tooling | Yes | — | No | No | None | — |
| `adaption` SDK 0.19.0 (PyPI) | Platform calls | Yes (software) | Calls spend credits | API key needed | No | **Spends credits, not cash.** Only possible with explicit approval and a spend-guard wrapper. | App UI |
| pydantic, jsonschema | Output schema + validation | Yes (MIT) | — | No | No | None | stdlib json |
| Faker (MIT) | Synthetic names and addresses (no real persons) | Yes | — | No | No | None | Hand lists |
| `num2words` (LGPL) or own Indian-numbering function | Amount-in-words (lakh/crore) | Yes | — | No | No | None | Own code (preferred, to avoid licence mixing) |
| reportlab (BSD) / HTML → PDF via local Chrome | Render demo invoices as documents | Yes | — | No | No | None | Plain text |
| **Ollama** (installed, MIT) or **MLX-LM** (MIT) | Local inference of ≤9B models: baselines and fine-tuned evaluation | Yes | 16 GB RAM, **17 GB disk** | No | No | None | llama.cpp |
| Hugging Face Hub | Download base weights; publish model + dataset | Yes (public repos) | Storage soft limits | Yes (free account) | No | None (do not buy Pro) | Kaggle |
| Kaggle | Required model listing; free GPU notebooks (T4×2 / P100, ~30 h/week) | Yes | GPU quota; phone verification for GPU | Yes | No | None | Local Mac |
| Adaption Responses API | Hosted baselines on the **dev set only** | Spends credits | Cheap (deepseek-v4-flash 0.045 / 0.14 credits per 1M tokens) | Account exists | No | Credits only | Local Ollama |
| GitHub (public repo) | Code, reproducibility | Yes | — | Yes | No | None (no Actions minutes needed) | HF Space repo |
| HF Spaces (CPU basic) | Optional public demo | Yes | CPU only, sleeps when idle | Yes | No | Avoid paid hardware upgrades | Local Gradio + screen recording |
| Gradio (Apache-2.0) | Demo UI | Yes | — | No | No | None | Streamlit |
| scipy / statsmodels / numpy | Bootstrap, McNemar, sign test | Yes | — | No | No | None | Own code |
| matplotlib | Figures | Yes | — | No | No | None | Adaption Visualize |
| Adaption Visualize | Dataset and eval diagnostics (pillar 3) | Free plan feature; credit cost UNKNOWN | — | Account | No | Credits only | matplotlib |
| CBIC / GST Council official texts | Rule source (Rule 46, rate notifications) | Free public | — | No | No | None | — |

**Do not use:**
- OpenAI / Anthropic / Google paid APIs
- Colab Pro
- paid HF Inference Endpoints
- any card-gated "free trial"

**Accidental-charge controls:**
1. Never add a payment method to Adaption, HF or Kaggle.
2. Store the Adaption API key in `.env`, gitignored.
3. A spend-guard wrapper refuses any non-estimate call unless the env var `ADAPTION_SPEND_APPROVED=<operation-id>` matches the approved proposal.
