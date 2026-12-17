---
name: resize-pod
description: Move an InstaPods pod to a bigger or cheaper plan after explaining the options and prices in plain words. Use when the user says "my site is slow", "out of memory", "it keeps crashing", "I need more power", "upgrade my plan", "make it cheaper", "downgrade", "lower my bill", or asks which InstaPods plan they need.
---

# Change a pod's plan

The user usually is not a developer. Explain plans as plain trade-offs (price, speed, room for files), one short status line per action. Never change a plan without a clear yes, and never take payment in chat: cards, invoices and receipts are in the InstaPods dashboard.

## 1. Look at the pod

Call `get_pod` (use `list_pods` first if the user did not name it). Note its current plan.

If the user says it is slow or crashing, check the cause before selling an upgrade: call `get_logs` with `grep` set to `killed|out of memory|oom|memory`. A bug or a crash loop is not fixed by a bigger plan; use the fix-my-site skill for those and say so honestly.

## 2. Show the options

Call `list_plans`. Quote names and `price_monthly_cents` from the response, never from memory. Explain only the plans that make sense, for example:

"You're on Launch ($3/month, 512 MB memory). Your app ran out of memory. Build is $7/month with 2 GB, four times the room, which should stop the crashes."

For "make it cheaper": offer the next plan down, and say that a downgrade is refused if the site already uses more storage than the smaller plan holds.

## 3. Change it only after a yes

1. Say what will happen: "Your site will restart for a few seconds, and your bill changes to [new price] a month, adjusted on your next invoice."
2. Wait for a clear yes.
3. Call `change_plan` with the pod name and the plan slug.

## 4. Confirm

Call `get_pod` and check `readiness` is healthy. Then: "Done. Your site is on [Plan] now at [new price] a month and is back up at [their link]"

If `change_plan` fails (for example the account needs a card, or the downgrade does not fit), explain the reason in one plain sentence and what the user can do, such as adding a card at the Billing page of the InstaPods dashboard.
