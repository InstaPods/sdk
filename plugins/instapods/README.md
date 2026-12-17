# InstaPods

You built something with Claude. It works on your screen. Now you want a link you can send to a friend, a client or the whole internet, and nobody tells you what to do next.

InstaPods puts it online for you. Say "put this online" and Claude ships your website or app to its own Linux server with a live HTTPS link, usually in about a minute. No servers to set up, no DNS, no SSL certificates, no config files. If it breaks later, Claude reads the logs, finds the cause and fixes it.

Plans start at **$3/month flat** (Launch plan: 1 CPU, 512 MB memory, 10 GB storage). No usage bills, no surprise charges. Your first card on file gets a one-time $10 credit, which covers about three months of a Launch pod. Claude always tells you the plan and price before it creates anything that costs money.

## Install

In Claude Code:

```
/plugin install instapods --marketplace InstaPods/sdk
```

Then sign in to InstaPods when asked. No account yet? Sign up free at https://app.instapods.com.

## Try saying

- "Put this app online and give me the link."
- "My site shows a 502. Fix it."
- "My site is slow. Move it to a bigger plan."
- "Host my portfolio website."
- "Set up n8n for me."
- "Add my OpenAI key to my app."
- "Undo that last change."
- "Move my Lovable app to my own server."

## What it can put online

- A single HTML page or a whole static website
- Node.js, Python, PHP and Go apps (it works out which from your files)
- Ready-made open-source apps from the InstaPods catalog, such as n8n, Uptime Kuma and Vaultwarden

## What's inside

Eight skills that teach Claude the safe way to do each job:

- **deploy-app**: puts your site or app online, checks the link really works, and hands it back in plain words.
- **fix-my-site**: finds out why a site is down or erroring, fixes it, and confirms it is back.
- **resize-pod**: explains plan options and prices in plain words, and only changes plan when you say yes.
- **self-host-app**: sets up a ready-made open-source app such as n8n, Uptime Kuma or Vaultwarden.
- **add-api-keys**: puts your API keys on the server, where visitors can't see them, never in the web page.
- **undo-changes**: takes a backup before risky changes and rolls your site back when something goes wrong.
- **send-emails**: lets your app send sign-up, password-reset and contact-form email, from your own domain if you like.
- **move-from-lovable**: moves an app from Lovable, Bolt, Replit, v0 or Base44 to your own server.

## What this plugin runs and connects to

- **One connection only**: the InstaPods server at `https://app.instapods.com/api/mcp`. This is the same server as the InstaPods connector in the Claude directory, so you see one set of tools. Nothing runs on your computer: there are no scripts, hooks or local programs in this plugin.
- **Sign-in**: you sign in to your InstaPods account with OAuth the first time. The plugin stores no passwords or keys.
- **What gets sent**: when you ask Claude to deploy, the files you choose are sent to your InstaPods server. When you ask about a problem, Claude reads that pod's logs and files. Data goes only between Claude and your own InstaPods account.
- **Permissions**: read-only actions (list pods, read logs and files, show plans) run freely. Actions that create, change or delete something (deploy, change plan, run a command, delete a pod) ask you first. Every action is limited to your own team's pods.
- **Payments**: no payment happens in chat. Cards, invoices and receipts are handled on instapods.com, never in the conversation.

## Links

- Website: https://instapods.com
- Docs: https://docs.instapods.com/mcp/overview
- Support: https://instapods.com/support/
- Privacy: https://instapods.com/privacy/
- Terms: https://instapods.com/terms/

MIT licensed.
