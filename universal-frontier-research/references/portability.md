# Portability and distribution

Use the canonical skill as the only content source. Generate adapters instead of maintaining divergent copies. The machine-readable target registry is [assets/platforms.json](../assets/platforms.json); scenario definitions are [assets/scenarios.json](../assets/scenarios.json).

## Build and verify

Resolve commands relative to the skill root. Python 3.10+ is sufficient; no third-party packages or network access are needed.

```bash
python3 scripts/build_universal.py --check
python3 scripts/build_universal.py --list-targets
python3 scripts/build_universal.py --targets all --output ./dist --archive
python3 scripts/build_universal.py --targets shared,claude,standalone,scenarios --output ./dist
python3 scripts/build_universal.py --verify --targets all --output ./dist --archive
```

The builder refuses to overwrite differing files unless `--force` is explicitly supplied. Identical rebuilds are safe. Unknown user files are preserved. `--force` applies only to files in the generated plan; review changes before using it. Archives use sorted paths and fixed metadata for reproducibility.

## Interpret compatibility honestly

- **Standard**: generated according to a published format specification. This does not prove that a particular client implements that specification.
- **Documented**: the target path or loading mechanism appears in official client documentation. The builder has not launched that client.
- **Fallback**: instruction text for prompt-based products or SDKs. Discovery, progressive disclosure, files, tools, persistence, and script execution depend on the host.
- **Generated, not client-tested**: structural validation and deterministic tests are not runtime certification. Say this when distributing or installing adapters.

The Agent Skills specification defines the folder format, not one mandatory global installation directory. `.agents/skills` is a shared convention supported by some clients, not a universal discovery guarantee. Hosted products may require upload APIs, registries, or manual prompt injection. Never auto-approve scripts, claim cloud synchronization, or invent plugin permissions.

## Select an adapter

| Target | Generated location or artifact | Intended use |
| --- | --- | --- |
| `canonical` | `universal-frontier-research/` | Portable Agent Skills source |
| `shared` | `.agents/skills/universal-frontier-research/` | Clients documenting the shared convention |
| `claude` | `.claude/skills/...` | Claude Code project |
| `codex` | `.agents/skills/...` | Codex repository |
| `gemini` | `.gemini/skills/...` | Gemini CLI workspace |
| `cursor` | `.cursor/skills/...` | Cursor project |
| `copilot` | `.github/skills/...` | GitHub Copilot / VS Code project |
| `roo` | `.roo/skills/...` | Roo Code project |
| `cline` | `.cline/skills/...` | Cline workspace |
| `devin` | `.devin/skills/...` | Devin, Devin CLI, and Devin Desktop / Cascade |
| `windsurf` | `.windsurf/skills/...` | Legacy Windsurf location still read by Devin/Cascade |
| `antigravity` | `.agents/skills/...` | Antigravity workspace |
| `agents-md` | `AGENTS.md` plus `.agents/skills/...` | Concise repository router |
| `agent-plugin` | `plugin.json` plus `skills/...` | Agent Plugins v1 loader |
| `openhands` | `.claude-plugin/plugin.json` plus `skills/...` | OpenHands Claude-compatible plugin loader |
| `standalone` | `SYSTEM_PROMPT.md`, `CORE_PROMPT.md` | Chat products and agent SDK instruction fields |
| `aider` | `CONVENTIONS.md` | `/read CONVENTIONS.md` or `aider --read CONVENTIONS.md` |
| `scenarios` | `scenarios/*.md`, `index.md`, JSON | Ready-to-customize research cases |

For standalone output, domain playbooks are appended to `SYSTEM_PROMPT.md`; use their headings instead of pretending to read files. In chat-only environments, emit research-state artifacts inline. Execute code only when the host actually provides execution and the user has authorized it. Mark unrun tests `DESIGNED` or `BLOCKED` as appropriate.

When official documentation changes, update `assets/platforms.json` after checking the primary source. Do not silently relabel a fallback as native support. Keep vendor-specific frontmatter, hooks, commands, permissions, secrets, and installation automation outside the portable core.
