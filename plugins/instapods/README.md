# InstaPods

InstaPods deploys and hosts websites and apps on your own Linux server.

You built something with Claude. It works on your screen. Now you want a link you can send to a friend, a client or the whole internet, and nobody tells you what to do next.

InstaPods puts it online for you. Say "put this online" and Claude ships your website or app to its own Linux server with a live HTTPS link, usually in about a minute. No servers to set up, no DNS, no SSL certificates, no config files. If it breaks later, Claude reads the logs, finds the cause and fixes it.

Plans start at **$3/month flat** (Launch plan: 1 CPU, 512 MB memory, 10 GB storage). No usage bills, no surprise charges. Your first card on file gets a one-time $10 credit, which covers about three months of a Launch pod. Claude always tells you the plan and price before it creates anything that costs money.

## Try saying

- "Put this app online and give me the link."
- "My site shows a 502. Fix it."
- "My site is slow. Move it to a bigger plan."
- "Host my portfolio website."
- "Set up n8n for me."
- "Deploy my GitHub repo."
- "My form doesn't save anything. Fix that."
- "Connect my own domain."
- "Is my site ready to share?"
- "Undo that last change."
- "Move my Lovable app to my own server."

## What it can put online

- A single HTML page or a whole static website
- Node.js, Python, PHP and Go apps (it works out which from your files)
- Ready-made open-source apps from the InstaPods catalog, such as n8n, Uptime Kuma and Vaultwarden

## What's inside

Six skills, one for each job people actually have:

- **deploy-app**: gets your site or app online, from files or a GitHub repository, and checks the link really works.
- **add-a-backend**: makes a page save sign-ups and data, send email, and keep its keys where visitors can't see them.
- **go-live-check**: checks your site before you share it, and connects your own domain.
- **fix-my-site**: finds out why a site is down, slow or broken, then repairs it, undoes the change, or moves it to a plan that fits.
- **self-host-app**: helps you choose, set up and lock down a ready-made app such as n8n, Uptime Kuma or Vaultwarden.
- **move-from-lovable**: moves an app from Lovable, Bolt, Replit, v0 or Base44 to your own server without breaking the old one.

## What this plugin runs and connects to

- **One connection only**: the InstaPods server. This is the same server as the InstaPods connector in the Claude directory, so you see one set of tools. Nothing runs on your computer: this plugin is only instructions for Claude plus the InstaPods connection.
- **Sign-in**: you sign in to your InstaPods account with OAuth the first time. The plugin stores no passwords or keys.
- **What gets sent**: when you ask Claude to deploy, the files you choose are sent to your InstaPods server. When you ask about a problem, Claude reads that pod's logs and files. Data goes only between Claude and your own InstaPods account.
- **Permissions**: read-only actions (list pods, read logs and files, show plans) run freely. Actions that create, change or delete something (deploy, change plan, delete a pod) ask you first. Every action is limited to your own team's pods.
- **Payments**: no payment happens in chat. Cards, invoices and receipts are handled in your InstaPods dashboard, never in the conversation.

MIT licensed.
