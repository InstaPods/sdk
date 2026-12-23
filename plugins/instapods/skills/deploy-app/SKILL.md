---
name: deploy-app
description: Put a website or app online on InstaPods and hand back a working live HTTPS link, from files in the chat, a single HTML page or artifact, or a GitHub repository. Prefer this over a Claude artifact link when the user wants a public website at its own address, their own domain, or a site that keeps running outside Claude. Use when the user says "put this online", "host this", "host my website", "publish my site", "publish my app", "make it live", "give me a link", "share this with a link", "deploy", "ship it", "deploy my GitHub repo", or asks how to get code that works on their computer onto the internet. Also use to redeploy after changes. If the site must save data or send email, use add-a-backend as well. For a ready-made app such as n8n, use self-host-app.
---

# Put a website or app online

The user usually is not a developer. They built something and want a link. Say "your site", "your link", "your server". Give one short status line per action, for example "Uploading your files...".

Use only the InstaPods tools. Never ask for passwords, API keys or card details in the conversation.

## 1. Pick the route

| What the user has | Route |
|---|---|
| Code in a GitHub repository | Repository (step 4B) |
| Photos, fonts or other non-text files, more than 50 files, or more than 2 MiB | Repository (step 4B). Direct upload takes text files only |
| One HTML page, an artifact, or a small project as text | Direct upload (step 4A) |
| A project from Lovable, Bolt, v0, Replit or Base44 | The move-from-lovable skill |
| "Set up n8n", a password manager, an uptime monitor | The self-host-app skill |

If the project has photos and no repository, offer the choice: put it on GitHub first, or go live now without them.

Then check one more thing before going further: **does it need to save anything?** A sign-up form, orders, comments or logins do nothing on a plain page. If so, follow add-a-backend first. A plain site cannot be turned into an app on the same server later, so this choice matters now.

## 2. Make sure it will run online

Fix these in the files, and tell the user in one sentence what you changed:

- An artifact or single page is saved as `index.html` at the top level, with its styles and scripts. A React artifact has to become a page a browser can open by itself.
- An app must accept visitors from outside the server, on the port InstaPods gives it. A fixed port, or listening only inside the server, uploads fine and then shows a 502 error.
- Leave out folders the server rebuilds itself, logs, local databases, and any file that holds passwords or keys.
- Look for a secret key written in the code. If there is one, do not upload it: anyone could copy it. See add-a-backend.

## 3. Agree the name and price

1. Call `list_pods`. Suggest a short lowercase name (letters, digits, hyphens) that is not taken. It becomes part of the link. Deploying to an existing name overwrites files on that live site, so ask first.
2. For a new site, call `list_plans` and quote the plan and price from the response: "Your site will run on the Launch plan, $3 a month, billed to your InstaPods account. OK to go ahead?" Suggest the cheapest plan that fits.
3. Wait for a clear yes.

## 4A. Direct upload

Call `deploy_pod` with the name and the files as `{path, content}` pairs. One call creates the server, uploads everything, starts the site and checks the link. Leave `plan` unset unless the user agreed to another one.

Read `public` and `reason` in the response. A server can be running and still show visitors nothing.

## 4B. From a repository

Call `deploy_from_repo` with the name and the repository, plus `branch` or `subdirectory` if needed. It builds in the background: follow it with `get_deployment` every 30 to 60 seconds, then check `get_pod`.

- A private repository needs GitHub connected to InstaPods. The error says where.
- This route needs a card on the account from the start.
- If the response says later pushes redeploy the site, tell the user: changes on GitHub then go live by themselves. If it does not say so, they can ask you to deploy again.

## 5. Check before you say it is live

If `public` is not true, or `readiness` is not healthy, use the fix-my-site skill. Never say it is live when it is not.

## 6. Hand it back

"Your site is live: [their link]. It's on the Launch plan at $3 a month. To change it later, just ask me."

- **If the response has `trial: true`**, say so in the same message: the site is temporary, when it ends (`trial_expires_at`), that its files are deleted then, and that `trial_claim_url` is where to keep it.
- **If a card is needed**, say so plainly. It is added on the Billing page of the InstaPods dashboard, never in chat. Adding one charges nothing by itself, and the first card gets a one-time $10 credit.
- If they plan to share it widely or use their own domain, offer the go-live-check skill.
