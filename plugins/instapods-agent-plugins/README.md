# InstaPods: Agent Plugins package (ChatGPT, Codex, Copilot and others)

This folder is the vendor-neutral Agent Plugins 1.0 package (`plugin.json` with the agent-plugins.org `$schema`, `mcp.json`, `assets/`, `skills/`). It is used for the OpenAI Plugins Directory (uploaded as a ZIP), GitHub Copilot, Grok Build, Kiro and Antigravity.

The Claude directory plugin lives in `../instapods/`. It has to stay separate, because Anthropic's directory refuses a new plugin that contains any image other than its icon.

`skills/` here is a copy of `../instapods/skills/`. When skills change there, copy them here before the next non-Claude submission.
