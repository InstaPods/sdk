---
name: connect-domain
description: Add a custom domain the user controls to an existing InstaPods pod, find the required DNS records, or check whether public DNS points to an attached hostname. Use for website domains, not email sender verification or domain registration.
---

# Connect a custom domain

## Identify the site and hostname

Use `list_pods` if needed to disambiguate the site. Use `get_pod` and `list_domains` for the chosen pod. Match the immutable `pod_id` on each response. Stop if the target is missing, inaccessible or changes. Ask for the exact hostname without a scheme, path, port or wildcard. A root domain and its www subdomain are separate. Never infer permission for both.

For an attached hostname, go straight to the DNS check below. A request to diagnose a problem, explain DNS or check a hostname never authorizes adding it. If the hostname is absent, report that and stop unless the user explicitly wants it connected.

## Add a hostname only on request

1. Confirm that the user controls this hostname and can change its DNS. Require a running permanent pod with a public URL and fewer than five custom domains. Stop on ambiguity, a conflicting assignment, missing access or a busy target. Never suggest detaching someone else's site.
2. Explain that this records a pending domain on the named pod. The user manages DNS. InstaPods checks for the records for two weeks. Once the required records are published, InstaPods can verify ownership, issue a certificate and serve the app publicly without another prompt. Some apps restart then. Removing a domain requires the InstaPods dashboard. Changing an existing route can interrupt another site. Get explicit agreement for that exact hostname, pod and effect.
3. Recheck the same pod and domain list. If unchanged, call `add_domain` once using the exact name, original ID, approved hostname and `confirmed` set to true. After an uncertain result, check the list again. Never retry a write automatically or switch targets.
4. Relay the returned public DNS records exactly, with the type, host and value kept together. Explain which record proves ownership and which directs traffic. If a root domain has an alternative routing record, use it only if the primary route is unsupported. Never publish both. Never invent a record, change the user's DNS, collect sign-in details or advise removing unrelated records. If there is a conflict at the DNS provider, stop for the owner to resolve it.

## Check DNS without making a change

Use `check_domain` only for a hostname already attached to that pod. For a live domain, the server returns only recorded status. Claim a fresh lookup only when `dns_checked` is true. Distinguish what public DNS shows from the stored domain and certificate state. A matching DNS record alone cannot establish that HTTPS works. Report outstanding records, propagation uncertainty and whether automatic verification is still active when known. This lookup cannot trigger activation or retry a certificate. For missing permissions, reconnect if requested. Avoid repeated polling.
