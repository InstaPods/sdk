---
name: send-emails
description: Let an InstaPods site send email, such as sign-up confirmations, password resets, contact-form messages and notifications, optionally from the user's own domain. Use when the user says "my app needs to send emails", "password reset emails aren't working", "set up email", "send a welcome email", "contact form doesn't send", "SMTP", "emails go to spam", or "send from hello@mydomain.com".
---

# Let a site send email

The user usually is not a developer. One short status line per action. Never ask for, print or store an email password: InstaPods creates the sending login itself.

## 1. Check the current state

Find the pod (`list_pods` or `get_pod`), then call `get_pod_email`. It shows whether email is on, whether the plan includes it, this month's allowance and use, and the sending address.

- Email is included on the **Build plan and up**. If the pod is on Launch, explain that and offer to move it to Build with the resize-pod skill, quoting the price from `list_plans`.

## 2. Turn it on

1. Say what will happen: "I'll turn on email for your site and restart it. It will be able to send from <address>."
2. Call `enable_pod_email`.
   - For a known ready-made app, InstaPods fills in the app's own email settings.
   - For the user's own code, it writes `SMTP_HOST`, `SMTP_PORT`, `SMTP_USERNAME`, `SMTP_PASSWORD` and `SMTP_FROM` into the site's settings. Then update the app's mailer to read those names (port 587, STARTTLS) and redeploy the changed file. Do not copy the values into code.
   - If the app already has its own email settings, the default leaves them alone. Ask before passing `replace_smtp: true`.

## 3. Send from the user's own domain (optional)

If they want `hello@theirdomain.com`:

1. `manage_sending_domains` with `action: add` and the domain. It returns DNS records.
2. List the records plainly and tell the user where to add them (their domain provider's DNS page). Wait for them to say done.
3. `manage_sending_domains` with `action: check`. Verification usually takes minutes after the records are live.
4. Once verified, `set_pod_sending_domain` with the domain, and update the app's From address.

## 4. Test

Ask the user to trigger a real email (sign up, reset a password). If it does not arrive, check `get_logs` with `grep` set to `smtp|mail|auth`, and `get_pod_email` for caps or allowance. Extra emails beyond the monthly allowance come from packs in the InstaPods dashboard, never bought in chat.
