---
name: restart-pod
description: Restart an existing running InstaPods pod when the user explicitly asks to restart or reboot it. A restart interrupts all services on that pod. Use fix-my-site for diagnosis or errors without a restart request.
---

# Restart a running pod

1. Use `list_pods` to resolve an unclear name. Check the intended pod with `get_pod`. Keep the exact name and permanent `pod_id`. Stop for missing, replaced, ambiguous, temporary or non-running targets. Do not use a restart to start a stopped pod, install dependencies or fix an entitlement issue.
2. If a deployment, backup or installation is underway, wait for it to finish. If the user asks for a backup first, pause until a completed, nonempty backup of this pod is verified. A request for diagnostics or a deployment alone never authorizes a restart.
3. Explain that the entire pod will stop and start, interrupting all services, including databases. In-flight requests can fail, and sessions, unfinished jobs or recent in-memory writes can be lost. Name the pod and get explicit approval for that interruption. If the user requests only a single process restart, explain the scope and stop.
4. Recheck the same target and running state. Use `restart_pod` once with the approved name, original ID and `confirmed` set to true. Each new call requires fresh user approval. Stop on a refusal, missing permission or changed target. If the result is uncertain or the pod may have stopped, report that risk and check status. Never repeat the operation automatically.
5. After a successful restart, wait about a minute and check the same pod with `get_pod`. A running status alone cannot establish that the app has recovered. Report the URL, fresh readiness and any remaining uncertainty. Distinguish a restart that was refused from one that may have interrupted service.
