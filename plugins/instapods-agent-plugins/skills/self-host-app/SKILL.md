---
name: self-host-app
description: Set up a self-hosted app from the InstaPods catalog. Use when the user wants to run n8n, Uptime Kuma, Vaultwarden or FreeScout, or requests an automation tool, uptime monitor, password manager or help desk.
---

# Set up a ready-made app

The user usually is not a developer. They want a tool running, not a project. Talk in plain words, one short status line per action ("Finding the app...", "Starting your server...").

## 1. Find the app

Call `list_apps` with `query` set to the requested app or function. Verify the catalog slug, minimum requirements and any required settings before proceeding.

- One clear match: use it.
- Several matches may fit. Offer two or three by function and ask which the user wants.
- None: say InstaPods has no ready-made version, and offer to deploy it from its source code instead (deploy-app skill) if the user has it.

## 2. Confirm the new pod

Check the minimum requirements against the user’s account. Explain that creating the pod can incur recurring charges. Ask the user to review the terms in the dashboard and confirm before creating it. Never request payment details.

## 3. Create it

1. Call `list_pods` and pick a short lowercase name that is not taken (for example `n8n` or `my-n8n`). It becomes part of the link.
2. Call `create_pod` with the chosen pod `name` and the catalog slug as `app_type`. Omit `preset` and leave `plan` unset, so the app gets its minimum plan.
3. Report any setup requirements or errors from the response.

## 4. Finish setup

- For `required_env_vars`, explain the required names. Have the user add values in the dashboard using the secure-api-keys skill.
- Call `get_pod` and wait until `readiness` is healthy.

## 5. Hand it over

Share the verified HTTPS link. If the app requires an initial administrator account, advise the user to create it promptly on the site.

If something fails, read `get_logs` before reporting, and explain the problem in one plain sentence.
