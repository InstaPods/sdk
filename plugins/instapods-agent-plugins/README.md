# InstaPods: Agent Plugins package (ChatGPT, Codex, Copilot and others)

This folder is the vendor-neutral Agent Plugins 1.0 package (`plugin.json` with the agent-plugins.org `$schema`, `mcp.json`, `assets/`, `skills/`). It is used for the OpenAI Plugins Directory (uploaded as a ZIP), GitHub Copilot, Grok Build, Kiro and Antigravity.

The Claude directory plugin lives in `../instapods/`. It has to stay separate, because Anthropic's directory refuses a new plugin that contains any image other than its icon.

`skills/` is based on `../instapods/skills/`. When syncing, preserve the portable wording, dashboard-only handling of secrets, account and consent checks, and the live GitHub deployment workflow. Check the [OpenAI listing rules](https://developers.openai.com/plugins/plugin-guidelines) before copying descriptions or pricing examples.
