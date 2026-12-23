---
name: go-live-check
description: Check an InstaPods site before it is shared with customers, clients or the public, connect the user's own domain, and report what is ready and what is not. Use when the user says "connect my domain", "use my own domain", "add a custom domain", "is my site ready", "can I share this", "check my site before I launch", "I'm launching tomorrow", "is it safe to go live", "is my site secure", "back up my site", "save a copy before you change it", or is about to send their link to real people.
---

# Check a site before real people see it

A link that opens is not the same as a site that is ready. Go through what usually goes wrong on launch day and say honestly what needs fixing.

If the user only wants their domain connected, go straight to that section, then offer the rest.

## 1. Look, without changing anything

Call `get_pod`, `list_domains`, `list_backups` and `list_env_names`, and read the main page and the server code with `list_files` and `read_file`.

| Check | Not ready if |
|---|---|
| **It will still be there tomorrow** | It is a temporary site. This comes first: it will be deleted, with its files |
| **It opens** | `readiness` is anything but healthy, or `get_logs` shows errors in normal use |
| **Forms work** | They show a thank-you message but save nothing |
| **No exposed keys** | A secret key is in a page, a script or a public repository |
| **Private pages are private** | A page with customer data or admin tools opens without a login |
| **It can be undone** | There is no completed backup |
| **It has room** | The log shows memory running out |
| **It reads as finished** | Placeholder text, "example" contact details, links that go nowhere, no page title, or no preview text for when the link is shared |

You are reading the code and logs, not running a security audit. Say so if they ask whether it is "secure".

## 2. Report

Give one verdict first: **"Ready to share"** or **"Fix these first"**. Then at most three lists, each item one line:

- **Fix before sharing:** a temporary site, exposed keys, open private pages, forms that lose data.
- **Worth doing:** own domain, a fresh backup, page title and preview text.
- **Fine already:** a short list, so they know it was checked.

Offer to do the fixes in that order, and get a yes for each change. Use add-a-backend for forms, email and keys, and fix-my-site for errors and memory.

## Connect a domain

1. Confirm the user already owns it. InstaPods does not sell domains. Custom domains cost nothing extra on any plan.
2. Ask if the domain is in use today. **If it has a live site or email, warn them:** the new records replace the old site, and email records must be left alone.
3. Call `add_domain` with the name and domain. Ask if people should reach the site at the main address, a subdomain, or both, and add each one they want.
4. Give the DNS records exactly as returned, one field per line, and say where they go at the provider named in the response.
5. When they say it is done, call `check_domain`. Minutes is normal, and it can take up to two days. InstaPods keeps checking by itself, so they do not have to wait in the chat.
6. Say it is live only when the status is active. Then update anything that uses the old address: sign-in providers, payment services, and links in the site.

A temporary site cannot have a domain or a manual backup until the user keeps it.

## 3. On launch day

- Offer `create_backup`, and say that it replaces the earlier manual backup.
- Ask the user to open the site on a phone, on mobile data, and do the main thing a visitor would do.
- Offer an uptime monitor with self-host-app if they want to hear about problems before their customers do. It is a separate paid server, so say so.

Finish with their link and the one thing to watch in the first day.
