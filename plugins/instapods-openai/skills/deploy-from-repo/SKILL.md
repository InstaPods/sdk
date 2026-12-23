---
name: deploy-from-repo
description: Redeploy an existing InstaPods app from its connected Git repository, or check the progress of an earlier build. Use for the latest commit on the connected branch.
---

# Redeploy the connected repository

Use `get_pod` to check that the intended code pod is running. Keep its `pod_id`. Read `get_deployment` for the last known build. If the user only wants a status update, report that result without starting a build.

For a redeployment, verify the repository and intended branch. A prior build alone cannot establish that the connection is still current. If details are missing, ask the user to confirm the connected repository in InstaPods. Never ask for a token or accept a repository URL containing credentials. Stop if the target is missing, the repository differs or authorization is unavailable.

Explain that the deployment can replace the running app and interrupt service. Confirm the pod and repository with the user before calling `deploy_from_repo` once with `name`, the original `pod_id` and `repo`. If the ID changes, stop. Do not substitute a new pod. The tool uses the configured branch. If a build is already underway, check its status before starting another.

Follow the returned deployment with `get_deployment`. Match the deployment ID when available. Distinguish a queued, skipped or failed build from a successful one. If still pending after a follow-up, report progress and how to check later. Summarize failures without secrets. After a successful build, check readiness with `get_pod` before calling the app live.
