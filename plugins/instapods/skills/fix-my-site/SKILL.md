---
name: fix-my-site
description: Find out why an InstaPods site or app is down, erroring or not loading, fix it, and confirm it is back. Use when the user says "my site is down", "my site is broken", "it's not loading", "502", "503", "500 error", "bad gateway", "error", "blank page", "it broke after a change", "it stopped working", or asks why their InstaPods link is not working.
---

# Fix a site that is down or broken

The user usually is not a developer. Explain in plain words, one short status line per action ("Looking at your site...", "Reading the error log..."). Say what was wrong in one sentence a non-coder understands.

Reading is always safe. Ask before changing anything beyond the fix you proposed, and always ask before running a shell command, restoring a backup or deleting anything.

## 1. Find the site

- If the user named it, call `get_pod` with that name.
- If not, call `list_pods` and pick the one that matches what they described. If more than one could match, ask which.

Read `readiness`, not just `status`. `status: running` only means the server is on. `readiness.state` says whether visitors can see the site, and `readiness.detail` says why not.

- Stopped: offer to start it with `manage_pod` action `start`.
- `empty`: the server answers but has no page to show, usually because `index.html` is missing or misnamed at the top level, or only the starter page is there. `readiness.detail` names the cause. Go to the files (step 3).
- `healthy` but the user says it is broken: believe the user. Readiness only checks that the server answers, not that it shows the right page (a missing `index.html` still reads healthy). Go on to the logs and files.
- If a free trial pod expired, it cannot be fixed here: say so and point to InstaPods.

## 2. Read the logs

Call `get_logs` with `grep` set to `error|fatal|exception|traceback|cannot|refused|killed` to find the error even if it happened a while ago. Then read the last lines without `grep` (`lines` 100) to see what the app does now.

Tell the user: "Found it: [plain one-line cause]." or "The logs are clean, checking your files next."

## 3. Look at the files

Call `list_files` (the app folder) and `read_file` on the files the error points at, plus the entry file (`index.html`, `package.json`, `server.js`, `app.py`, `index.php`).

## 4. Common causes

| What the user sees | Usual cause | Fix |
|---|---|---|
| 502 Bad Gateway | The app listens on `127.0.0.1` or a hard-coded port | Make it listen on `0.0.0.0` and read the port from `PORT` |
| 502, logs show a crash | A missing dependency, a typo, or a missing setting | Add the dependency to `package.json` / `requirements.txt`, fix the code, or ask the user to add the setting in the dashboard Environment tab |
| 403 Forbidden, or the InstaPods placeholder page | `index.html` is missing or misnamed at the top level (for example `index.htm`), or files are outside the app folder | Write the files to the app folder (relative paths) |
| "Killed" or out of memory in the logs | The app needs more memory than its plan | Hand over to the resize-pod skill |
| Broke right after a change | The last edit | Read the changed file and fix it, or offer a backup restore (step 6) |

A missing setting (API key, database URL): use `list_env_names` to see which names exist. Never ask for the value in the conversation. Ask the user to add it in their pod's Environment tab in the InstaPods dashboard, or, if they give you the value themselves, set it with `set_env` and do not repeat it.

## 5. Fix, restart, check

1. Say the fix in one sentence: "Your app was only listening inside the server, so I'll change one line in server.js so visitors can reach it. OK?"
2. After a yes, call `write_file` with the corrected file.
3. Call `manage_pod` with action `reload` if dependencies changed, otherwise `restart`.
4. Call `get_pod` and check `readiness`, call `get_logs` again to confirm the error is gone, and call `list_files` to confirm the entry file is where it should be.
5. Readiness alone does not prove the page shows up, so end by asking the user to check: "Fixed: [one-line cause]. Open [their link] and tell me if you see your page."

If it is still broken, repeat from step 2 with what you learned. After two failed attempts, explain where things stand and suggest contacting InstaPods support from the dashboard.

## 6. Bigger tools: ask first

- `exec_command` runs a shell command on the user's server. Explain what the command does and why, and get a yes first. Check `exit_code`: anything other than 0 means it failed.
- `list_backups` is safe. `restore_backup` replaces the site's current files and database with the backup: say exactly what will be lost (anything changed since that backup) and get a clear yes.
- Never call `delete_pod` while fixing a site.
