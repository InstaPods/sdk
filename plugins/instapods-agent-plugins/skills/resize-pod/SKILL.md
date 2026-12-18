---
name: resize-pod
description: Diagnose resource limits and help with a user-requested change to an InstaPods pod. Use when the user says "my site is slow", "out of memory", "it keeps crashing", "I need more power", "upgrade my plan", "make it cheaper", "downgrade", "lower my bill", or asks which InstaPods plan they need.
---

# Change a pod's plan

The user usually is not a developer. Explain plans as plain trade-offs (price, speed, room for files), one short status line per action. Never change a plan without a clear yes, and never take payment in chat: cards, invoices and receipts are in the InstaPods dashboard.

## 1. Look at the pod

Call `get_pod` (use `list_pods` first if the user did not name it). Note its current plan.

If the user says it is slow or crashing, check the cause first: call `get_logs` with `grep` set to `killed|out of memory|oom|memory`. A bug or a crash loop is not fixed by a bigger plan; use the fix-my-site skill for those and say so honestly.

## 2. Check the requested change

Explain any relevant limits. A downgrade can fail if current disk use exceeds the new quota. Do not promote upgrades or present a price list. Ask the user to check account terms and pricing in their dashboard.

## 3. Confirm before resizing

Identify the pod and the exact target the user chose. Explain that resizing briefly restarts the app and changes recurring charges, prorated on the next invoice. If the target or billing impact is unclear, stop. Wait for explicit confirmation before calling `change_plan` with the pod name and the requested plan slug.

## 4. Verify

Check the returned allocation and `get_pod` readiness. Report an unsuccessful change or a site still restarting accurately. Do not retry a failed change without checking the current state.
