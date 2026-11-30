# Universal Frontier Research: Compatibility, Architecture, and Verification Report

**Project:** [Frontier Weaver](https://github.com/CodeWithJuber/frontier-weaver)  
**Version:** 2.0.0  
**Documentation research date:** 1 December 2026  
**Open-source license:** MIT  
**Runtime certification:** None; third-party clients were not launched

## Executive summary

The research conclusion is that “universal for all AI” cannot honestly mean one file with one installation path that every product discovers natively. The supportable design is a **canonical Agent Skill plus generated adapters**: standard skill folders for compatible loaders, shared and client-specific repository paths, standards-based and OpenHands-compatible plugin wrappers, an `AGENTS.md` router, self-contained instruction text for chat products and agent SDKs, an Aider conventions file, and a cross-domain scenario library. The Agent Skills specification establishes the portable folder and progressive-disclosure model, while client documentation establishes particular discovery locations; neither proves that every hosted surface supports scripts, uploads, persistence, or automatic activation ([Agent Skills specification](https://agentskills.io/specification), [client implementation guide](https://agentskills.io/client-implementation/adding-skills-support)).

The delivered implementation follows that conclusion from one source of truth. Version 2.0.0 contains **18 selectable targets and 24 scenario templates**, with discovery, hypothesis-generation, and verification cases for each of six domains. The standard-library builder validated **280 payload files**, generated a manifest and deterministic ZIP, and produced the same archive SHA-256 in independent builds. Seventeen integration tests passed, covering canonical-copy equality, manifests, prompts, scenarios, repeat builds, overwrite refusal, explicit force, tamper detection, unknown-file preservation, target subsets, Unicode workspace creation, non-overwrite behavior, and release-asset integrity. The upgraded `.skill` package also passed the supplied skill validator and archive-integrity checks. These are executed build results, not claims of third-party client certification.

## 1. Why the portable core must be separated from adapters

The Agent Skills specification defines a directory containing at least `SKILL.md`, with optional `scripts/`, `references/`, and `assets/`; required portable metadata includes `name` and `description`, and detailed material can be loaded progressively. It also requires the skill name to match its parent directory and recommends keeping `SKILL.md` under 500 lines. This makes the directory an excellent canonical package for the research operating contract, domain playbooks, workspace initializer, builder, and machine-readable registries. The specification does **not**, however, prescribe one universal global installation directory, so a builder that merely writes `.agents/skills` and labels every AI product supported would exceed the evidence ([Agent Skills specification](https://agentskills.io/specification)).

The implementation therefore treats `.agents/skills` as a **shared convention**, not a law of the format. Some clients document that location directly, others prefer a native directory, and plugin loaders add another discovery layer. Hosted agents may need an upload API, registry entry, bundled assets, or prompt injection instead of local filesystem scanning. Scripts must remain relative to the skill root because vendor-specific variables are not universally expanded. This separation also prevents vendor frontmatter, permission declarations, hooks, and secrets from contaminating the portable core. The resulting claim is deliberately precise: one reusable research methodology can be distributed broadly, while each host’s discovery and execution capabilities remain conditional ([client implementation guide](https://agentskills.io/client-implementation/adding-skills-support), [script guidance](https://agentskills.io/skill-creation/using-scripts)).

## 2. Evidence-backed target matrix

Three compatibility labels prevent overstatement. **Standard** means the generated layout follows a published specification, such as Agent Skills or Agent Plugins v1; it does not imply that every client implements that specification. **Documented** means an official product source describes the relevant path or loading mechanism. **Fallback** means the artifact is instruction text that a user or SDK must supply explicitly. All generated targets additionally carry “not client-tested by this generator.” This vocabulary is included in each target’s `INSTALL.md`, in the canonical portability reference, and in the generated matrix so downstream redistributors do not accidentally turn structural validity into runtime certification.

The matrix below compresses the generated registry without removing its limitations. Paths are repository-relative unless the artifact is explicitly a plugin or prompt package. The table records the basis used by the builder on the research date; product documentation can change, and the registry should be rechecked before a future release. Native directories are generated even where a client also reads `.agents/skills`, because explicit native outputs are easier to inspect and copy. The shared target remains useful for clients that document that convention, while prompt fallbacks serve products for which no portable discovery mechanism can be assumed.

| Generated target | Generated artifact and path | Compatibility basis |
| --- | --- | --- |
| `canonical` | `universal-frontier-research/` with `SKILL.md`, resources, scripts, assets, and MIT license | Portable directory and progressive-disclosure format ([Agent Skills](https://agentskills.io/specification)) |
| `shared` | `.agents/skills/universal-frontier-research/` | Shared scanning convention for supporting clients, not a specification-mandated global path ([client guide](https://agentskills.io/client-implementation/adding-skills-support)) |
| `claude` | `.claude/skills/universal-frontier-research/` | Claude Code project skill location; vendor extensions remain outside the portable core ([Claude Code](https://code.claude.com/docs/en/skills)) |
| `codex` | `.agents/skills/universal-frontier-research/` | Codex repository skill convention ([OpenAI Codex](https://developers.openai.com/codex/build-skills)) |
| `gemini` | `.gemini/skills/universal-frontier-research/` | Gemini CLI workspace location; the documentation also describes `.agents/skills` as an alias ([Gemini CLI](https://geminicli.com/docs/cli/creating-skills/)) |
| `cursor` | `.cursor/skills/universal-frontier-research/` | Cursor’s documented native project skill layout; no generated `.mdc` conversion is needed ([Cursor](https://cursor.com/docs/skills)) |
| `copilot` | `.github/skills/universal-frontier-research/` | GitHub Copilot and VS Code project skill support, subject to surface availability ([GitHub](https://docs.github.com/en/copilot/concepts/customizations/agent-skills), [VS Code](https://code.visualstudio.com/docs/agent-customization/agent-skills)) |
| `roo` | `.roo/skills/universal-frontier-research/` | Roo Code project skill location ([Roo Code](https://docs.roocode.com/features/skills)) |
| `cline` | `.cline/skills/universal-frontier-research/` | Cline’s recommended workspace location; global and other compatibility paths are not silently conflated ([Cline](https://docs.cline.bot/customization/skills)) |
| `devin` | `.devin/skills/universal-frontier-research/` | Current Devin/Cascade project location; Devin also documents shared and compatibility locations ([Devin](https://docs.devin.ai/product-guides/skills), [Cascade](https://docs.windsurf.com/windsurf/cascade/skills)) |
| `windsurf` | `.windsurf/skills/universal-frontier-research/` | Legacy location still read by current Cascade documentation; it is not presented as the preferred new path ([Cascade](https://docs.windsurf.com/windsurf/cascade/skills)) |
| `antigravity` | `.agents/skills/universal-frontier-research/` | Antigravity workspace location and open-standard skill model ([Antigravity](https://antigravity.google/docs/skills/)) |
| `agents-md` | `AGENTS.md` plus `.agents/skills/universal-frontier-research/` | Concise repository instruction router; the full research procedure stays in the skill ([AGENTS.md](https://agents.md/)) |
| `agent-plugin` | `plugin.json`, `skills/universal-frontier-research/`, and `LICENSE` | Agent Plugins v1 fixed skill discovery and closed portable manifest fields ([Agent Plugins](https://agent-plugins.org/specification)) |
| `openhands` | `.claude-plugin/plugin.json` plus `skills/universal-frontier-research/` | OpenHands’ documented Claude-compatible plugin layout and relative script resolution ([OpenHands](https://docs.openhands.dev/cookbook/plugin-with-script)) |
| `standalone` | `SYSTEM_PROMPT.md` and `CORE_PROMPT.md` | Prompt/instruction fallback for chat products and SDKs; it does not create native discovery ([OpenAI Agents](https://openai.github.io/openai-agents-python/context/), [Google ADK](https://google.github.io/adk-docs/tutorials/agent-team/)) |
| `aider` | Self-contained `CONVENTIONS.md` | Aider’s documented `/read CONVENTIONS.md` and `aider --read CONVENTIONS.md` mechanisms ([Aider](https://aider.chat/docs/usage/conventions.html)) |
| `scenarios` | Twenty-four Markdown prompts, an index, and machine-readable JSON | Host-neutral task templates for use with either a skill or standalone prompt |

## 3. Canonical architecture and progressive disclosure

The canonical `SKILL.md` remains the operating contract rather than becoming an index of platform trivia. It retains open-status verification, source integrity, epistemic labels, separation of empirical/formal/textual reasoning, disconfirmation-first hypothesis generation, execution honesty, bounded claims, persistent research state, and the five-phase discovery cycle. Only a short build section was added to route packaging requests to the portability playbook. Domain material remains in separate references so an ML task does not automatically consume the mathematics, physics, clinical, systems, and exegetical playbooks. This follows the progressive-disclosure principle and keeps the portable core below the specification’s recommended 500-line ceiling ([Agent Skills specification](https://agentskills.io/specification)).

Two machine-readable registries control generation. `assets/platforms.json` defines target IDs, kinds, paths, intended clients, support labels, and primary documentation URLs. `assets/scenarios.json` defines scenario metadata, required playbooks, domain assignments, adversarial checks, and deliverables. The builder copies canonical files byte-for-byte into skill-based targets, adds only the wrapper or router required by plugin and repository targets, and constructs self-contained prompt files by appending the research playbooks. Standalone transformation removes the distribution-only build section and explicitly tells chat-only agents to emit state inline and mark unrun tests `DESIGNED` or `BLOCKED`. Generated copies are therefore reproducible derivatives, not manually maintained variants that can silently diverge.

| Layer | Source of truth | Generated role |
| --- | --- | --- |
| Research contract | `SKILL.md` | Native activation and standalone core instructions |
| Domain methods | `references/` | On-demand playbooks or appended standalone sections |
| Target registry | `assets/platforms.json` | Native paths, wrappers, documentation, support labels |
| Scenario registry | `assets/scenarios.json` | Twenty-four ready-to-customize research prompts |
| Workspace utility | `scripts/init_workspace.py` | Five non-destructive state/evidence artifacts |
| Distribution utility | `scripts/build_universal.py` | Validation, generation, verification, manifests, archives |

## 4. Scenario and domain coverage

The scenario library covers both the beginning and the end of research, avoiding a generator that only brainstorms attractive ideas. Six general cases cover portfolio discovery, contradiction synthesis, cross-domain formalism transfer, adversarial prior-art search, negative-result recovery, and workspace resumption. Each domain then has three dedicated cases: discovering an open question, constructing a falsifiable hypothesis or proof/interpretation route, and verifying or auditing the result. This yields eighteen domain-specific templates and twenty-four overall. Every template exposes `TOPIC`, `CONTEXT`, and `BUDGET` placeholders, names its required playbooks, lists adversarial checks, and requests the final boundary/source audit rather than a generic essay.

Coverage validation is executable, not merely documentary. The builder rejects unknown domains or playbooks, duplicate IDs, missing checks, and any domain lacking one of the three required modes. ML/AI cases require baselines, ablations, seeds, contamination controls, and toy-benchmark limits. Mathematics cases require quantifiers, special cases, counterexample ranges, and proof dependencies. Biology/medicine cases separate association, mechanism, and clinical utility while retaining safety boundaries. Physics cases require dimensional, symmetry, conservation, and limiting-case checks. Systems cases require realistic workloads, correctness oracles, tail latency, and fault injection. Quranic studies cases require verified text, exact locators, corpus/counterexample audits, and explicit separation of source quotation from new interpretation.

| Domain or workflow | Discovery | Hypothesis | Verification/audit | Additional general coverage |
| --- | ---: | ---: | ---: | --- |
| ML/AI | 1 | 1 | 1 | Cross-domain and prior-art templates |
| Mathematics | 1 | 1 | 1 | Negative-result and contradiction templates |
| Biology/medicine | 1 | 1 | 1 | Safety and evidence-level boundaries |
| Physics | 1 | 1 | 1 | Limiting-case and anomaly reasoning |
| Systems engineering | 1 | 1 | 1 | Reproduction and stress verification |
| Quranic studies | 1 | 1 | 1 | Source attribution and textual audit |
| General/cross-domain | Portfolio and contradiction modes | Bridge and novelty modes | Negative-result and resume modes | Six general templates |

## 5. Builder contract, reproducibility, and write safety

The builder exposes `--check`, `--list-targets`, `--targets`, `--output`, `--archive`, `--verify`, and `--force`. A check validates frontmatter, naming, description length, local Markdown links, Python syntax, registry fields, HTTPS documentation entries, safe relative paths, scenario structure, domain-mode coverage, generated collisions, and case-insensitive path collisions without writing output. Target subsets preserve registry order so selection order cannot change archive bytes. The manifest sorts file entries and records byte counts and SHA-256 hashes. ZIP members are sorted, compressed deterministically, and assigned fixed timestamps and permissions; the archive contains payloads and the manifest but excludes itself.

Writes are deliberately conservative. The builder resolves the output location, refuses to replace the canonical skill or an ancestor, and rejects output nested inside canonical resource directories. It preflights the complete plan before writing, permits identical repeat builds, preserves unrelated files, and stops on any differing generated file unless `--force` is explicit. Symlinked source files and symlinked output components are rejected so a generated path cannot silently escape its tree. Verification compares every planned byte and checks archive integrity, member order, and fixed timestamps. These controls reduce accidental overwrite and supply-chain risk, but they do not sandbox a host agent or make third-party script execution safe by default.

| Command pattern | Executed purpose |
| --- | --- |
| `build_universal.py --check` | Validate source and the complete generated plan without creating output |
| `build_universal.py --list-targets` | Display target ID, kind, support basis, and generated path |
| `--targets all --output … --archive` | Build all 18 targets and a reproducible distribution ZIP |
| `--targets claude,codex,standalone,scenarios` | Build only the requested adapters |
| `--verify --targets all --output … --archive` | Compare generated bytes and validate the archive |
| Repeat build without `--force` | Preserve identical and unrelated files; refuse differing-file overwrite |
| Repeat build with `--force` | Replace only conflicting files in the generated plan after preflight |

## 6. Executed verification evidence

**Unreleased focused-check update.** The source check and all 22 repository tests passed. The adapter archive contained 295 payloads and one manifest. Every distribution that ships the workspace initializer also shipped the finite-state checker (15 copies). The checker agreed with a separate short-word enumeration on all 4,356 ordered pairs of one- and two-state binary machines. A separate check of two larger workflow tables visited 68 reachable state pairs and returned equivalence. Changing the initial verdict yielded the empty input as a counterexample. These results cover the checker and the generated packages.

### Recorded 2.0.0 baseline

The final source check passed with **18 targets, 24 registered scenarios, and 281 planned files** before archive inclusion: 280 payloads plus the manifest. A full build then wrote **282 files**, adding the deterministic archive itself. The archive contains **281 members** because it includes the manifest and payloads but not itself. The deterministic release package for the canonical skill contains **15 intended files** and is **40,728 bytes**; its archive has no corrupt member, no `__pycache__`, and no `.pyc` artifact. The final adapter archive SHA-256 is **`c9b60ad1855e4a63650488266b825ca61b715b66fbd9423b798c8e5e96d0d818`**. These counts and hashes were read from the executed build, not estimated.

Seventeen integration tests passed in the final suite. Independent full builds produced identical archive hashes; all manifest hashes and byte counts matched; plugin manifests and fixed skill locations were checked; standalone and Aider files contained every research playbook; all scenario files and domain modes were present; repeat builds wrote zero identical files; local edits caused refusal until explicit force; unknown notes survived; tampering caused verification failure; subsets excluded unrequested targets; canonical-source replacement was rejected; and Unicode workspace creation preserved an edited state file. Five release tests additionally verified the canonical `.skill`, complete adapter archive, source archive, embedded automation, release notes, and all asset checksums. A separate YAML parse confirmed the generated topic, slug, schema version, and active status. No result below claims that a third-party AI client discovered or executed the skill.

| Verification area | Result | Evidence boundary |
| --- | --- | --- |
| Skill validation and packaging | Passed; 15 files, 40,728 bytes | Package structure and supplied validator, not client runtime |
| Full target generation | Passed; 18 targets, 280 payloads | Deterministic file generation |
| Integration suite | 17/17 passed | Local builder, workspace, and release-asset behavior |
| Determinism | Independent archives byte-identical | Same canonical source and target selection |
| Archive integrity | No corrupt members; sorted; fixed metadata | 281 members, archive excludes itself |
| Workspace safety | Idempotent and non-overwriting | ASCII and Arabic-only topics, valid YAML |
| Client runtime testing | Not performed | No native discovery, invocation, cloud, or permission claim |

## 7. Adoption procedure and remaining limits

For a local coding agent, select the target whose path matches current official documentation, copy the generated tree into the repository, start a fresh session, and confirm discovery using that client’s own listing or invocation mechanism. For an Agent Plugins or OpenHands loader, inspect the manifest and load the directory only through a documented mechanism. For chat-only products or SDKs, supply `SYSTEM_PROMPT.md` as instructions and keep tool claims aligned with actual capabilities. For a sustained investigation, keep the research workspace outside the skill directory or keep the records inline on a prompt-only host. For a focused claim check, report the decisive evidence and remaining assumptions directly. Scripts should remain subject to the host’s normal permission controls rather than receiving blanket approval.

The remaining limitation is fundamental rather than a missing build feature: agent products evolve at different rates, and a published standard does not guarantee implementation parity. Before a release, maintainers should re-read the primary documentation, update `assets/platforms.json`, run `--check` and the integration suite, and perform client-specific smoke tests where those clients are available. A successful smoke test should be recorded separately with client version, operating surface, date, and exact invocation; otherwise the target remains generated and documented, not runtime-certified. This discipline makes the package broadly reusable and open source without relying on the inaccurate premise that all AI agents share one discovery, execution, cloud, or permission model.
