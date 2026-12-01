# Frontier Weaver

**Weave open questions into falsifiable, evidence-led research programs.**

Frontier Weaver is the open-source home of **Universal Frontier Research**: a portable Agent Skill for discovering and investigating unsolved problems, anomalies, contradictions, formal conjectures, empirical mechanisms, systems barriers, and source-grounded textual questions.

[![CI](https://github.com/CodeWithJuber/frontier-weaver/actions/workflows/ci.yml/badge.svg)](https://github.com/CodeWithJuber/frontier-weaver/actions/workflows/ci.yml)
[![Latest release](https://img.shields.io/github/v/release/CodeWithJuber/frontier-weaver)](https://github.com/CodeWithJuber/frontier-weaver/releases/latest)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE.txt)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/)

Version **2.0.0** · License **MIT** · Python **3.10+ standard library only**

## Why Frontier Weaver

“Universal” means **one canonical research core plus native and generic adapters**, not the false claim that every AI product shares a discovery path or permission model. The project separates specification-based support, officially documented paths, prompt fallbacks, and client-runtime certification.

## What is included

- One canonical Agent Skill: `universal-frontier-research/`
- **18 generated targets** covering native/shared skill folders, Agent Plugins v1, OpenHands, `AGENTS.md`, standalone prompts, Aider, and scenarios
- **24 editable research scenario templates**
- Six domain playbooks: ML/AI, mathematics, biology/medicine, physics, systems engineering, and Quranic studies/Classical Arabic exegesis
- A focused route for one proof or counterexample, with a finite-state [workflow comparison tool](universal-frontier-research/scripts/compare_workflows.py)
- A [scientific research prompt guide](universal-frontier-research/references/scientific-research-agent-prompts.md) with an eight-stage master prompt, six [specialist roles](universal-frontier-research/references/scientific-research-agent-prompts.md#specialist-prompts-for-a-research-team), a [task starter](universal-frontier-research/references/scientific-research-agent-prompts.md#starter-message-for-a-research-task), a worked language example and historical sources
- A non-destructive persistent-workspace initializer
- A [recursive research loop](universal-frontier-research/references/scientific-research-agent-prompts.md#make-a-blocker-the-active-research-question) for blockers in any field, with contextual tafsir, an independent test and a return to the original question. Its [method selection guide](universal-frontier-research/references/scientific-research-agent-prompts.md#choose-a-method-for-the-local-question) spans classical philosophy, experimental design and AI-assisted discovery.
- A deterministic builder with source checks, target selection, byte verification, SHA-256 manifests, and reproducible ZIP output
- Standard-library integration tests, release packaging, CI, and a cited compatibility report

## Install from a release

Download the latest assets from [GitHub Releases](https://github.com/CodeWithJuber/frontier-weaver/releases/latest):

- `universal-frontier-research-VERSION.skill` — installable canonical skill
- `frontier-weaver-VERSION-adapters.zip` — all 18 generated targets
- `frontier-weaver-VERSION-opensource.zip` — complete source and generated distribution
- `SHA256SUMS.txt` — release-asset checksums

Verify downloads with `sha256sum -c SHA256SUMS.txt` after placing the file beside the assets.

## Build everything

```bash
cd universal-frontier-research
python3 scripts/build_universal.py --check
python3 scripts/build_universal.py --list-targets
python3 scripts/build_universal.py --targets all --output ../dist --archive
python3 scripts/build_universal.py --verify --targets all --output ../dist --archive
```

Build a subset by comma-separated target ID:

```bash
python3 scripts/build_universal.py \
  --targets claude,codex,cursor,standalone,scenarios \
  --output ../dist
```

The builder refuses to overwrite differing files. Use a new output directory, or pass `--force` only after reviewing conflicting generated files. Identical rebuilds and unrelated user files are preserved. Output cannot replace the canonical source, and symlinked output components are rejected.

## Use an adapter

Prebuilt targets are under `dist/`. Each target contains an `INSTALL.md` with intended use, primary documentation, and limitations.

- For a native/shared skill target, copy its generated relative directory into the repository root. For example, `dist/claude/` contains `.claude/skills/universal-frontier-research/`.
- For `agent-plugin`, load the target with a client that explicitly supports Agent Plugins v1.
- For `openhands`, use the documented Claude-compatible plugin loading mechanism.
- For prompt-only products or agent SDKs, use `dist/standalone/SYSTEM_PROMPT.md`; it embeds all research playbooks.
- For Aider, use `aider --read CONVENTIONS.md` or `/read CONVENTIONS.md` with the generated file.
- For a ready-to-customize case, open `dist/scenarios/scenarios/index.md` and replace `{{TOPIC}}`, `{{CONTEXT}}`, and `{{BUDGET}}`.

**Compatibility is not runtime certification.** “Standard” and “documented” describe the specification or official documentation basis. The package is structurally validated and tested, but third-party clients are not automatically launched. Hosted products, cloud sessions, invocation syntax, tool permissions, persistence, and script execution can differ.

## Initialize a research workspace

```bash
python3 universal-frontier-research/scripts/init_workspace.py \
  "Your open research question" --root ./workspaces
```

The utility creates five state/evidence files and preserves existing files on repeat runs. Chat-only agents should reproduce those artifacts inline and must not claim files or tests were executed.

## Run tests and package a release

```bash
python3 -m unittest discover -s tests -v
python3 universal-frontier-research/scripts/build_universal.py --check
python3 scripts/build_release.py --output ./release
```

The tests cover every target, canonical-copy equality, plugin manifests, self-contained prompts, scenario coverage, manifest hashes, archive integrity, deterministic independent builds, overwrite refusal, explicit force, tamper detection, unknown-file preservation, target subsets, Unicode workspaces, and release assets.

## Contribute and maintain

Edit only canonical files in `universal-frontier-research/`. Platform metadata lives in `assets/platforms.json`; scenario definitions live in `assets/scenarios.json`. Run all tests before submitting changes. Recheck official documentation before changing a target path or support label, and never turn a prompt fallback into a native-support claim without evidence.

- [Contributing guide](CONTRIBUTING.md)
- [Release process](RELEASING.md)
- [Security policy](SECURITY.md)
- [Changelog](CHANGELOG.md)
- [Compatibility and verification report](docs/compatibility-report.md)
- [Code of conduct](CODE_OF_CONDUCT.md)

Generated `dist/` and `release/` content is ignored for normal Git commits. CI builds it from source; releases publish the resulting assets.

## License

MIT. See [LICENSE.txt](LICENSE.txt). No third-party endorsement is implied.
