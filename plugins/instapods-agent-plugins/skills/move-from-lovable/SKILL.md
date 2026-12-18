---
name: move-from-lovable
description: Move an app built in Lovable, Bolt, Replit or v0 to the user's own InstaPods server with a live link and their own domain. Also use to deploy a GitHub repository. Use when the user says "move my Lovable app", "host my Lovable app myself", "leave Lovable", "deploy my Bolt app", "move off Replit", "export from Lovable", "Lovable is too expensive", or wants to own the code and hosting of an app made in an AI app builder.
---

# Move an app off an AI app builder

## 1. Locate the exported code

Ask which builder the user used and whether they have exported the source to GitHub. Get the repository URL, intended branch and project folder. Never ask for tokens. If a private repository needs authorization, have the user connect GitHub in InstaPods.

Explain that this moves the code and hosting. External databases, authentication services and data stay with their providers. Check what the app still needs before switching traffic.

## 2. Confirm the target

Use `list_pods` to check the proposed name. A new pod can incur monthly charges and requires an eligible account. An existing pod must already be connected to the same repository. Explain that later pushes to the connected branch redeploy automatically. Confirm the target, branch, recurring costs and any changes to an existing site before proceeding.

## 3. Deploy from GitHub

Call `deploy_from_repo` with `name` and `repo`. Include `branch` and `subdirectory` when needed. Follow the build with `get_deployment` for that pod. While it is in progress, check again after 30 to 60 seconds. If it fails, explain the error and diagnosis without revealing sensitive data.

For a small project supplied as text files, use the deploy-app skill instead.

## 4. Check the app

1. Check `get_pod` and its readiness details before sharing the HTTPS link. Use `get_logs` to diagnose failures.
2. Check required setting names with `list_env_names`. For missing values, follow the secure-api-keys skill. Public build-time settings may require a new build. Confirm before redeploying.
3. If people sign in, remind the user to update allowed redirect URLs at their sign-in provider and test the flow.
4. If the user wants a custom domain, follow the domain steps in deploy-app. Keep the original site available until the new address and key workflows are verified.
