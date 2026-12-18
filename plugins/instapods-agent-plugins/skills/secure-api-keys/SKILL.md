---
name: secure-api-keys
description: Help the user configure API keys, database URLs and other private settings in the InstaPods dashboard. Use for missing environment variables, changes to server settings or secrets exposed in browser code. Check names only and keep values out of chat.
---

# Add an API key or secret setting

The user usually is not a developer. Explain that a key belongs on the server, where visitors cannot see it, not inside the web page. One short status line per action.

## 1. Find the site and what it needs

1. Find the pod with `list_pods` or `get_pod`.
2. Call `list_env_names` to see which names are already set. This call returns names only.
3. Identify the setting name the app expects from the relevant source code using `read_file`. Avoid secret files and use only the name.

**A key in front-end code is visible to visitors.** Settings with prefixes such as `VITE_`, `NEXT_PUBLIC_` or `REACT_APP_` may be built into web pages. If a private key or database password would be exposed, explain the risk and offer to move the operation to the server.

## 2. Configure the setting privately

Ask the user to add, change or remove the named setting in the pod's **Environment** tab in the InstaPods dashboard. Explain that changing a required setting may interrupt the site. Never request, repeat, store or pass a secret through chat or tool arguments. If a secret has been shared, recommend revoking and replacing it at its provider.

## 3. Check the result

Once the user confirms, check the name with `list_env_names` and the site's readiness with `get_pod`. A name alone cannot prove a value works. Ask the user to test the feature. If the issue persists, look for relevant errors without displaying sensitive log data.

Public settings embedded at build time may require a fresh build. Confirm before redeploying.
