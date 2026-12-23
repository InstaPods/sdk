---
name: move-from-lovable
description: Move an app built in Lovable, Bolt, Replit, v0 or Base44 to the user's own InstaPods server with a live link and their own domain, without breaking the old one. Use when the user says "move my Lovable app", "host my Lovable app myself", "leave Lovable", "deploy my Bolt app", "move off Replit", "export from Lovable", "Lovable is too expensive", or wants to own the code and hosting of an app made in an AI app builder.
---

# Move an app off an AI app builder

The user usually is not a developer. The aim is a move nobody notices: the new site works fully before the old one is touched. One short status line per action.

## 1. Find out what will move and what will not

Ask which builder, and what the app does for its visitors: log in, save data, take payments, send email. Then set expectations before any work:

| Part | What happens |
|---|---|
| Pages and code | Move to their own server |
| Database and logins on Supabase or a builder's own backend | Stay where they are. The moved app keeps using them, and any bill for them continues |
| Features that only run inside the builder | Need replacing. Say which ones you find in the code |

If they want to leave the builder's backend completely, say honestly that it is a second project, and finish this move first.

## 2. Get the code into GitHub

- **Lovable:** Project settings, then GitHub, then Connect. It works on every plan and keeps sending changes.
- **Bolt, v0, Replit, Base44:** connect or export the project to a GitHub repository.

Ask for the repository address and branch.

## 3. Agree the price

Call `list_plans` and quote from the response. Most of these apps run on Launch. A project that is heavy to build, or wants a database on the same server, needs Build. A card is needed on the account first. Get a clear yes.

## 4. Deploy

1. Check the name is free with `list_pods`.
2. Call `deploy_from_repo` with the name, repository and branch. InstaPods works out how to build it.
3. Follow it with `get_deployment` every 30 to 60 seconds. If it fails, read the error and diagnosis and explain it in one sentence.

A private repository needs GitHub connected to InstaPods first. The error says where.

## 5. Give it the settings it had in the builder

This is the usual reason a moved app shows a blank page.

1. Read the code with `read_file` to find the setting names the app expects.
2. Compare them with `list_env_names`.
3. List the missing names for the user, and where each value is found (for Supabase, its project settings). They add them in the pod's **Environment** tab in the InstaPods dashboard. Do not take the values in chat.
4. Settings used by the pages themselves are baked in when the app is built, so deploy again after adding them.

## 6. Test the new site before switching

Ask the user to open the new link and do the three things their visitors do most. Check these yourself:

- **Logins:** the new address must be on the allowed list of the sign-in provider, or people are sent back to the old site.
- **Payments and other services** that call the app back need the new address too.
- **Errors:** read `get_logs`.

## 7. Switch over

Only when that works:

1. Connect their domain (the domain steps in go-live-check).
2. Keep the old project until the domain has worked on the new site for a few days.

Then: "Your app is live on your own server: [their link]. Keep building in Lovable if you like." Add that changes sent to GitHub update this site by themselves only if the deploy response said so.
