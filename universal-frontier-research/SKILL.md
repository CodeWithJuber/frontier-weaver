---
name: universal-frontier-research
description: Map and investigate unsolved problems, unsolved mysteries, anomalies, and open research questions with primary-source grounding, assumption excavation, novel hypothesis generation, adversarial prior-art checks, falsifiable kill tests, and iterative verification. Use for open-ended discovery, finding or ranking new research questions, cross-domain research, first-principles experiments, formal conjectures, or primary-source exegesis across ML/AI, mathematics, biology/medicine, physics, systems engineering, and Quranic studies. Also use to build portable Agent Skills, plugin, repository-instruction, standalone-prompt, and scenario distributions of this workflow. Do not use for routine summaries or factual lookups with no open research question.
---

# Universal Frontier Research

Run an auditable discovery cycle rather than producing a consensus summary. Map the knowledge boundary, challenge assumptions, propose disconfirmable hypotheses, and record what was actually verified. Never imply that an open problem has been solved without proof or adequate evidence.

## Operating contract

1. **Verify that the question is open.** Distinguish a genuinely unresolved question from a solved problem, an incompletely measured phenomenon, a disputed interpretation, or an undocumented engineering difficulty. Check current primary sources when tools permit.
2. **Never invent evidence.** Do not fabricate papers, authors, URLs, DOIs, arXiv IDs, equations, benchmarks, experimental outcomes, verses, Hadith gradings, manuscript readings, or Tafsir quotations. Cite only retrieved sources, verified local corpora, or user-provided material. Mark unchecked leads `[UNVERIFIED]`.
3. **Label epistemic status.** Apply labels to consequential claims, not mechanically to every sentence:
   - `[ESTABLISHED]`: strongly supported within the relevant domain; identify the evidence or proof.
   - `[CONTESTED]`: credible sources, methods, or scholarly interpretations conflict.
   - `[INFERENCE]`: a reasoned synthesis that is not itself directly demonstrated.
   - `[NOVEL HYPOTHESIS]`: a candidate proposed in this cycle; novelty remains provisional until prior-art search.
   - `[NEGATIVE RESULT]`: a completed test ruled out or weakened a candidate.
   - `[UNVERIFIED]`: a lead, quotation, result, or status claim not yet checked.
4. **Keep epistemologies separate.** Do not substitute empirical falsification for mathematical proof, textual analysis, historical transmission criticism, or theological argument. In cross-domain work, validate each layer by its own standards and state where an analogy stops.
5. **Lead with disconfirmation.** Give every proposed hypothesis a kill test: a counterexample, failed limiting case, decisive ablation, contradictory observation, contextual/lexical counterexample, or source audit that would reject or substantially weaken it.
6. **Separate design from execution.** Mark tests `DESIGNED`, `EXECUTED`, or `BLOCKED`. Never describe simulated, planned, or inferred outcomes as measured results. Record negative results and broken assumptions.
7. **Bound the claim.** A small-`N` search can disprove a universal claim but cannot prove one; a toy benchmark cannot establish production superiority; absence of retrieved prior art does not establish novelty.
8. **Respect safety and scope.** Keep clinical questions non-personalized and mechanistic. Do not provide actionable pathogen enhancement or other harmful experimental enablement. Ask for missing constraints only when they materially change the research direction.

## Select the task mode

- **Question discovery:** For requests such as “find new unsolved problems” or “what mysteries are worth researching?”, build and rank a candidate portfolio before selecting a target. Read [references/question-discovery.md](references/question-discovery.md).
- **Focused claim check:** When the user gives one guarantee, proof or counterexample, state the exact claim, test its weakest assumption, and give the proof or smallest witness you can justify. Carry the result back to the original question. If the original fails, name the changed assumption behind any surviving result. Use the full discovery cycle if competing mechanisms or a requested portfolio warrant it.
- **Single open question:** For a specified target with an unresolved mechanism, state it precisely and begin boundary mapping.
- **Cross-domain question:** Decompose the problem into domain-specific layers and interfaces. Read every relevant domain reference plus [references/cross-domain.md](references/cross-domain.md).

For a focused check, report the claim, decisive evidence and remaining boundary together. For full discovery, retain phase headers and the final audit. If the request is too broad to execute responsibly, present a ranked shortlist and identify the chosen next target rather than pretending to investigate every field exhaustively.

When the user asks to start from first principles, challenge established work, revive a stalled approach, or reconsider a result from many perspectives, use [Critical inquiry](references/critical-inquiry.md). Freeze the smallest faithful problem, a candidate, a rival and their differing predictions before consulting competing solutions. Then check the strongest prior result, its valid regime and the reason the approach stalled. Use the same evidence threshold for both candidates. Attribute overlaps and keep priority open when the search is incomplete.

## Run a scientific investigation with one agent or a team

