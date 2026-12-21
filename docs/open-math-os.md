# Open Math OS field guide

**Reference snapshot, 21 December 2026.** The [official reference](https://os.openmathmodel.org/v1/doc) and [OpenAPI document](https://os.openmathmodel.org/v1/openapi.json) reported API v0.72.3, OpenAPI 3.1.0 and 191 paths. The following is a design for using the research-relevant operations. The setup examples have been inspected. Account access, quotas and individual model behavior still need live verification.

## Credentials

Use separate clients with explicit, immutable origins. A key never travels to another provider. Do not use a single global `OPENAI_BASE_URL`, follow authenticated redirects to another origin, or expose a credential to agents, subprocesses, prompts, errors, traces or request dumps.

| Local name | Scope and destination | When needed |
| --- | --- | --- |
| `OPENMATHOS_API_KEY` | Model key, prefix `nuc_ak_`, issued by an owner or admin for one project. Bearer to `https://os.openmathmodel.org/v1`. | Ordinary workers. Calls count against the team's quota. |
| `OPENAI_API_KEY` | OpenAI bearer, only to `https://api.openai.com/v1`. | An eligible Professor consultation only |
| `OPENMATHOS_PLATFORM_KEY` | Platform key, prefix `nuc_oc_`, acts as the account across its teams. Same Open Math OS base, distinct client and permissions. | Optional, explicitly scoped native operations only |

**Local handoff.** At kickoff the two credentials were in unsaved editor buffers. The simplest proposed loader accepts environment variables first, or two explicitly named, ignored files, `.secrets/openmathos.txt` and `.secrets/openai.txt`. Save each buffer to its corresponding path. Support either one raw value or the single nonblank value following a line containing only `---` for Open Math OS or `...` for OpenAI. Reject missing, conflicting or ambiguous values without echoing them. Check ignored and untracked status before loading. Never search the rest of the filesystem for keys. The runner need not read OpenAI credentials until the gate passes. Offline work requires none.

The Open Math OS key type is important. A Platform key can discover models, yet it cannot stand in for a project Model key at inference. A Model key cannot operate a cloud project. Missing Platform access does not block the direct council. No API key belongs in a committed example, issue, release or PR.

## Initial assignments

The [OpenClaw guide](https://os.openmathmodel.org/v1/doc/openclaw) lists ten original model IDs. The [public showcase](https://www.openmathmodel.org/) shows a smaller set. These are **proposed starting assignments**, not measured strengths or a claim that all ten are enabled for this project. The guide's context figures are approximate total windows. Discover exact capacities before scheduling.

| Model and original ID | Guide input / context | Initial roles | First calibration |
| --- | --- | --- | --- |
| DeepSeek V4.1 Flash 1214 · `deepseek/deepseek-v4.1-flash` | text + image, ~1M | Experimental programmer, counterexample searcher, Lean tactic repair | Reproduce a small exact witness and fix a failing lemma |
| Kimi K3.1 Pro · `moonshotai/kimi-k3.1-pro` | text + image, ~1M | Research lead, proof author, structural solver | Turn a proposed reduction into a complete implication with constants |
| Mistral 5 Flash · `mistralai/mistral-5-flash` | text + image, ~1M | Literature scout, source extractor, alternative strategist | Locate the exact theorem and distinguish a near match |
| Mistral 5 Nano · `mistralai/mistral-5-nano` | text + image, ~1M | Symbol indexer, citation normalizer, experiment case generator | Detect a variable collision and deduplicate versioned sources |
| Mistral Large 4 · `mistralai/mistral-large-4-0` | text + image, ~1M | Adversarial referee B, conceptual expositor, proof editor | Catch a false converse and produce a faithful proof map |
| Muse Spark Open · `meta/muse-spark-open` | text + image, ~1M | Geometric brainstormer, figure reader, example builder | Recover diagram hypotheses and separate observations from claims |
| Inkling 2 Small · `thinkingmachines/inkling-2-small` | text + image, 262,144 | Notation editor, hypothesis extractor, ledger curator | Round-trip a statement with nested scopes and overloaded symbols |
| GLM 5.3 Flash · `z-ai/glm-5.3-flash` | text + image, ~1M | Source checker, test programmer, Lean library scout | Check applicability and identify an exact library declaration |
| GLM 5.3 · `z-ai/glm-5.3` | text, ~1M | Reconstruction referee A, rigorous solver, Lean translator | Reconstruct a missing inference and audit its quantifier order |
| Nemotron 3 · `nvidia/nemotron-3-super-120b-a12b` | text, 262,144 | Independent skeptic, numerical replicator, special-case solver | Find a boundary failure and reproduce it independently |

Assign roles per artifact, never permanently. Different Mistral variants count as one family for independence, as do the two GLMs. Do not let an author, substantive contributor or editor review their own result. For example, with Kimi as author, GLM and Mistral Large may review only if they have stayed out of drafting. A model can hold other jobs on a different ticket. Use one worker for a small task. The table is a roster, not a ten-call minimum.

## Direct Model API

1. **Discover.** Send `GET /v1/models` with the Model bearer, no body, no `client_version`, no Anthropic headers and normally no limit. This gives original IDs in `data[]`. When paginated, advance `after_id` from `last_id` while `has_more`, failing on repeated cursors. `client_version` can select a Codex catalog shape. Epoch creation dates mean unknown.
2. **Snapshot.** Save a sanitized catalog and digest per run. Read `id`, `owned_by`, `name`, `input_modalities`, `context_window`, `supported_reasoning_efforts`, `default_reasoning_effort` and `capabilities`. Use `id` verbatim. `context_length` mirrors the context window and `input` mirrors modalities. Never infer an output limit, release date, tool availability or actual account quota from those fields.
3. **Bind.** Intersect live IDs with the configured roster, allowed modalities and role qualifications. Report absent models. Assign newly discovered IDs provisional roles such as notation extraction and case generation for calibration. Require a reviewed family mapping before blind review. Lock the roster, transport, prompt versions and effective settings for a benchmark block. No mid-block substitutions.
4. **Choose reasoning.** Named levels are model-specific and ordered low to high. Use the explicit default field or omit an override. A list of `off` and `on` indicates a switch, mapped in Chat Completions to `reasoning.enabled` as a boolean. An empty list declares no configurable choice. Do not turn `on` into an effort string. Begin with defaults, then compare a supported higher level on difficult tasks in a separate experiment. Confirm accepted fields by a bounded probe.
5. **Call.** Use `POST /v1/chat/completions` as the initial worker transport, with `model` and `messages`. Omit team and project. One request produces one answer, and `n` is ignored. Make separate, metered calls for independent samples. Initially request non-streaming text with a typed result envelope, validate locally and bound any repair. Use structured output or tools only after model-specific checks.
6. **Account.** Save finish status, usage as returned, timings, provider and model identity, request ID when present and sanitized error class. Unknown billing or token fields stay unknown. Include tool overhead and retries. Never classify truncation, an interrupted stream or a schema failure as a mathematical answer.

| Alternative | Contract and use |
| --- | --- |
| `POST /v1/responses` | OpenAI Responses format, stateless on Open Math OS. Resend full required `input`. The proxy refuses `previous_response_id`. Use HTTP, with WebSockets disabled as in the Codex guide. |
| `POST /v1/messages` | Anthropic format. Its SDK takes the origin without `/v1` and a bearer auth token. Original IDs or Claude-compatible aliases select the same underlying models. Do not count aliases as separate models. |
| Anthropic discovery | `anthropic-version` or `x-api-key` selects aliases and normally 20 entries per page. The header alternative is for discovery. Use bearer for inference and original IDs for OpenAI-style calls. |
| Streaming | The three inference routes document SSE when `stream` is true. Parse the selected protocol's events and terminal condition. Preserve incomplete work separately. |

**Transport faults.** Stop on authentication, permission, quota exhaustion or invalid configuration. Respect provider backoff for transient rate limits, distinguish them from exhausted quotas, and bound retries by remaining time and reserved spend. Treat model service errors as provider-specific. An uncertain outcome after dispatch is pending reconciliation. Do not automatically repeat a possibly billed generation. Cache completed calls for resume only. An experimental replicate must create fresh requests.

Do not assume these endpoints grant the app's web search, Lean, shell, project files, memory or Ultramath. Use explicitly brokered tools for the direct council. This makes the information boundary reproducible across worker families.

## Native Platform API and Ultramath

The Platform client is an optional comparison and research integration. Its authority is wider. Allowlist operations, team, project and scratch paths. Keep it out of worker environments. A native session may have project memory. Use a clean, dedicated project for any comparison and record the isolation achieved.

| Step | Operation and check |
| --- | --- |
| Resolve | Use JSON `POST /v1/orgs` then `org_projects` with the selected team. Verify the requested project, never pick by list position. `org_models` describes team settings. `org_model_usage` is team-wide, so minimize any retained data. |
| Prepare | For VM-dependent operations, `409 asleep` indicates a sleeping VM. If the run permits it, `wake` with team returns `202` while preparing. Poll with a deadline until ready. Ordinary pages use `next` as `after`. Platform refusals include `error` and `code`. |
| Discover | `POST /v1/model_catalog` gives chat models, display metadata and separate `swarm_models` and `busy_swarm_models`. Historical display entries are insufficient for eligibility. `skill_catalog` lists authenticated metadata, without downloading skills. |
| Start | `chat_create` with team, project and optional title returns a session. `chat_say` takes team, project, session, text and coordinator `model`. Set `reasoning_mode` to `ultramath` on **each** intended message. It uses maximum effort. |
| Route | `subagent_model` is guidance, chosen from offered swarm IDs or `unrestricted`. Omitting it invokes a runtime default. A busy selection can return `409 subagent_model_busy`. Refresh and record a blocked arm instead of silently switching. This field requires Ultramath mode. |
| Observe | A `message_id` acknowledges the request. It does not establish swarm start, completion or success. Read `session_history` records by `seq`, `kind` and `at_ms`, deduplicate pages and track tool outcomes. Page size defaults to 50, maximum 200. A quiet page is not a completion event. |
| Stop | `chat_stop` with team, project and session normally interrupts the turn and stops starting or running swarms, preserving history. `stop_ultramath: false` leaves swarms running. Older runtimes can refuse full stop. Check the outcome and flag unknown active work. |
| Retrieve | `files_list` paginates paths. `files_download` and `files_upload` use raw bytes and JSON in `x-nucleus-arg`. Upload replaces the target, up to 512 MiB. Prefer unique scratch paths and verify retrieved hashes. Project zip downloads include chats and use a single-use 30-second ticket. Avoid bulk export. |

The [Nucleus runtime](https://github.com/openmathmodel/open-math-harness/tree/687f2a20dc6ff552d3c881e10910b46c13e84e2a) illustrates [direction deduplication](https://github.com/openmathmodel/open-math-harness/blob/687f2a20dc6ff552d3c881e10910b46c13e84e2a/prompts/templates/agents/swarm/duplicate_check.md), [coordinator review](https://github.com/openmathmodel/open-math-harness/blob/687f2a20dc6ff552d3c881e10910b46c13e84e2a/prompts/templates/agents/swarm/coordinator.md), a shared findings board, confined workspaces, fixed-target Lean search and project memory. Internal agent tools are not public REST paths. No standalone Lean execution endpoint appeared in the reviewed API. Verify downloaded work independently. The upstream runtime also depends on its Linux deployment environment. The initial plan avoids a local Nucleus deployment.

## Fixed Professor

[OpenAI's model catalog](https://developers.openai.com/api/docs/models) names [GPT-6.3 Astra](https://developers.openai.com/api/docs/models/gpt-6.3-astra) as the flagship. Pin `gpt-6.3-astra` in the OpenAI Responses client, set `reasoning.effort` to `max`, omit `reasoning.mode` and use a bounded output budget. The [reasoning guide](https://developers.openai.com/api/docs/guides/reasoning#reasoning-mode) explicitly excludes Pro mode for this model. Do not copy the earlier ProofCouncil Astra Pro configuration. Record requested and returned IDs. No dated snapshot was listed, so the fixed ID cannot guarantee immutable weights. A model upgrade requires a deliberate configuration revision and a new comparison block.

Send only a [qualified obstruction](research.md#when-the-professor-enters), with `store: false` and no tools by default. This setting alone does not establish zero retention. Keep unpublished materials inside their approved provider boundary. Track reasoning usage without double counting it as additional output. This role is excluded from availability probes that generate text.

## Setup references

The seven [official setup guides](https://os.openmathmodel.org/v1/doc#description/model-api) also have agent-readable versions linked below. They describe client configurations. The proposed runner uses direct HTTPS and leaves existing clients unchanged.

- [Codex](https://os.openmathmodel.org/v1/doc/codex.md) uses Responses with an online catalog. A local catalog can take precedence. [Claude Code](https://os.openmathmodel.org/v1/doc/claude.md) uses the origin and Messages aliases. Both direct integrations are marked experimental.
- [OpenCode](https://os.openmathmodel.org/v1/doc/opencode.md) documents distinct 1.x and 2.x settings and a cold-start discovery race. Await discovery before scheduling. [Pi](https://os.openmathmodel.org/v1/doc/pi.md) also caches discovery.
- [Hermes](https://os.openmathmodel.org/v1/doc/hermes.md) uses named Chat Completions providers. [OpenClaw](https://os.openmathmodel.org/v1/doc/openclaw.md) describes typed context and capability fields. [CC Switch](https://os.openmathmodel.org/v1/doc/cc-switch.md) describes client-side aggregation and protocol-specific aliases.
- [Open Math Model's overview and FAQ](https://www.openmathmodel.org/about/) describe the hosted environment, collaboration and training controls. Check project policy before research use. Do not change training, sharing, GitHub binding, team permissions or publication settings as a side effect of a run.
