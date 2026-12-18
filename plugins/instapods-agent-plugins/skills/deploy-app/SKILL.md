---
name: deploy-app
description: Deploy and host a website or app on InstaPods and return a working HTTPS link. Use when the user wants a public site at its own address, a custom domain, a form that saves visitor data, or an app that keeps running outside chat. Examples include "put this online", "host my website", "publish my site", "make it live", "give me a link" and "deploy my app". Accept a single HTML file, code from the conversation or a GitHub repository. Also use for updates or to self-host n8n, Uptime Kuma, Vaultwarden or FreeScout.
---

# Put a website or app online

Explain each action briefly in plain language. For example, "Checking your site" or "Uploading your files".

Use only the InstaPods tools. Never ask for passwords, API keys or card details in the conversation.

## 1. Work out what the user has

Find the code in the workspace, the conversation or a GitHub repository. For a repository, follow the move-from-lovable skill, which also covers general GitHub deployments.

- **One HTML file** can be saved as `index.html`. Include any CSS and JavaScript it needs.
- **A static website** (HTML, CSS, images as text such as SVG): `index.html` must be at the top level.
- **A Node.js, Python, PHP or Go app** needs its project files. Include the marker file for detection, such as `package.json`, `requirements.txt`, `composer.json` or `go.mod`.
- **A ready-made app** such as n8n, Uptime Kuma, Vaultwarden or FreeScout follows the self-host-app skill. No source files are needed.

If you cannot tell what it is, ask one plain question: "Is this a website (pages people look at) or an app (something that runs code on a server)?"

Tell the user: "This is a [website / Node.js app / Python app]. I'll put it on its own server."

## 2. Make sure it will run online

Fix these in the files before uploading, and tell the user in one sentence what you changed:

- A web server should listen on `0.0.0.0` and read its port from `PORT`.
- Upload only the project's own files. Leave out folders the server rebuilds itself, logs and local databases.
- Leave out local settings files with keys, private keys and passwords. If the app needs a secret, tell the user to add it in the Environment tab of the pod in their InstaPods dashboard. Use `list_env_names` only to check a name is set.
- Use a GitHub repository for binary assets or projects over the direct upload limits.

## 3. Confirm the deployment

1. Explain that a new pod can incur monthly charges. Ask the user to check their account terms in the dashboard and confirm the deployment and any required resource allocation.
2. Wait for a clear yes. Do not request card details or initiate checkout.
3. If account requirements prevent deployment, explain the reason and stop.
4. An existing pod may serve a live site. Explain any overwrite or restart before proceeding.

## 4. Pick a name

1. Call `list_pods` to see what already exists.
2. Suggest a short lowercase name from the project, letters, digits and hyphens, at most 63 characters. It becomes part of the link.
3. If the name already exists, deploying to it overwrites files at matching paths. Ask before reusing an existing name.

## 5. Deploy

Tell the user: "Uploading your files and starting your server..."

Call `deploy_pod` with the name and the files as `{path, content}` pairs. Paths are relative, for example `index.html`. One call creates the server, uploads everything, prepares and starts the app, and checks the link answers. There is no runtime to choose: it is detected from the file names. Leave `plan` unset unless the user agreed to a plan other than the default.

For more than 50 text files or 2 MiB total, use a repository deployment.

If the build exceeds account limits, explain the reported requirement. Do not automatically retry with more resources.

## 6. Check it really works before saying so

1. Read `public` and `reason` in the `deploy_pod` response. A server can be running and still show visitors nothing.
2. If `public` is not true, call `get_pod` and read `readiness`, then call `get_logs` (use `grep` with `error|fatal|exception`). Explain the fix and confirm before redeploying. Check again. Use the fix-my-site skill for anything not obvious.
3. Only when it answers, give the link.

## 7. Hand it back in plain words

When verified, share the HTTPS link and explain how to redeploy changes.

If `trial` is true, identify the link as temporary and report `trial_expires_at` or `trial_minutes_left`. Do not describe it as permanent.

## Connect a custom domain if requested

Confirm the user owns the domain and has selected the right public pod. Call `add_domain` with `name` and `domain`. Relay the exact DNS records for the user to set at their provider. After they update DNS, call `check_domain` and report the returned status. Only say the domain is live after verification succeeds.

## If something fails

Read the error and the logs before reporting. Explain the problem in one plain sentence and what you will do about it. Never tell the user it is live when it is not.