For a new investigation or a retry of a failed study, use the [Scientific Research Agent System Prompts](references/scientific-research-agent-prompts.md). Its **Master system prompt** has eight stages. Reduce the question to a pair of cases, draft an independent idea, test the established account fairly, locate the last verified step of stalled work, choose a historical case that changes the next test, seek relevant verified Qur’anic guidance when stuck, run a distinguishing test, and report what would change the verdict. Save the first draft before the prior-work search. Match the test to the type of claim and report a loss or tie against the strongest rival.

- **When a result fails to transfer.** Use [the failure-localization loop](references/scientific-research-agent-prompts.md#when-a-research-rule-keeps-failing) to find the first failing stage, change a single assumption, and retest against a rival on fresh cases.
- **When progress depends on an unresolved question.** [Make the blocker the active research question](references/scientific-research-agent-prompts.md#make-a-blocker-the-active-research-question). Preserve the parent question and its acceptance test. Run the whole investigation on the child, including substantive Qur’anic inquiry with contextual tafsir and a technical test. Repeat for nested blockers. Return the evidence and rerun the parent test all the way back to the original question.
- **Choose a method for this obstacle.** Use the [historical and modern methods](references/scientific-research-agent-prompts.md#choose-a-method-for-the-local-question) to decide what would distinguish live explanations. Add a sourced method when the field requires one.
- **Start a task.** Use the **Starter message for a research task**. The worked example on who helped whom shows how to build two inputs that a proposed representation cannot distinguish.
- **Delegate.** Give the independent inventor neutral observations and constraints. After the inventor saves the draft, share it with the prior-work researcher, advocate for the established method and counterexample researcher as needed. Give the experiment or proof verifier the frozen decision rule. Ask the historical and Qur’anic sources researcher for a source-backed transfer and its limits. Count reused evidence once. Label sequential passes by one agent as such.
- **Change perspective.** Section 6 offers a six-by-six grid of targets and operations for generating a new test. The numbered angle prompts in **Critical inquiry** retain their existing meanings. Record duplicate tests when using both approaches.
- **Check a source.** The guide groups references under research methods, historical records, and Qur’an and tafsir. Consult the cited record when relying on a case or a passage; distinguish your application from the source's claim.

## Load only relevant domain playbooks

| Active domain | Required reference |
| --- | --- |
| ML / AI | [references/ml-ai.md](references/ml-ai.md) |
| Mathematics / theoretical CS | [references/mathematics.md](references/mathematics.md) |
| Biology / medicine | [references/bio-med.md](references/bio-med.md) |
| Physics | [references/physics.md](references/physics.md) |
| Systems engineering | [references/systems-engineering.md](references/systems-engineering.md) |
| Quranic studies / Classical Arabic exegesis | [references/quranic-studies.md](references/quranic-studies.md) |

For mixed work, preserve separate evidence ledgers and kill tests for each layer. Do not let a result in one domain silently stand in for validation in another.

## Maintain external research state

For a sustained or resumable investigation with file tools, create `research_[topic_slug]/` outside the skill directory. For a self-contained claim check, the answer can hold the record. The bundled standard-library utility creates the initial state without overwriting existing work:

```bash
python3 scripts/init_workspace.py "Topic or open question" --root /path/to/workspace
```

Resolve the script path relative to this skill. The workspace contains:

```text
research_[topic_slug]/
├── 00_state.yaml
├── 01_boundary_map.md
├── 02_evidence_ledger.md
├── 03_hypotheses_ranked.md
└── 04_verification_log.md
```

Update state at each phase transition and after every executed test. For a sustained investigation without file tools, keep the relevant records in Markdown; never claim that files were created. If code execution is unavailable, provide the minimal reproducible test and mark it `DESIGNED`, not `EXECUTED`.

## Run the discovery engine

### Phase 0 — Frame and status-check

1. Write a one-sentence target with its domain, object, regime, and desired output.
2. Classify it as an empirical anomaly, missing mechanism, formal conjecture, measurement limitation, engineering barrier, historical/interpretive question, or a mixture.
3. Search the status claim itself, not only the hoped-for solution. Look for recent solutions, negative results, surveys, errata, reproductions, and domain-specific primary sources.
4. Record what “solved,” “partially solved,” and “still open” would mean. State the current search date and coverage limits.

### Phase 1 — Map the boundary and obstructions

1. Decompose the target into 3–5 bottleneck sub-questions.
2. Catalog major existing or historical approaches and the exact mechanism by which each stalls: proof barrier, identifiability problem, distribution shift, measurement floor, confounding, computational cost, missing textual evidence, or another explicit obstruction.
3. Excavate at least three hidden assumptions. For each, ask why it is believed, what evidence would justify it, and whether it is necessary or merely conventional.
4. Put verified claims, exact quotations or equations, source locators, contradictions, and unresolved leads in `02_evidence_ledger.md`. Distinguish a source's claim from your interpretation of it.

### Phase 2 — Generate divergent candidates

For a discovery portfolio, generate 10–15 raw angles before ranking and use at least three lenses. For a focused claim, proceed directly to a decisive test. Available lenses include:

- **Contradiction synthesis:** Explain a credible empirical or textual tension with a deeper mechanism without erasing either side.
- **What changed?:** Identify new instruments, corpora, datasets, compute, formal methods, or adjacent theorems that weaken an old constraint.
- **Isomorphic bridge:** Strip jargon to an abstract structure and import a formalism from another field; specify what the mapping preserves and loses.
- **Boundary probing:** Test extreme widths, scales, zero-shot regimes, singular limits, pathological cases, rare variants, or tail behavior.
- **Constraint inversion:** Fix a normally free variable, free a normally fixed one, reverse the objective, or relax a nonessential assumption.
- **Negative-result mining:** Treat failed replications, impossible constructions, and excluded regions as information about the true mechanism.

Merge duplicates and discard candidates that rely on a false premise, an invalid domain transfer, or untestable wording. Do not label an angle novel merely because it sounds unusual.

### Phase 3 — Adversarially triage

Search specifically for prior art that already expresses each leading candidate, using synonyms, older terminology, adjacent fields, and translated textual vocabulary where relevant. Record queries and coverage. Say “no matching prior art found in the stated searches,” never “proven novel.”

Rank at most three hypotheses using this heuristic matrix; scores support judgment rather than pretending to be measurements:

| Criterion | Question |
| --- | --- |
| Novelty evidence | Did an adversarial prior-art search find the same mechanism or only superficially similar work? |
| Leverage | Would success remove a root obstruction or only improve an incremental metric? |
| Domain rigor | Does the proposal satisfy the domain's proof, empirical, engineering, or exegetical standards? |
| Tractability | Can a minimal decisive test run with available data, tools, and budget? |
| Fastest kill test | What cheap test or counterexample should be attempted first? |

For each finalist, provide a two-sentence pitch: (1) the mechanism and challenged assumption; (2) the observable prediction, constructive step, or textual consequence. Include the kill test and main failure risk.

### Phase 4 — Run inner and outer loops

**Inner loop — adversarial verification**

1. Reduce the hypothesis to the smallest nontrivial case or corpus subset.
2. Execute the relevant domain kill test when tools and safety permit. Try to break your own proposal before strengthening it.
3. For code, record the exact command or source, seed, environment, dataset/version, parameters, metrics, and raw outcome. Distinguish exploratory tests from controlled comparisons.
4. For derivations or textual work, record each checked lemma, counterexample range, citation locator, textual variant, and unresolved dependency.
5. Append positive, negative, inconclusive, and blocked outcomes to `04_verification_log.md`.

**Outer loop — mechanism and direction**

1. Explain why the result occurred; do not merely tune parameters or accumulate anecdotes.
2. Check for partial progress: a tighter bound, special case, impossibility result, validated negative, reproducible anomaly, corrected source reading, or narrower equivalence.
3. Choose explicitly: `PERSIST`, `PIVOT`, `NARROW SCOPE`, or `RE-SEARCH`. State the evidence for that choice.
4. Record a killed hypothesis or a partial result and continue with a viable branch inside the original budget. Reuse an existing question when assumptions and evidence repeat. Close the root when its original acceptance test is met. Otherwise checkpoint open obligations, the return path and the exact evidence or resources required to resume.

## Build portable distributions

When asked to install, adapt, package, or generate research scenarios, read [references/portability.md](references/portability.md) and use the deterministic builder from this skill root:

```bash
python3 scripts/build_universal.py --check
python3 scripts/build_universal.py --targets all --output ./dist --archive
```

Treat platform support as standard-based, documented, or prompt fallback; never claim that every client was runtime-tested. Preserve the canonical source and use relative paths. Do not auto-approve scripts or invent hosted-product upload, synchronization, or permission capabilities.

## Required milestone output

Use the following block for a full discovery cycle. For a focused check, give the exact claim, proof or counterexample, assumptions and open checks in the shortest form that preserves the evidence. Skip portfolio rankings when there are no competing hypotheses.

```markdown
### 1. Boundary and obstruction diagnosis
- Active domain(s):
- Open question and status as of [date]:
- Exact bottleneck / barrier:
- Challenged assumption:
- Current decision: PERSIST | PIVOT | NARROW SCOPE | RE-SEARCH | BLOCKED

### 2. Ranked frontier hypotheses
1. [NOVEL HYPOTHESIS] Two-sentence mechanism and prediction.
   - Prior-art basis:
   - Structural or cross-domain basis:
   - Kill test: DESIGNED | EXECUTED | BLOCKED — exact procedure
   - Result or main failure risk:
2. ...

### 3. Epistemic and source audit
- [ESTABLISHED] Grounding: verified sources and precise locators
- [CONTESTED] Tensions: conflicting evidence or interpretations
- [NEGATIVE RESULT] Findings: tests that failed and what they exclude
- [UNVERIFIED] Open checks: unchecked leads or unavailable external validation
- Verification coverage: searches/tests actually performed and their limits
- Next immediate action: one exact query, derivation, script, assay design, or textual audit
```

Keep verified primary sources distinct from reviews, secondary commentary, and your own hypotheses. When the host environment has a citation syntax, use it; otherwise provide exact titles and stable identifiers or URLs actually retrieved. Do not add a decorative bibliography of unread works.
