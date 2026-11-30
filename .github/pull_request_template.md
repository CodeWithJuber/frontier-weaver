## Change

Describe the problem, chosen mechanism, and user-visible effect.

## Executed evidence

- [ ] `python3 -m unittest discover -s tests -v`
- [ ] `python3 universal-frontier-research/scripts/build_universal.py --check`
- [ ] `python3 scripts/build_release.py --output ./release`
- [ ] Documentation and changelog updated where applicable

Paste meaningful results or identify exactly what was not executed.

## Safety and compatibility

- [ ] No secrets, private data, or generated `dist/` / `release/` files included
- [ ] Non-destructive writes and least-privilege permissions preserved
- [ ] Compatibility labels and primary documentation updated where needed
- [ ] Limitations and rollback implications stated
