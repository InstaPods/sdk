---
name: back-up-app
description: Make a manual backup of an existing InstaPods app when the user asks to back up a site, including before a deployment. Use check-my-apps for history or status alone. Restoration and downloading backup contents are outside this connection.
---

# Create a manual backup

1. Identify an ambiguous target with `list_pods`. Use `get_pod` to check the selected app. Keep its exact name, creation time and immutable `pod_id`. Require a running pod. Stop on an ineligible, temporary, inaccessible, suspended or changed target.
2. Check `list_backups` for the same ID. Treat imported, scheduled and manual backups separately. Check timestamps and warnings for backups inherited from an earlier pod of the same name. The list can be truncated. A missing manual row does not prove there is no earlier backup. Stop if you cannot verify the target or a backup is underway.
3. Explain that some ready-made apps briefly stop while files and databases are copied. A completed manual backup can permanently delete earlier manual backups, including older ones the user may want to keep. Report their dates and sizes when known. Scheduled backups are separate. Ask for approval for the named pod and the replacement risk. If the user needs to preserve earlier manual backups, stop. Listing history alone never authorizes a new backup.
4. After approval, recheck the target and history. Reconfirm if either changed. Call `create_backup` once with the exact name, original ID and `confirmed` set to true. Omit the replacement flag by default. Set `replace_manual_backups` to true only after the user explicitly agrees to permanent deletion of earlier manual backups. If the server refuses because it found additional backups, explain the count and ask for fresh approval before a new call. Never retry an uncertain operation automatically.
5. Follow the request with `list_backups`. Match the manual trigger, exact `created_at` time returned by the request and same pod ID. A queued job, an unrelated earlier backup, a zero-byte archive or an ambiguous result cannot establish that the app is protected. Report the observed time, status, size and any warnings. Do not promise recovery.

Do not proceed to a requested deployment or restart after a failed, pending, empty or uncertain backup. Once verified, get separate confirmation for the next action.
