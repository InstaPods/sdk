---
name: self-host-app
description: Set up a ready-made open-source app on InstaPods, running on its own server with a live HTTPS link. Use when the user says "set up n8n", "self-host n8n", "set up Uptime Kuma", "self-host Bitwarden" or "Vaultwarden", "I want an uptime monitor", "I want my own password manager", "self-hosted alternative to Zapier / Notion / Calendly", "what's the self-hosted version of X", or names an open-source app they want running.
---

# Set up a ready-made app

The user usually is not a developer. They want a tool running, not a project. Talk in plain words, one short status line per action ("Finding the app...", "Starting your server...").

## 1. Find the app

Call `list_apps` with `query` set to what the user named (an app name, or the product it replaces, such as "Zapier" or "Bitwarden"). Each entry has the `slug`, what it `replaces`, its smallest plan (`min_plan`) and that plan's price (`min_plan_price_monthly_cents`).

- One clear match: use it.
- Several: offer the two or three best in one line each ("n8n: automations like Zapier, from $7/month").
- None: say InstaPods has no ready-made version, and offer to deploy it from its source code instead (deploy-app skill) if the user has it.

## 2. Agree the price

Say it plainly: "n8n runs on the Build plan, $7 a month, billed monthly to your InstaPods account. OK to set it up?" Quote the price from `list_apps`, never from memory; it may be more than $3. Wait for a clear yes. No payment happens in chat; cards are added on the Billing page of the InstaPods dashboard.

## 3. Create it

1. Call `list_pods` and pick a short lowercase name that is not taken (for example `n8n` or `my-n8n`). It becomes part of the link.
2. Call `create_pod` with `name` and `app_type` set to the slug. Leave `preset` empty and leave `plan` unset, so the app gets its minimum plan.
3. Tell the user: "Starting your n8n server. This usually takes under a minute."

## 4. Finish setup

- If the app entry lists `required_env_vars`, it is not ready until they are set. Explain each one in plain words. The user can add them in the pod's Environment tab in the InstaPods dashboard, or give them to you and you set them with `set_env` (never repeat a value back).
- Call `get_pod` and wait until `readiness` is healthy.

## 5. Hand it over

"Your n8n is live: [their link] Open it and create your admin account first, so nobody else can claim it." Most of these apps ask the first visitor to create the admin account, so say this every time.

If something fails, read `get_logs` before reporting, and explain the problem in one plain sentence.
