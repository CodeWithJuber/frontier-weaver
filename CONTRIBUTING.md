# Contributing to Frontier Weaver

Contributions are welcome for research methodology, domain playbooks, platform adapters, scenario coverage, verification, documentation, and release engineering.

## Development setup

Python 3.10+ is the only requirement. Runtime and test code use the Python standard library; do not add a dependency unless its benefit and maintenance cost are justified in the pull request.

```bash
git clone https://github.com/CodeWithJuber/frontier-weaver.git
cd frontier-weaver
python3 -m unittest discover -s tests -v
python3 universal-frontier-research/scripts/build_universal.py --check
python3 scripts/build_release.py --output ./release
```

## Make a change

1. Open an issue for substantial compatibility or methodology changes.
2. Create a focused branch from `main`.
3. Edit canonical content under `universal-frontier-research/`; never hand-edit generated copies under `dist/`.
4. Update `assets/platforms.json` for adapter changes and `assets/scenarios.json` for scenario changes.
5. Add or adjust tests for every behavioral change.
6. Run the complete test and release-package commands above.
7. Update documentation and `CHANGELOG.md` when user-visible behavior changes.
8. Open a pull request describing evidence, executed checks, limitations, and rollback impact.

## Compatibility claims

Use primary product documentation for every new target path. Mark targets as `standard`, `documented`, or `fallback` according to `references/portability.md`. Do not claim client-runtime certification unless the exact client, version, surface, invocation, and date were actually tested and recorded. Never treat a failed search as proof that a client lacks support.

## Research content

Do not fabricate citations, papers, identifiers, equations, results, textual readings, or scholarly consensus. Keep empirical falsification, mathematical proof, systems measurement, and textual exegesis distinct. Scenario templates must require disconfirmation and execution honesty. Clinical content must remain non-personalized and mechanistic; do not add actionable harmful biological enablement.

## Style and review

Use UTF-8, LF endings, relative paths, deterministic ordering, and concise instructions. Preserve non-destructive writes and explicit overwrite behavior. Keep GitHub Actions permissions minimal and action versions pinned. Pull requests should explain what was executed rather than saying only “tested” or “works.”

By contributing, you agree that your contribution is licensed under the repository’s MIT license.
