---
name: add-a-backend
description: Turn a page into a real app on InstaPods that saves data, accepts forms, sends email or calls an AI service without exposing its key. Use when the user says "my form doesn't save", "save sign-ups", "waitlist", "contact form doesn't send", "add a database", "add login", "my app needs a database", "set up email", "send a welcome email", "password reset emails aren't working", "emails go to spam", "send from my own domain", "add my OpenAI key", "add my API key", "connect Supabase", "set my Stripe key", "keep my API key secret", or "my key is exposed", or when a site they built looks finished but forgets everything on refresh.
---

# Make a site save data, send email and keep its keys safe

Something built in a chat often looks finished while its forms go nowhere and its data disappears on refresh. This skill adds the missing half: code that runs on the server. The user usually is not a developer, so explain it as "the part visitors can't see".

## 1. Work out what it really needs

Read the code first. Look for forms that only show a thank-you message, data kept only in the browser, and secret keys written into the page. Tell the user what you found, then choose the smallest thing that does the job:

| They need | Smallest thing that works | Plan |
|---|---|---|
| A waitlist, contact form, comments, a small list | A small app that saves to a database file (SQLite) on its own server | Launch |
| Accounts, orders, several people writing at once, reports | A managed PostgreSQL or MySQL database | Build or higher |
| Email: confirmations, password resets, notifications | InstaPods email sending | Build or higher |
| An AI feature, payments, any service with a secret key | A small server route that makes the call | Launch |

Do not sell a database to someone with a ten-line form. InstaPods offers PostgreSQL, MySQL and Redis, not MongoDB.

If they already use Supabase or a similar service, keep it. Do not add a second database.

## 2. Plan the server

**A plain website cannot become an app on the same server.** The type is fixed when the server is created. If the site is a plain one today:

1. Build the new version as a small Node.js or Python app that also serves the existing pages.
2. Deploy it under a new name with the deploy-app skill, with the price agreed.
3. Test it, then move the domain: `remove_domain` on the old one, then `add_domain` on the new one. A domain belongs to one site at a time, so warn that it is briefly offline.
4. Remove the old site only if the user asks. Until then both are billed, so say so.

If it is already an app, change it in place, and offer `create_backup` first.

## 3. Write the server part

- **Check everything on the server.** Required fields, sensible lengths, a valid email. Checks in the page can be skipped by anyone.
- **Stop junk.** Limit how often one visitor can submit, and add a hidden field that only bots fill in.
- **Keep a database file outside the app folder**, in a data folder in the server's home folder, so a new version of the app never replaces it. Backups include it.
- **Never show saved data on a public page.** If the owner wants to see the sign-ups, put that page behind a login.
- **Passwords** are stored hashed with a well-known library, never as text.

## 4. Add what it needs

**Database:** `add_database`, then `list_databases` until it is running. The app reads the connection from the setting named in the response. Nobody needs to see or type the password.

**Email:** `get_pod_email`, then `enable_pod_email`. Point the app's mailer at the settings named in the response. To send from their own domain: `manage_sending_domains` to add it, the user creates the DNS records it returns, check it, then `set_pod_sending_domain`.

**Secret keys:** a key in the page can be copied by every visitor.

1. Move the call to a server route, and have the page call that route.
2. Limit how often it can be used. An open AI route can run up a bill for the owner.
3. The user adds the key in the pod's **Environment** tab in the InstaPods dashboard. Do not take it in chat, even if they offer. If they paste one, do not use or repeat it.
4. Confirm the name with `list_env_names`.
5. **If the key was ever in a public page or repository, removing it is not enough.** Tell them to cancel it at the provider and create a new one.

A temporary site cannot have a database, email or secret settings until the user keeps it.

## 5. Prove it works

1. Send a real test entry through the live site.
2. Restart the site with `manage_pod` and confirm the entry is still there. This is the test that matters.
3. For email, ask the user to check their inbox and their spam folder.
4. Remove the test entry.

Then: "Your form now saves every sign-up on your own server. I tested it, restarted the site, and the entry was still there."
