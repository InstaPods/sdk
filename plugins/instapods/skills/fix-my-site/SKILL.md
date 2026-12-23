---
name: fix-my-site
description: Find out why an InstaPods site or app is down, slow, broken or showing errors, then fix it, undo the change that broke it, or move it to a plan that fits. Use when the user says "my site is down", "my site is broken", "it stopped working", "it's not loading", "502", "503", "bad gateway", "500 error", "blank page", "it broke after a change", "undo that", "undo the last change", "roll back my site", "restore my site", "go back to yesterday's version", "I deleted something by mistake", "my site is slow", "out of memory", "it keeps crashing", "I need more power", "upgrade my plan", "downgrade", "make it cheaper", "lower my bill", or asks why their link is not working.
---

# Fix a site that is down, slow or broken

The user is often stressed and usually not a developer. Say what is wrong in one plain sentence, and give one short status line per action.

Reading is always safe. Ask before changing anything, and always before restoring a backup or changing a plan. Never delete a pod while fixing it.

## 1. See what visitors see

Call `get_pod` (`list_pods` first if you do not know which one). Read `readiness`, not `status`: a server can be running while visitors see nothing. `readiness.detail` says why.

- **Stopped:** offer to start it with `manage_pod`.
- **Empty:** the server answers but has no page. Usually `index.html` is missing or has the wrong name.
- **Healthy, but the user says it is broken:** believe the user. The check only proves that something answers.
- **An expired temporary site:** its files are gone. Say so, and offer to deploy again.

## 2. Find the cause before choosing a fix

1. Call `get_logs` with `grep` set to `error|fatal|exception|killed|refused|cannot`, then read the last 100 lines.
2. Read the files the error names.
3. Ask one question: **what changed just before it broke?**

| What you find | Cause | Go to |
|---|---|---|
| 502, and the log shows a crash | A mistake in the code, or something missing | Repair |
| 502, and the log looks normal | The app listens only inside the server, or on a fixed port | Repair |
| It worked until a recent change | That change | Repair if you can see the mistake, otherwise Undo |
| Files or data deleted by mistake | | Undo |
| "Killed" or out of memory, again and again | The plan is too small, or the app leaks memory | Resize |
| Slow, with no errors | Often one slow page or a very large image, not the plan | Repair first, Resize only if memory is really short |
| A setting is missing | The app expects a key it does not have | The user adds it in the pod's **Environment** tab in the InstaPods dashboard, never in chat |

## Repair

Say the fix in one sentence and get a yes. Change the file with `write_file`, then use `manage_pod` with `reload` if the project's libraries changed, or `restart` if not. If the site deploys from GitHub, make the fix in the repository too, or the next push brings the problem back.

## Undo

A small repair loses less than a restore, so offer that first when the mistake is clear.

1. Call `list_backups` and offer the completed ones in plain words: "Today 14:02 (automatic)".
2. Say exactly what will be lost: "This puts your site back to how it was at 14:02. Anything saved since then, including sign-ups and orders, will be gone. OK?"
3. After a clear yes, call `restore_backup`, then follow it with `list_backups`.

**Do not take a new manual backup just before restoring one.** A site keeps a single manual backup, and a new one replaces it. Before any other risky change, offer `create_backup`, and mention that it replaces the earlier manual one.

## Resize

A bigger plan does not fix a bug. Only offer it when the log shows memory running out in normal use.

1. Call `list_plans` and compare the current plan with the next one up, with prices from the response.
2. Say what happens: a short restart, and the bill changes from the next invoice. Get a clear yes, then call `change_plan`.
3. For "make it cheaper", offer the next plan down. It is refused if the site already uses more storage than that plan holds. Databases and email need Build or higher, so check for them first.

## Prove it is fixed

1. `get_pod` shows healthy, and the error is gone from `get_logs`.
2. Ask the user to look: "Fixed: [one-line cause]. Open [their link] and tell me if you see your page."
3. Say how to stop it happening again, if there is a way.

After two failed attempts, stop guessing. Say what you know and what you tried, offer a restore, and point them to InstaPods support in the dashboard.
