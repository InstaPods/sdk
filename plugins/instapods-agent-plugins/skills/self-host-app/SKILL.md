---
name: self-host-app
description: Set up a ready-made open-source app on InstaPods, running on its own server with a live HTTPS link. Use when the user says "set up n8n", "self-host n8n", "set up Uptime Kuma", "host FreeScout", "self-host Bitwarden" or "Vaultwarden", "I want an uptime monitor", "I want my own password manager", "self-hosted alternative to Zapier / Notion / Calendly", "what's the self-hosted version of X", or names an open-source app they want running.
---

# Set up a ready-made app

The user usually is not a developer. They want a tool running, not a project. Talk in plain words, one short status line per action ("Finding the app...", "Starting your server...").

## 1. Find the app

Call `list_apps` with `query` set to what the user named (an app name, or the product it replaces, such as "Zapier" or "Bitwarden"). Each entry has the `slug`, what it `replaces`, its smallest plan (`min_plan`) and that plan's price (`min_plan_price_monthly_cents`).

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
