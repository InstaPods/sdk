# InstaPods SDK

Tools and integrations for deploying and managing apps on [InstaPods](https://instapods.com) with AI assistants.

InstaPods is app hosting for developers — real Linux servers, one command. Deploy Node.js, Python, PHP, and static apps in seconds. This SDK provides two ways to integrate InstaPods with Claude:

## Integration Paths

### Claude Code (CLI Skill)

A skill that teaches Claude Code how to deploy and debug apps using the `instapods` CLI.

**Setup:**

1. Install the CLI:
   ```bash
   curl -fsSL https://instapods.com/install.sh | sh
   instapods auth login
   ```

2. Copy the skill to your project:
   ```bash
   mkdir -p .claude/skills/instapods-cli
   curl -fsSL https://raw.githubusercontent.com/instapods/sdk/main/skills/instapods-cli/SKILL.md \
     -o .claude/skills/instapods-cli/SKILL.md
   ```

3. Ask Claude Code to deploy:
   ```
   > deploy my app to instapods
   > my app is returning 502, help me debug
   > add a PostgreSQL database to my pod
   ```

### Claude Desktop / Claude.ai (MCP Skill)

Two options — use the MCP skill for guided workflows, or connect directly via MCP.

**Option A: MCP Skill (recommended)**

Copy the skill to your project:
```bash
mkdir -p .claude/skills/instapods-mcp
curl -fsSL https://raw.githubusercontent.com/instapods/sdk/main/skills/instapods-mcp/SKILL.md \
  -o .claude/skills/instapods-mcp/SKILL.md
```

**Option B: Direct MCP connection**

Add to your Claude Desktop config (`~/Library/Application Support/Claude/claude_desktop_config.json`):

```json
{
  "mcpServers": {
    "instapods": {
      "url": "https://app.instapods.com/api/mcp"
    }
  }
}
```

On first use, Claude will walk you through OAuth authentication. See [mcp/README.md](mcp/README.md) for the full setup guide.

The MCP server includes built-in prompts:
- **deploy-app** — Guided deployment workflow
- **debug-pod** — Systematic pod diagnosis
- **getting-started** — Overview of available tools and resources

## What's in This Repo

```
sdk/
├── README.md                              # This file
├── server.json                            # MCP Registry manifest (see below)
├── skills/
│   ├── instapods-cli/
│   │   └── SKILL.md                       # Skill for Claude Code (uses CLI)
│   └── instapods-mcp/
│       └── SKILL.md                       # Skill for Claude Desktop/Claude.ai (uses MCP tools)
├── .claude-plugin/
│   └── marketplace.json                   # Claude Code marketplace (lists plugins/instapods)
├── plugins/
│   ├── instapods/                         # Claude plugin
│   ├── instapods-agent-plugins/           # Portable package
│   └── instapods-openai/                  # Existing-pod pilot for OpenAI review
├── scripts/check_openai_plugin.py         # Offline pilot checks
├── mcp/
│   └── README.md                          # MCP server setup guide
└── cli/
    └── README.md                          # CLI quick reference
```

## Agent plugins

The packages have independent manifests, skills and versions. Keep changes to one client's permissions in its own package.

- `plugins/instapods-agent-plugins/` connects to the general InstaPods MCP server.
- `plugins/instapods-openai/` is a review candidate for the existing [InstaPods directory listing](https://chatgpt.com/plugins/plugin_asdk_app_6ac0d2929ab481919f0f3c64bc4b0ecc). Its OAuth resource and tools are restricted to existing pods. The package cannot provision pods or change plans. A checkout of this folder does not establish which version is live.
- `plugins/instapods/` contains the Claude plugin and its own MCP configuration.

### Check the OpenAI candidate

Run `python3 scripts/check_openai_plugin.py` from the repository root. Pass `--tools path/to/tools-list.json` to compare the six expected tools with a sanitized MCP `tools/list` result from the restricted server. These checks cover the package contract. Test authentication, permissions and both deployment paths separately before release.

For the staged read-only expansion, keep the six-tool capture and compare it with the new response. Use sanitized JSON results without tokens or customer data.

```sh
python3 scripts/check_openai_plugin.py --tools staged.json --round-one-baseline six-tools.json
```

This mode requires the original six definitions to match exactly and checks four more reads for domain status, backup history, file listings and environment variable names. It leaves the package checks and review cases at the six-tool baseline. Check the consent screen, server instructions and actual responses separately. Keep the uploaded package fixed during the comparison.

Use the [OpenAI submission guide](https://developers.openai.com/plugins/deploy/submission#stage-an-mcp-update) for staging. The server key remains `instapods`. The OAuth block in `mcp.json` follows OpenAI's submission format. The generic Agent Plugins 1.0 MCP schema rejects this server extension. Keep the implementation and package in sync, and verify the uploaded configuration before switching the connection.

### Install the Claude plugin

```
/plugin install instapods --marketplace InstaPods/sdk
```

or, on older Claude Code versions:

```
/plugin marketplace add InstaPods/sdk
/plugin install instapods@instapods
```

For a Claude release, bump `plugins/instapods/.claude-plugin/plugin.json` and run
`claude plugin validate --strict ./plugins/instapods` and `claude plugin validate --strict .`.

## MCP Registry

InstaPods is listed in the official [MCP Registry](https://registry.modelcontextprotocol.io) as
`com.instapods/instapods`. `server.json` in this repo is the source of truth for that listing:

```bash
curl -s "https://registry.modelcontextprotocol.io/v0/servers?search=instapods"
```

To publish an update, bump `version` in `server.json`, then push a matching tag:

```bash
git tag mcp-v1.1.0 && git push origin mcp-v1.1.0
```

That runs [`.github/workflows/publish-mcp-registry.yml`](.github/workflows/publish-mcp-registry.yml),
which publishes via `mcp-publisher`. The registry rejects a version that already exists, so every
publish needs a new `version`.

Authentication is domain-based: the registry namespace `com.instapods/*` is proved by the Ed25519
public key served at `https://instapods.com/.well-known/mcp-registry-auth`. The workflow signs with
the matching private key from the `MCP_REGISTRY_PRIVATE_KEY` repo secret. GitHub OIDC is not an
option here — it only grants the `io.github.*` namespace.

## Links

- [InstaPods Dashboard](https://app.instapods.com)
- [Documentation](https://docs.instapods.com)
- [CLI Releases](https://github.com/InstaPods/sdk/releases)
- [MCP Registry listing](https://registry.modelcontextprotocol.io/v0/servers?search=instapods)

## License

MIT
