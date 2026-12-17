---
name: undo-changes
description: Undo a bad change on an InstaPods site by restoring a backup, or take a backup before a risky change. Use when the user says "undo that", "undo the last change", "roll back my site", "go back to yesterday's version", "restore my site", "I broke it, put it back", "I deleted something by mistake", "back up my site", or "save a copy before you change it".
---

# Undo changes with backups

The user usually is not a developer. Backups are snapshots of the site's files and its database. Restoring one replaces everything with that snapshot. One short status line per action.

## Take a backup before risky work

Before a big change (a redesign, a database change, deleting files), offer: "Want me to save a backup first, so we can undo it if needed?" Then call `create_backup` with a short `note` such as "before redesign". It runs in the background, usually under a minute: call `list_backups` to see it finish.

If it is refused because the plan's backup slots are full, say so plainly: the user can delete an old backup or move to a bigger plan (resize-pod skill) in the InstaPods dashboard.

## Undo a change

1. Find the pod (`list_pods` or `get_pod`).
2. If the problem is small and recent, a direct fix may lose less (the fix-my-site skill). Offer that first when it is obvious.
3. Call `list_backups`. Show the user the completed ones in plain words, newest first: "Today 14:02 (automatic)", "Yesterday 09:30 (before redesign)".
4. Agree which one. Then say exactly what is lost: "Restoring yesterday 09:30 puts your site back to how it was then. Anything changed since, including new sign-ups or orders saved in the database, will be gone. OK?"
5. Wait for a clear yes, then call `restore_backup` with the `backup_id`.
6. Tell the user: "Restoring... your site restarts when it is done."

## Check it worked

Call `list_backups` until the backup shows completed again, then `get_pod` until `readiness` is healthy. Then: "Your site is back to yesterday 09:30. Open [their link] and check it looks right."

Never restore without a clear yes, and never restore a backup that is not completed.
