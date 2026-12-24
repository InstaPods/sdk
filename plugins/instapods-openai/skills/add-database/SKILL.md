---
name: add-database
description: Add managed PostgreSQL, MySQL or Redis to an eligible existing InstaPods code project when explicitly requested. Use fix-my-site for database status or connection problems alone.
---

# Add a managed database

1. Identify the exact pod with `list_pods` if needed and verify it with `get_pod`. Keep the name and original `pod_id`. Require a running, permanent code project. Stop for a ready-made app, an ambiguous or changed target, a busy pod or missing access. Ask which engine the user needs if unclear. Never substitute a different engine.
2. Check `list_databases` on the same pod. Report an existing or pending service instead of adding another. Check `list_env_names` for DATABASE_URL for PostgreSQL or MySQL, or REDIS_URL for Redis. Stop on a conflict. Omitted names can make this check inconclusive. Never request or display connection strings, passwords or variable values.
3. Explain that installation uses the pod's disk and memory. Adding the connection setting restarts the app. Requests can fail and work held only in memory can be lost. It does not migrate data or configure the app's schema. Removal is outside this connection. Get explicit confirmation for the named pod, engine, restart and risk of loss.
4. Verify the same running target again. Call `add_database` once with its exact name, original ID, confirmed engine and `confirmed` set to true. Respect any refusal. Never overwrite an existing setting, offer an upgrade, retry automatically or change the target.
5. Report pending work as pending. Wait before deploying, restarting or backing up while installation is underway. Follow the same engine with `list_databases`. If it is running, inspect the expected variable name and recheck app readiness with `get_pod`. A running service and a visible name cannot prove the app is using the new database. Flag missing, stale or uncertain results. Stop after an error or uncertain outcome and explain what remains to verify.
