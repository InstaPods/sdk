---
name: deploy-app
description: Update an existing InstaPods website or app from supplied text files. Use for file uploads and static site changes. For a connected Git repository use deploy-from-repo.
---

# Update an existing site from files

1. Check the exact pod with `get_pod`. If the name is unclear, use `list_pods` to identify the user's intended target. Stop on a missing, inaccessible, incompatible or ambiguous target. Only a running code pod can accept files. Keep the returned `pod_id` for this operation.
2. Check the runtime and tool upload limits. Each file requires a relative `path` and complete text `content`. Exclude environment files such as `.env`. Keep credentials and private settings out of the upload. Never request them in chat. Ask for missing project files instead of inventing replacements. For a static site, include the intended `index.html`.
3. Name the pod and paths to be overwritten. Explain that deployment can interrupt service. Obtain confirmation before writing. If the target or files change, confirm the revised operation.
4. Call `deploy_pod` once with the confirmed `name`, the original `pod_id` and the approved `files`. If the ID no longer matches, stop. A new pod with the same name needs a separate confirmation. If the result is uncertain, inspect the pod before considering a retry. Never try a different name or create a replacement.
5. Report any warnings. Inspect `public` and `reason` before claiming the site is serving visitors. Use `get_pod` to check readiness. Return the HTTPS URL when provided and distinguish an accepted upload from a site serving traffic. For a temporary pod, include its expiration and risk of data loss.
