---
name: move-from-lovable
description: Move an app built in Lovable, Bolt, Replit, v0 or Base44 to the user's own InstaPods server with a live link and their own domain. Use when the user says "move my Lovable app", "host my Lovable app myself", "leave Lovable", "deploy my Bolt app", "move off Replit", "export from Lovable", "Lovable is too expensive", or wants to own the code and hosting of an app made in an AI app builder.
---

# Move an app off an AI app builder

The user usually is not a developer. Explain plainly: the code moves, they keep their link working on their own server, and the price is flat. One short status line per action.

## 1. Find out what they have

Ask which builder, and whether the project is connected to GitHub.

- **Lovable:** in Lovable, open Project settings, then Git, then GitHub, and click Connect. It works on every plan, including Free, and keeps sending changes to GitHub.
- **Bolt, v0, Replit, Base44:** connect or export the project to a GitHub repo.

Say what does not move: if the app uses Lovable's built-in backend or Supabase, the database stays there and the app keeps using it. Only the code and hosting move.

## 2. Price

Call `list_plans`. Most of these apps run on Launch ($3/month); one with a database in the same server needs Build. Quote prices from the response and get a clear yes.

## 3. Deploy

**From GitHub (recommended, needed for most builder apps):** deploying a repo is done in the dashboard, not from this chat. Send the user to https://app.instapods.com/dashboard/pods/create, tell them to choose **GitHub repo**, connect GitHub and pick the repo. They should leave the build and start commands empty: InstaPods detects Lovable and Vite apps and picks them. Every later change in the builder deploys by itself.

**Small project already in this workspace:** if the files are here, there are at most 50 text files and 2 MiB, and there is no build step, use the deploy-app skill instead.

## 4. Finish from here

Once the pod exists, help from the chat:

1. Find it with `list_pods`, and check `get_pod` `readiness`.
2. **Settings:** the app needs the values it used in the builder. For Lovable with Supabase: `VITE_SUPABASE_URL` and `VITE_SUPABASE_PUBLISHABLE_KEY`, and for newer apps also `SUPABASE_URL` and `SUPABASE_PUBLISHABLE_KEY`. Check with `list_env_names`, and set missing ones with the secure-api-keys skill. Names starting with `VITE_` are built into the pages, so after changing one the user clicks **Deploy now** in the pod's Git tab.
3. **Sign-in:** if people log in, tell the user to add the new link to their sign-in provider's allowed redirect URLs (in Supabase: Authentication, then URL configuration).
4. If pages are blank or show errors, use `get_logs` and the fix-my-site skill.

Then: "Your app is live on your own server: https://... Changes you make in Lovable will keep deploying here."
