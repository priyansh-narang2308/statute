> **PHASE 1.5 CORRECTED COPY** (2026-11-23). The original is preserved unchanged at `research/09_CLAUDE_CODE_INTEGRATION.md`.
> The errata below **override** any conflicting statement in the original text that follows. Numbers in (#n) refer to the findings table in [00_PHASE1_FORENSIC_AUDIT](../00_PHASE1_FORENSIC_AUDIT.md).
>
> - Plugin skills advise estimate-first; training skill has no estimate and no confirmation step (#22).

---

# 09 — Claude Code Integration

Sources:
- docs `/tools/claude-plugin/`, `/tools/mcp/`, `/oauth/`
- GitHub `adaptionlabs/adaption-claude-plugin`: README and skills `adaption-dataset`, `adaption-invent`, `adaption-training`

Accessed 2026-11-20. **Nothing was installed or authenticated in Phase 1.**

## 1. Integration options

| Option | Setup (documentation-derived) | Auth | Pros | Cons |
|---|---|---|---|---|
| **Claude Code plugin** | `claude plugin marketplace add adaptionlabs/adaption-claude-plugin` → `claude plugin install adaption@adaption` → `/reload-plugins` → `/mcp` → Authenticate | OAuth 2.1 (browser) | Bundles MCP and 3 skills with workflow guidance (estimate-first, confirmation before spend) | Needs Claude Code v2.1.273+; the skills' hyperparameter ranges conflict with the docs |
| Raw MCP server | Add `https://api.prod.adaptionlabs.ai/api/v1/mcp` as an HTTP MCP server | OAuth or `Authorization: Bearer pt_live_…` | Same tools, no skills | Manual configuration |
| Python SDK | `pip install adaption` (0.19.0), `ADAPTION_API_KEY` | API key | Full API, including things MCP lacks (extend_trajectories, custom_evals, Forge launch?, cancel) | Must write scripts |
| REST | curl / httpx | Bearer | Total control | Most work |

## 2. MCP tool catalog (VERIFIED from the docs tool list)

| Group | Tools | Spends credits? |
|---|---|---|
| Read | list_datasets, get_dataset, get_dataset_status, get_dataset_evaluation, get_dataset_export_links, list_invent_domains, list_training_models, list_autoscientist_runs, get_autoscientist_run, recommend_autoscientist_hyperparameters | No (INFERRED) |
| Data write | import_dataset, run_dataset_adaptation, augment_dataset, translate_dataset, localize_dataset, combine_datasets, generate_dataset (invent) | Yes; most support `estimate` |
| Training write | create_autoscientist_run (`voucher` supported) | **Yes; no estimate** |

**Not in the MCP list:** extend_trajectories, custom_evals, Forge preprocessing, download of model weights (INFERRED from the list's contents). We would use the SDK for these.

OAuth scopes are `adaption-mcp:read` and `adaption-mcp:write`. A **read-only** session is possible (VERIFIED scope names) — a useful safety rail.

## 3. Skills (what they instruct the agent to do)

- **adaption-dataset:**
  - import → map columns → estimate → confirm with the user → adapt → evaluate
  - Warns that `prompt` + `completion` mappings drive everything else
- **adaption-invent:**
  - Write a detailed `dataset_prompt` that pins the output format (examples: "A, B, C, or D with no additional text"; JSON with named keys)
  - Estimate first, then generate
  - An invented dataset needs no adaptation
- **adaption-training:**
  - list models → recommend hyperparams → create a run with explicit user confirmation → poll → download
  - Lists HP ranges that differ from the docs

## 4. Recommended operating model for Phase 2+ (proposal, not executed)

```mermaid
flowchart LR
  A[Claude Code session] -->|read-only MCP scope| B[Explore: domains, models, estimates]
  A -->|Python SDK scripts in repo| C[Mutations: invent, adapt, augment, AutoScientist]
  C --> D[(Run log: run_ids, dataset_ids, estimates, costs)]
  A --> E[Local eval harness: base vs LoRA on frozen test set]
  E --> F[Report + model card + Kaggle notebook]
```

| Principle | Implementation |
|---|---|
| Every paid action is reviewable | All mutations go through committed Python scripts with `estimate=True` dry-run default and a `--confirm` flag |
| Credit ledger | `runs/ledger.jsonl` records the timestamp, operation, estimate, actual change in available_credits, and id |
| Secrets | `ADAPTION_API_KEY` in `.env`, git-ignored; never in notebooks published to Kaggle |
| Reproducibility | Pin `adaption==0.19.0`; record SDK version; save every config JSON |
| MCP for exploration | Install the plugin only when you authorize it; prefer read scope during exploration |

## 5. Pre-install checklist (needs user authorization)
1. Confirm the Claude Code version is ≥ 2.1.273.
2. Decide between the plugin (OAuth) and an API key.
3. Create a dedicated API key for this project and record where it is stored.
4. Verify the balance with a free estimate call.
