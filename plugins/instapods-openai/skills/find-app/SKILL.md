---
name: find-app
description: Find self-hosted apps in the InstaPods catalog by name or purpose. Check supported runtimes for a code project or which regions InstaPods serves. Use for discovery and compatibility questions without changing a site.
---

# Find a self-hosted app or runtime

Start with the user's question. A request for information never authorizes deployment. For a general explanation that does not depend on InstaPods, answer without using the connection.

## Find an app

Call `list_apps` with a short name or purpose, such as FreeScout, help desk or uptime. Use at most 100 characters. Leave the query out only for a full catalog request. For a named app, search its name alone. A phrase like “Vaultwarden hosting” can miss the app. For website monitoring, try “uptime”. For an empty response, try one relevant word before concluding that no match was found. Distinguish related category suggestions from an exact match.

Answer with the most relevant names and what they do. Describe functional fit without promising equivalent features. A catalog result does not mean the app is installed or can be installed here. For the user's existing sites, use `list_pods` only if they ask. If they want a new site, explain that initial setup happens in InstaPods.

## Check a code project

Use `list_presets` to explain which project files identify each runtime. For a named existing pod, use `get_pod` to compare its runtime with the project. Treat file upload compatibility and Git deployment as separate questions. A runtime match alone cannot establish that dependencies, resources and settings are ready. Do not request credentials or file contents for a compatibility question.

## Check hosting regions

Use `list_regions` to report the broad service areas returned. Do not infer a pod's location, available capacity, residency guarantees or a migration option. An empty result differs from a failed lookup. For missing authorization, explain how to reconnect.
