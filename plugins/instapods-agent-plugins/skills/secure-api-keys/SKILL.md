---
name: secure-api-keys
description: Add, change or remove an API key or other secret setting on an InstaPods site, safely on the server instead of in the browser code. Use when the user says "add my OpenAI key", "add my API key", "set my Stripe key", "connect Supabase", "my app needs a database URL", "keep my API key secret", "my key is exposed in the frontend", "set an environment variable", "env file", or the app fails because a key or setting is missing.
---

# Add an API key or secret setting

The user usually is not a developer. Explain that a key belongs on the server, where visitors cannot see it, not inside the web page. One short status line per action.

## 1. Find the site and what it needs

1. Find the pod with `list_pods` or `get_pod`.
2. Call `list_env_names` to see which names are already set. This call returns names only.
3. Work out the exact setting name the app expects by reading its code on the pod with `read_file` (for example a name like OPENAI_API_KEY). Use that exact name.

**A key in front-end code is visible to anyone.** Names starting with `VITE_`, `NEXT_PUBLIC_` or `REACT_APP_` are built into the web page. If the user is putting a secret key (OpenAI, Stripe secret key, a database password) into one of those, stop and explain in one sentence that anyone visiting the site could copy it, and that the call needs to move to the server side. Offer to make that change.

## 2. Configure the setting privately

Ask the user to add, change or remove the named setting in the pod's **Environment** tab in the InstaPods dashboard. Explain that changing a required setting may interrupt the site. Never request, repeat, store or pass a secret through chat or tool arguments. If a secret has been shared, recommend revoking and replacing it at its provider.

## 3. Check the result

Once the user confirms, check the name with `list_env_names` and the site's readiness with `get_pod`. A name alone cannot prove a value works. Ask the user to test the feature. If the issue persists, look for relevant errors without displaying sensitive log data.

Public settings embedded at build time may require a fresh build. Confirm before redeploying.
