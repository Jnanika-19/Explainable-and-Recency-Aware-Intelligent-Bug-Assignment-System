# JDT Bugzilla Live API Probe Report

**Probe date:** 2026-11-28
**Scope:** One read-only, one-record JDT Bugzilla REST API probe
**Collection strategy:** Historical JDT Zenodo dataset remains the primary
training source; existing Eclipse Git datasets are preserved and reused where
relevant; Bugzilla REST is optional for a live demonstration only. No
Platform/PDE bulk datasets were collected.

## Result

The public Eclipse Bugzilla REST endpoint did not return usable API data. The
single request returned an HTML temporary-shutdown page with HTTP 200 rather
than a JSON response. No bug record was retrieved.

## Request

One GET request was made to:

```text
https://bugs.eclipse.org/bugs/rest/bug?product=JDT&limit=1&order=creation_time%20DESC&include_fields=id,summary,description,product,component,creation_time,status
```

The query limits the response to one newest-created bug for product `JDT` and
requests only the required fields: ID, summary, description, product,
component, creation timestamp, and current status. No pagination, retries,
additional endpoint requests, or bulk downloads were performed.

## Response validation

| Check | Result |
|---|---|
| HTTP response status | `200` |
| Content type | `text/html` |
| Response body length | 7,949 characters |
| JSON validity | Failed |
| JSON parser error | `Invalid JSON primitive: .` |
| Body type | HTML document; its metadata identifies the page as “Temporary shutdown.” |
| Bug count / required fields | Not available; the response was not a REST JSON payload |
| JDT product membership | Could not be verified from a bug record |
| Suitable as live prediction input | No; no bug report or required fields were returned |

The start of the response body was:

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8"> <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="Temporary shutdown.">
```

## Project evidence inspected

- `research/dataset_documentation/bugzilla_retry_results.md` records four
  earlier Platform/PDE probes, each returning HTTP 200 with temporary-shutdown
  HTML rather than REST JSON.
- `research/dataset_documentation/eclipse_project_source_probe.md` documents
  those endpoint results and their collection gate.
- `research/dataset_documentation/eclipse_git_completion_and_bugzilla_collection_plan.md`
  records the prior collection scope and the decision not to begin bulk
  Platform/PDE collection until endpoints return usable JSON.
- `scripts/match_git_bugzilla_identities.py` and
  `scripts/audit_bugzilla_user_ids.py` are offline identity/data audit scripts;
  no existing live REST API client was identified in the inspected paths.

## Outcome and boundaries

The optional live Bugzilla integration is blocked by the endpoint response.
No bug ID, summary, description, component, creation timestamp, or status could
be retrieved or validated. No prediction-input suitability can be established.

No datasets, model code, model configuration, or prior reports were changed.
No credentials were used or exposed. No additional requests or collection are
being attempted; stop here pending explicit approval.
