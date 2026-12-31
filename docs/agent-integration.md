# Agent integration

Open the workspace root. [Codex](https://developers.openai.com/codex/skills/) and [Antigravity](https://antigravity.google/docs/skills) discover .agents/skills. [Claude Code](https://code.claude.com/docs/en/skills) reads CLAUDE.md and the corresponding relative links in .claude/skills. Where links are unavailable, open AGENTS.md and the selected SKILL.md directly.

The four local roles are planning, source analysis, Manim production and QA. For general craft they reference the optional [upstream manim skill](https://github.com/awesome-skills/manim-skill/tree/f8479fa475aace157f12a161519e4bb497a35fbf). It was installed in ~/.agents/skills/manim on the audit machine with user-level links for Claude and Antigravity. It is independent of the Manim Python dependency. Keep the upstream files intact. On a new machine the projects and local review player work without it. Read the pinned references directly or install with the Codex installer if available.

```sh
python3 ~/.codex/skills/.system/skill-installer/scripts/install-skill-from-github.py \
  --repo awesome-skills/manim-skill --ref f8479fa475aace157f12a161519e4bb497a35fbf \
  --path . --name manim --dest "$HOME/.agents/skills"
```

Check discovery in a fresh session. Ask the agent to plan a stable merge, keep duplicate items identifiable and give the preview command. Verify it can open a sampled PNG and explain the active state. Check native invocation separately from filesystem readability. No MCP server or private key is required.
