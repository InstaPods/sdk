---
name: deploy-app
description: Deploy the project in the current workspace to InstaPods and confirm it is serving at its public URL. Use when the user asks to put an app or site online, host it, ship it, or get a live URL for code they already have, and when redeploying after changes.
---

# Deploy an app to InstaPods

Use this when the user wants code they are working on running at a public HTTPS URL.

For a ready-made open-source application (n8n, Uptime Kuma and similar) do not use this workflow: call `list_apps`, then `create_pod` with `app_type`. Those take no files.

## 1. Choose the files

`deploy_pod` takes text files as `{path, content}` pairs. Paths are relative to the pod's app root. One call accepts at most 50 files and 2 MiB in total.

- Include the source and the file that identifies the runtime: `package.json` (Node.js), `requirements.txt` (Python), `composer.json` (PHP), `go.mod` (Go) or `index.html` (static site). The runtime is detected from these names, so there is no runtime parameter to set.
- Leave out dependency folders (`node_modules`, `vendor`, virtual environments), build caches, `.git`, editor settings, logs and local databases. Dependencies are installed on the pod.
- Exclude `.env` files, private keys, tokens, credentials, local databases, and customer data. If the app needs authentication secrets, ask the user to configure them in the pod's Environment tab in their own InstaPods dashboard. Do not ask for their values in the conversation or pass them to tools. Use `list_env_names` only to check names.
- If the project does not fit in one call, deploy the files the app needs to start, add the rest with `write_file`, then call `manage_pod` with action `reload`.

## 2. Check the app can be reached

- An app that listens on a port must bind `0.0.0.0` and read the port from the `PORT` environment variable. An app bound to `127.0.0.1` deploys but its URL returns 502.
- A static site needs `index.html` at the top level of the files.

Fix these in the workspace before deploying, and tell the user what you changed.

## 3. Deploy

1. Pick a pod name: lowercase, DNS-safe, at most 63 characters. It becomes part of the URL.
2. Deploying to a name that already exists updates that pod and overwrites files at the same paths. If the user did not name a pod, call `list_pods` first and do not reuse an existing name without asking.
3. A new pod uses the connected InstaPods account and can affect its ongoing hosting charges. Explain persistent resource creation or file replacement and the account impact, and resolve unclear intent before acting. Leave `plan` unset unless the user asks for a specific plan. If the account cannot deploy, explain the returned limitation rather than claiming success.
4. Call `deploy_pod` with the name and the files.

## 4. Verify before reporting

Read `public` and `reason` in the response. A pod can exist and be running without serving anything a visitor can see.

If the response includes `trial: true`, explain that the pod is temporary and give the deadline from the response. Do not describe it as permanent or initiate a purchase to retain it.

- If `public` is true, give the user the URL.
- If not, do not say it is live. Call `get_pod` and read `readiness`, then `get_logs` (pass `grep` to search for an error rather than reading the tail). Fix the cause in the workspace and deploy again to the same name.

## 5. Report

Tell the user the URL, pod name, and anything you left out or changed. State the pod's persistence accurately from the response, including any expiry. Do not report an unhealthy or stale readiness result as current success.
