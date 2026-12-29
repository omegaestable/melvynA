# Open Math OS field guide

**Rechecked 28 December 2026.** The [official reference](https://os.openmathmodel.org/v1/doc) and [OpenAPI document](https://os.openmathmodel.org/v1/openapi.json) reported API version 0.73.0. Project discovery again showed the four assigned models and two unassigned Mistral entries. No roster change. The CLI uses the direct Model API and supports [read-only Platform discovery](protocols.md#platform-access). See [validation](validation.md) for the observed behavior.

## Credentials

Use separate clients with explicit, immutable origins. A key never travels to another provider. Do not use a single global `OPENAI_BASE_URL`, follow authenticated redirects to another origin, or expose a credential to agents, subprocesses, prompts, errors, traces or request dumps.

| Local name | Scope and destination | When needed |
| --- | --- | --- |
| `OPENMATHOS_API_KEY` | Model key, prefix `nuc_ak_`, issued by an owner or admin for one project. Bearer to `https://os.openmathmodel.org/v1`. | Ordinary workers. Calls count against the team's quota. |
| `OPENAI_API_KEY` | OpenAI bearer, only to `https://api.openai.com/v1`. | Authorized full campaign openings, eligible consultations and explicit Sol exchanges |
| `OPENMATHOS_PLATFORM_KEY` | Platform key, prefix `nuc_oc_`, acts as the account across its teams. Same Open Math OS base, distinct client and permissions. | Optional, explicitly scoped native operations only |

**Local loading.** The runner checks environment variables first, then explicitly named ignored files `.secrets/openmathos.txt` and `.secrets/openai.txt`. Use either one raw value or the single nonblank value following a line containing only `---` for Open Math OS or `...` for OpenAI. Missing, conflicting and ambiguous values fail without echoing them. The loader checks for ignored, untracked files before reading. Priced previews may read the separate OpenAI key for model discovery. Adding a key grants no inference permission. Offline work requires neither credential.

The Open Math OS key type is important. A Platform key can discover models, yet it cannot stand in for a project Model key at inference. A Model key cannot operate a cloud project. Missing Platform access does not block the direct council. No API key belongs in a committed example, issue, release or PR.

## Operator-directed research

The [standalone command](runner.md#one-standalone-question) uses only Astra max, Sol xhigh and DeepSeek high. Each invocation discovers only the relevant provider's catalog and binds exactly one model. OpenAI calls require no Open Math OS key. DeepSeek calls require no OpenAI key. A standalone response has no vote. The historical assignments and consultation gates below apply to the earlier team protocols.

## Project assignments

The [OpenClaw guide](https://os.openmathmodel.org/v1/doc/openclaw) lists a broader catalog. The project's deliberate selection is the four active IDs below. The live discovery snapshot on 21 December 2026 reported the following capabilities. These bindings describe jobs, without assuming a ranking.

| Worker | Modalities and context | Reasoning choices (default bold) | Current assignments |
| --- | --- | --- | --- |
| Kimi K3.1 Pro · `moonshotai/kimi-k3.1-pro` | text + image, 1,048,000 | low, **high**, max | Hard mathematical postdoc only. Use low for the council. |
| Inkling 2 Small · `thinkingmachines/inkling-2-small` | text + image, 262,144 | low, medium, **high**, xhigh | Counterexamples, alternate author, notation, literature |
| GLM 5.4 · `z-ai/glm-5.4` | text + image, 1,048,000 | low, **high**, max | Blind referee only |
| DeepSeek V4.1 Flash 1214 | text + image, 1,048,000 | low, **high**, max | Rotating author, specialist and independent reviewer of Inkling drafts |

The latest project discovery changed the GLM assignment from `z-ai/glm-5.3` to `z-ai/glm-5.4`. It reports the same 1,048,000-token context window and low/high/max reasoning choices (default high), while input changed from text to text + image. Declared capabilities are vision, attachment and reasoning, with low/high/max effort tiers. The other three assignments and their recorded capabilities are unchanged. Discovery does not authorize adding either of the two other enabled catalog entries to new jobs. DeepSeek and Inkling rotate as authors, the other family and GLM independently review each generated manuscript, and Kimi tackles hard obstructions.

Muse Spark Open (`meta/muse-spark-open`) returned HTTP 503 with no healthy upstream on the previous live prime progression review. Historical manifests keep their original bindings. Read them with `report`. Earlier experimental author attempts were rejected by the local allowlist and labeled `credential`. The replacement was selected only after it passed two live blind controls through the project Model API. An upstream failure triggers a model-specific cooldown. Discovery alone never changes the roster.

## Direct Model API

1. **Discover.** Send `GET /v1/models` with the Model bearer, no body, no `client_version`, no Anthropic headers and normally no limit. This gives original IDs in `data[]`. When paginated, advance `after_id` from `last_id` while `has_more`, failing on repeated cursors. `client_version` can select a Codex catalog shape. Epoch creation dates mean unknown.
2. **Snapshot.** Save a sanitized catalog and digest per run. Read `id`, `owned_by`, `name`, `input_modalities`, `context_window`, `supported_reasoning_efforts`, `default_reasoning_effort` and `capabilities`. Use `id` verbatim. `context_length` mirrors the context window and `input` mirrors modalities. Never infer an output limit, release date, tool availability or actual account quota from those fields.
3. **Bind.** Intersect live IDs with the approved roster and required modalities. Report missing seats. Extra IDs are ineligible. Lock roster, transport, prompt versions and settings for each benchmark block. Do not substitute mid-block.
4. **Choose reasoning.** Named levels are model-specific and ordered low to high. Use the explicit default field or omit an override. A list of `off` and `on` indicates a switch, mapped in Chat Completions to `reasoning.enabled` as a boolean. An empty list declares no configurable choice. Do not turn `on` into an effort string. Begin with defaults, then compare a supported higher level on difficult tasks in a separate experiment. Confirm accepted fields by a bounded probe.
5. **Call.** Use `POST /v1/chat/completions` as the initial worker transport, with `model` and `messages`. Omit team and project. One request produces one answer, and `n` is ignored. Make separate, metered calls for independent samples. Initially request non-streaming text with a typed result envelope, validate locally and bound any repair. Use structured output or tools only after model-specific checks.
6. **Account.** Save finish status, usage as returned, timings, provider and model identity, request ID when present and sanitized error class. Unknown billing or token fields stay unknown. Include tool overhead and retries. Never classify truncation, an interrupted stream or a schema failure as a mathematical answer.

| Alternative | Contract and use |
| --- | --- |
| `POST /v1/responses` | OpenAI Responses format, stateless on Open Math OS. Resend full required `input`. The proxy refuses `previous_response_id`. Use HTTP, with WebSockets disabled as in the Codex guide. |
| `POST /v1/messages` | Anthropic format. Its SDK takes the origin without `/v1` and a bearer auth token. Original IDs or Claude-compatible aliases select the same underlying models. Do not count aliases as separate models. |
| Anthropic discovery | `anthropic-version` or `x-api-key` selects aliases and normally 20 entries per page. The header alternative is for discovery. Use bearer for inference and original IDs for OpenAI-style calls. |
| Streaming | The three inference routes document SSE when `stream` is true. Parse the selected protocol's events and terminal condition. Preserve incomplete work separately. |

**Transport faults.** Stop on authentication, permission, quota exhaustion or invalid configuration. Respect provider backoff for transient rate limits, distinguish them from exhausted quotas, and bound retries by remaining time and reserved spend. By default the runner makes no extra request. An explicit `--http-retry-budget` permits bounded, separately journaled retries only after definite worker HTTP 502, 503 or 504 responses. It respects `Retry-After` and skips waits over five minutes. Without a hint the delay doubles from 60 seconds to a five-minute maximum. A cooldown reconstructed from receipts also protects fresh requests on resume. It excludes the Professor, timeouts, connection loss, malformed envelopes and any uncertain billed outcome. An uncertain outcome after dispatch is pending reconciliation. Cache completed calls for resume only. An experimental replicate must create fresh requests.

Do not assume these endpoints grant the app's web search, Lean, shell, project files, memory or Ultramath. Use explicitly brokered tools for the direct council. This makes the information boundary reproducible across worker families.

## Native Platform API and Ultramath

The [native pilot and synthesis](protocols.md#public-replay-and-native-diagnostics) are optional. On 25 December the Platform advertised up to 16 members per run and offered DeepSeek, Kimi, GLM and both Mistral IDs, with Inkling absent from the swarm list. Direct roster and role restrictions remain separate. Its authority is wider. Allowlist operations, team, project and scratch paths. Keep it out of worker environments. A native session may have project memory. Use a clean, dedicated project for any comparison and record the isolation achieved.

| Step | Operation and check |
| --- | --- |
| Resolve | Use JSON `POST /v1/orgs` then `org_projects` with the selected team. Verify the requested project, never pick by list position. `org_models` describes team settings. `org_model_usage` is team-wide, so minimize any retained data. |
| Prepare | For VM-dependent operations, `409 asleep` indicates a sleeping VM. If the run permits it, `wake` with team returns `202` while preparing. Poll with a deadline until ready. Ordinary pages use `next` as `after`. Platform refusals include `error` and `code`. |
| Discover | `POST /v1/model_catalog` gives chat models, display metadata and separate `swarm_models` and `busy_swarm_models`. Historical display entries are insufficient for eligibility. `skill_catalog` lists authenticated metadata, without downloading skills. |
| Start | `chat_create` with team, project and optional title returns a session. `chat_say` takes team, project, session, text and coordinator `model`. Set `reasoning_mode` to `ultramath` on **each** intended message. The 25 December reference accepts supported high, xhigh or max effort, otherwise selecting the highest supported of these. The diagnostic requests max for exploration and high for synthesis. |
| Route | `subagent_model` is guidance, chosen from offered swarm IDs or `unrestricted`. Omitting it invokes a runtime default. A busy selection can return `409 subagent_model_busy`. Refresh and record a blocked arm instead of silently switching. This field requires Ultramath mode. |
| Observe | A `message_id` acknowledges the request. It does not establish swarm start, completion or success. Read `session_history` records by `seq`, `kind` and `at_ms`, deduplicate pages and track tool outcomes. Page size defaults to 50, maximum 200. A quiet page is not a completion event. |
| Stop | `chat_stop` with team, project and session normally interrupts the turn and stops starting or running swarms, preserving history. `stop_ultramath: false` leaves swarms running. Older runtimes can refuse full stop. Check the outcome and flag unknown active work. |
| Retrieve | `files_list` paginates paths. `files_download` and `files_upload` use raw bytes and JSON in `x-nucleus-arg`. Upload replaces the target, up to 512 MiB. Prefer unique scratch paths and verify retrieved hashes. Project zip downloads include chats and use a single-use 30-second ticket. Avoid bulk export. |

The [Nucleus runtime](https://github.com/openmathmodel/open-math-harness/tree/687f2a20dc6ff552d3c881e10910b46c13e84e2a) illustrates [direction deduplication](https://github.com/openmathmodel/open-math-harness/blob/687f2a20dc6ff552d3c881e10910b46c13e84e2a/prompts/templates/agents/swarm/duplicate_check.md), [coordinator review](https://github.com/openmathmodel/open-math-harness/blob/687f2a20dc6ff552d3c881e10910b46c13e84e2a/prompts/templates/agents/swarm/coordinator.md), a shared findings board, confined workspaces, fixed-target Lean search and project memory. Internal agent tools are not public REST paths. No standalone Lean execution endpoint appeared in the reviewed API. Verify downloaded work independently. The upstream runtime also depends on its Linux deployment environment. The initial plan avoids a local Nucleus deployment.

## Fixed Professor

[OpenAI's model catalog](https://developers.openai.com/api/docs/models) names [GPT-6.3 Astra](https://developers.openai.com/api/docs/models/gpt-6.3-astra) as the flagship. Pin `gpt-6.3-astra` in the OpenAI Responses client, set `reasoning.effort` to `max`, omit `reasoning.mode` and use a bounded output budget. The [reasoning guide](https://developers.openai.com/api/docs/guides/reasoning#reasoning-mode) explicitly excludes Pro mode for this model. Do not copy the earlier ProofCouncil Astra Pro configuration. Record requested and returned IDs. No dated snapshot was listed, so the fixed ID cannot guarantee immutable weights. A model upgrade requires a deliberate configuration revision and a new comparison block.

For [new full First Proof campaigns](protocols.md#seven-hour-public-campaign), send the exact problem and solving instructions once at max effort. New [Erdős openings](runner.md#professor-first-erdős-200) also include the frozen research brief. The opening is unverified and cannot justify another paid call. For a later consultation send only a [qualified obstruction](research.md#when-the-professor-enters), with `store: false` and no tools by default. This setting alone does not establish zero retention. Keep unpublished materials inside their approved provider boundary. Track reasoning usage without double counting it as additional output. This role is excluded from availability probes that generate text.

Outside this preset, an explicitly authorized blocker investigation may use up to four Professor calls. Each remains `gpt-6.3-astra` at `max` effort. The default `max_output_tokens` is 128,000 including reasoning. Explicit lower initial ceilings double up to this limit. Two author-family workers test the assignments before Kimi rechecks the blocker. The runner checks the aggregate conservative spend before launch and stores every Professor wave under one exact-problem lock.

The optional [Sol exchange](protocols.md#connected-research) uses the separate OpenAI client and catalog, pinned to `gpt-6.2-sol` with xhigh effort and text input. It leaves the Open Math OS roster unchanged. Both OpenAI roles request streamed Responses. The journal retains any visible fragments, request identifier and returned usage on interruption. Unknown usage remains unreconciled and the reserved amount stays committed.

## Setup references

The seven [official setup guides](https://os.openmathmodel.org/v1/doc#description/model-api) have agent-readable versions linked below. They describe client configurations. The runner uses direct HTTPS and leaves existing clients unchanged.

- [Codex](https://os.openmathmodel.org/v1/doc/codex.md) uses Responses with an online catalog. A local catalog can take precedence. [Claude Code](https://os.openmathmodel.org/v1/doc/claude.md) uses the origin and Messages aliases. Both direct integrations are marked experimental.
- [OpenCode](https://os.openmathmodel.org/v1/doc/opencode.md) documents distinct 1.x and 2.x settings and a cold-start discovery race. Await discovery before scheduling. [Pi](https://os.openmathmodel.org/v1/doc/pi.md) also caches discovery.
- [Hermes](https://os.openmathmodel.org/v1/doc/hermes.md) uses named Chat Completions providers. [OpenClaw](https://os.openmathmodel.org/v1/doc/openclaw.md) describes typed context and capability fields. [CC Switch](https://os.openmathmodel.org/v1/doc/cc-switch.md) describes client-side aggregation and protocol-specific aliases.
- [Open Math Model's overview and FAQ](https://www.openmathmodel.org/about/) describe the hosted environment, collaboration and training controls. Check project policy before research use. Do not change training, sharing, GitHub binding, team permissions or publication settings as a side effect of a run.
