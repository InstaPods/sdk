---
name: deploy-from-repo
description: Redeploy an existing InstaPods app from its connected Git repository, or check the progress of an earlier build. Use for the latest commit on the connected branch.
---

# Redeploy the connected repository

Check the exact target with `get_pod`. Read `get_deployment` for the current repository, configured branch and last known build. If the user only wants a status update, report that result without starting a build.

For a redeployment, verify the code pod is running and the `pod_id` matches across both results. Compare the connected repository and configured branch with the request. Stop if the connection is missing, the target changed or the requested branch differs. Never ask for a token or accept a repository URL containing credentials. If access is unavailable, stop.

Explain that the deployment can replace the running app and interrupt service. Confirm the pod, repository and branch with the user before calling `deploy_from_repo` once with `name`, the original `pod_id` and `repo`. If the ID changes, stop. Do not substitute a new pod. The tool uses the configured branch. If a build is already underway, check its status before starting another.

Follow the returned deployment with `get_deployment`. Match the deployment ID when available. Distinguish a queued, skipped or failed build from a successful one. When the build is running, check again after 30 to 60 seconds. If still pending, report progress and how to check later. Summarize failures without secrets. After a successful build, check readiness with `get_pod` before calling the app live.
