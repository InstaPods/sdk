---
name: self-host-app
description: Choose and set up a ready-made open-source app on InstaPods, running on its own server with a live HTTPS link. Use when the user says "set up n8n", "self-host n8n", "set up Uptime Kuma", "self-host Bitwarden" or "Vaultwarden", "self-host Nextcloud", "I want an uptime monitor", "I want my own password manager", "self-hosted alternative to Zapier / Notion / Calendly", "what's the self-hosted version of X", or names an open-source app they want running.
---

# Set up a ready-made app

The user wants a tool running, not a project. Talk in plain words, one short status line per action.

## 1. Choose the right app

Call `list_apps` with `query` set to what the user named: an app, or the product it replaces, such as "Zapier".

- **One clear match:** use it.
- **Several:** recommend one and say why in a sentence, then name one alternative. Go by what they want to do and by price (`min_plan_price_monthly_cents`), not by the order of the list.
- **None:** say so. If it is their own code or an open-source project on GitHub, offer deploy-app.

If they are replacing a paid product, say what they give up as well as what they save: they look after their own data and users, and some features of the paid product may be missing.

## 2. Agree the price

"n8n runs on the Build plan, $7 a month, billed to your InstaPods account. OK to set it up?" Quote the price from `list_apps`. A card is needed on the account first, added on the Billing page of the InstaPods dashboard, never in chat. Wait for a clear yes.

## 3. Create it

1. Call `list_pods` and pick a short free name. It becomes part of the link.
2. Call `create_pod` with `name` and `app_type` set to the slug. Leave `preset` and `plan` empty, so the app gets the smallest plan it runs on.
3. Call `get_pod` until `readiness` is healthy.

If the app lists `required_env_vars`, it is not finished yet. Explain each one in plain words and where to get it. The user adds the values in the pod's **Environment** tab in the InstaPods dashboard. Do not take them in chat.

## 4. Close the front door

A new app is on the public internet straight away. Do this before anything else:

- **If the app opens on a "create your account" page**, the first visitor becomes the owner. Ask the user to open the link and create their account now, and wait until they say it is done.
- **If it opens on a sign-in page**, the first account usually exists already. Its login is on the pod's page in the InstaPods dashboard. Ask them to change the password after signing in.
- **If anyone can still sign up**, and it is meant to be private, help them turn sign-ups off.

## 5. Make it useful

Do not stop at the link. Offer the one next step that makes this app worth having:

- **Automation (n8n):** build a first workflow for the job they described.
- **Uptime monitor:** add their own site as the first monitor, with an alert.
- **Password manager:** bring in passwords from the old one, then turn sign-ups off.
- **Anything that sends invitations or alerts:** turn on email with `enable_pod_email` (Build plan and up).

Finish with: the link, the plan and price, that backups run by themselves, and that go-live-check can connect their own domain.

If something fails, use the fix-my-site skill.
