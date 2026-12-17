---
name: add-api-keys
description: Add, change or remove an API key or other secret setting on an InstaPods site, safely on the server instead of in the browser code. Use when the user says "add my OpenAI key", "add my API key", "set my Stripe key", "connect Supabase", "my app needs a database URL", "keep my API key secret", "my key is exposed in the frontend", "set an environment variable", ".env", or the app fails because a key or setting is missing.
---

# Add an API key or secret setting

The user usually is not a developer. Explain that a key belongs on the server, where visitors cannot see it, not inside the web page. One short status line per action.

## 1. Find the site and what it needs

1. Find the pod with `list_pods` or `get_pod`.
2. Call `list_env_names` to see which names are already set. Values are never shown by any tool.
3. Work out the exact name the app reads, by reading its code with `read_file` (for example `process.env.OPENAI_API_KEY`, `os.environ["OPENAI_API_KEY"]` or `import.meta.env.VITE_...`). Use that exact name.

**A key in front-end code is visible to anyone.** Names starting with `VITE_`, `NEXT_PUBLIC_` or `REACT_APP_` are built into the web page. If the user is putting a secret key (OpenAI, Stripe secret key, a database password) into one of those, stop and explain in one sentence that anyone visiting the site could copy it, and that the call needs to move to the server side. Offer to make that change.

## 2. Get the value safely

Offer two ways, and recommend the first:

1. **Most private:** the user adds it in their pod's **Environment** tab on instapods.com, so the key never appears in this chat.
2. **Quickest:** the user pastes it here and you set it.

Never ask for the value in any other way, never print it back, and never write it into a code file.

## 3. Set it

Call `set_env` with the pod name and `vars` as `{"NAME": "value"}`. It writes the file the app reads, protects it, and restarts the app. Read the response's `warnings`: some names are managed by InstaPods, and overriding them can take the site down. If one is flagged, stop and explain.

To remove a key, confirm first that the app will no longer have it, then call `delete_env`.

## 4. Check it works

Call `get_pod` (`readiness`) and `get_logs` with `grep` set to the feature that uses the key, or to `error|unauthorized|401|invalid`. Then: "Your OpenAI key is set on the server and your app restarted. Try the feature that uses it."

If the app built the value into its pages at build time (a `VITE_` name, for example), it needs a fresh build to pick up the change. Say so, and redeploy with the deploy-app skill.
