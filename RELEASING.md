# Release process

Frontier Weaver uses automated, source-built GitHub releases.

## Prepare

1. Confirm all issues intended for the release are resolved or explicitly deferred.
2. Update `VERSION`, `universal-frontier-research/assets/platforms.json` (`version`), and `CITATION.cff` to the same Semantic Version.
3. Add a dated `CHANGELOG.md` section for that version.
4. Update compatibility research dates and documentation when adapter sources were rechecked.
5. Run the complete local gate:

```bash
python3 -m unittest discover -s tests -v
python3 universal-frontier-research/scripts/build_universal.py --check
python3 scripts/build_release.py --version "$(cat VERSION)" --output ./release
```

6. Inspect the three release assets, `SHA256SUMS.txt`, and generated release notes. Do not commit `dist/` or `release/`.

## Publish

Merging a version change to `main` triggers `.github/workflows/release.yml`. The workflow runs the full tests, builds release assets from the tagged source revision, creates tag `vVERSION` when needed, and publishes the release with checksums. A workflow dispatch can retry a missing release; an existing release is left unchanged.

After publication, verify:

- CI and release workflows completed successfully.
- The tag points to the intended source commit.
- Release notes match the changelog.
- The `.skill`, adapters ZIP, open-source ZIP, and checksum file download correctly.
- Checksums match freshly downloaded assets.

## Repair

Never overwrite a published release silently. Use a patch version for source or asset corrections. If a release is compromised, mark it as unsuitable in the security policy/advisory, revoke affected credentials if any, and publish a new verified release.
