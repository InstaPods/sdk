---
name: check-my-apps
description: Check which existing InstaPods apps are healthy, find a site’s HTTPS link, or review recorded custom domain, certificate and backup status before sharing a site. Use for routine checks such as "What needs attention today?" or "When was my last backup?"
---

# Check existing apps

For a portfolio check, use `list_pods` once. Lead with apps that need attention, then give a count of the rest. Include the site name, URL and the evidence for each warning. An empty list means this team has no visible pods. For a single app, use `get_pod` with the exact name. Ask which app the user means if several match.

Use the readiness state and detail. A running pod can still serve an empty site. Treat stale or unknown readings as unverified. Include the expiration warning for temporary pods. Give the HTTPS link when available. Avoid fetching logs, inventories or configuration for a routine status check.

## Before sharing a site

For a launch check, inspect the selected pod, its domains and its backup history. For a narrower question, check only what the user asked about. Match each response to the same pod ID. Stop if the target changes.

- `list_domains` shows the last recorded DNS and certificate status. Distinguish the built-in URL from custom domains. Report the recorded time when available. No custom domain is required to use the built-in URL. This check cannot verify current DNS propagation.
- `list_backups` shows recent backup metadata. Find the latest completed backup, separate it from later failed or pending attempts, and report its time and size. Flag a zero-byte result. The list may be incomplete if the total exceeds the returned count. A backup record alone cannot prove recovery will work.

Summarize what is ready, what is uncertain and the most useful next check. Avoid claims about checkout, forms, security or recoverability. For a failed or unauthorized read, explain the gap. If the connection asks for renewed access, suggest reconnecting. Never represent missing access as an empty result. This check makes no changes. If the user requires a new backup before an update, pause until they confirm it has been made in InstaPods.
