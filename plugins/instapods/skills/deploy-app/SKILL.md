---
name: deploy-app
description: Put a website or app online on InstaPods and hand back a working live HTTPS link. Use when the user says "put this online", "host this", "host my website", "publish my site", "publish my app", "make it live", "give me a link", "share this with a link", "deploy", "ship it", or asks how to get code that works on their computer onto the internet, including a single HTML file or an artifact Claude just built. Also use to redeploy after changes, and to set up a ready-made open-source app such as n8n, Uptime Kuma or Vaultwarden.
---

# Put a website or app online

The user usually is not a developer. They built something with Claude and want a link. Talk in plain words: say "your site", "your link", "your server", never runtime, preset, nginx, SSL, port or container. Give one short status line per action, for example "Checking the price..." or "Uploading your files...".

Use only the InstaPods tools. Never ask for passwords, API keys or card details in the conversation.

## 1. Work out what the user has

Find the code. It may be files in the workspace, code pasted in the chat, or an artifact Claude built earlier in this conversation.

- **One HTML file or an artifact**: save it as `index.html`. Inline any CSS and JavaScript it needs, or include those files too. A React artifact needs to become a plain `index.html` that loads React from a CDN, or a small static build.
- **A static website** (HTML, CSS, images as text such as SVG): `index.html` must be at the top level.
- **Node.js**: needs its dependency list with a start entry.
- **Python**: needs its dependency list or `.py` files.
- **PHP**: needs its dependency list or `.php` files.
- **A ready-made app the user names** (n8n, Uptime Kuma, Vaultwarden, a "self-hosted Bitwarden", "an uptime monitor"): skip to "Ready-made apps" below. Those take no files.

If you cannot tell what it is, ask one plain question: "Is this a website (pages people look at) or an app (something that runs code on a server)?"

Tell the user: "This is a [website / Node.js app / Python app]. I'll put it on its own server."

## 2. Make sure it will run online

Fix these in the files before uploading, and tell the user in one sentence what you changed:

- An app that listens for web requests must listen on host `0.0.0.0` and read its port from the `PORT` environment variable. An app on `127.0.0.1` or a hard-coded port uploads fine but the link shows a 502 error.
- Leave out dependency folders, virtual environments, version-control folders, build caches, logs and local databases. The server sets up dependencies itself.
- Leave out local settings files with keys, private keys and passwords. If the app needs a secret, tell the user to add it in the Environment tab of the pod in their InstaPods dashboard. Use `list_env_names` only to check a name is set.
- Binary files (photos, fonts) cannot be uploaded this way. Use SVG, or tell the user which images to add later.

## 3. Agree the price before creating anything

1. Call `list_plans`. Quote the plan name and `price_monthly_cents` from the response, not from memory.
2. Say it plainly: "Your site will run on the Launch plan: $3 a month, billed monthly to your InstaPods account. OK to go ahead?" Use the cheapest plan that fits unless the user asks for more. Never pick a paid plan silently.
3. Wait for a clear yes, then go ahead and deploy even if you do not know whether the account has a card. A first site on an account with no card may come back as a free temporary trial instead of a refusal (see step 7).
4. If the deploy is refused because the account needs a card, say so plainly: adding a card charges nothing, the first card gives a one-time $10 credit (about three months of Launch), and it is added at the Billing page of the InstaPods dashboard, never in chat. Then offer to try again.

## 4. Pick a name

1. Call `list_pods` to see what already exists.
2. Suggest a short lowercase name from the project, letters, digits and hyphens, at most 63 characters. It becomes part of the link.
3. If the name already exists, deploying to it replaces that site's files. Ask before reusing an existing name.

## 5. Deploy

Tell the user: "Uploading your files and starting your server..."

Call `deploy_pod` with the name and the files as `{path, content}` pairs. Paths are relative, for example `index.html` or `src/server.js`. One call creates the server, uploads everything, sets up dependencies, starts the app and checks the link answers. There is no runtime to choose: it is detected from the file names. Leave `plan` unset unless the user agreed to a plan other than the default.

Upload order does not matter inside one `deploy_pod` call. If the project is bigger than one call allows (50 files or 2 MiB), deploy the files the app needs to start first (the dependency list, then the file the app starts from), then add the rest with `write_file`, then call `manage_pod` with action `reload`.

If the response says the build is too big for the plan, tell the user which plan it names and its price, and ask before retrying on it.

## 6. Check it really works before saying so

1. Read `public` and `reason` in the `deploy_pod` response. A server can be running and still show visitors nothing.
2. If `public` is not true, call `get_pod` and read `readiness`, then call `get_logs` (use `grep` with `error|fatal|exception`). Fix the cause in the files, deploy again, and check again. Use the fix-my-site skill for anything not obvious.
3. Only when it answers, give the link.

## 7. Hand it back in plain words

"Your site is live: [their link] It's on the Launch plan at $3 a month. To change it later, just ask me."

If the response has `trial: true`, the site is a free temporary trial, not permanent. Say so in the same message: give the time left from `trial_expires_at` or `trial_minutes_left`, and the `trial_claim_url`, and explain that adding a card at that link keeps the site running on their own account. Later tool responses repeat `trial_minutes_left` and `trial_urgency`: when urgency is "warning" mention it, when it is "urgent" lead with it.

## Ready-made apps

1. Call `list_apps` and find the app's slug.
2. Tell the user the app's minimum plan (`min_plan`) and monthly price (`min_plan_price_monthly_cents`) from the response, which may be more than $3, and get a yes.
3. Call `create_pod` with `name` and `app_type` set to the slug. Leave `preset` empty.
4. If the app lists `required_env_vars`, it is not finished until they are set. Ask the user to add them in the pod's Environment tab, or, if they give you a value themselves, set it with `set_env` and do not repeat it back.
5. Check with `get_pod` that `readiness` is healthy before giving the link.

## If something fails

Read the error and the logs before reporting. Explain the problem in one plain sentence and what you will do about it. Never tell the user it is live when it is not.
