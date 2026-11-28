# Eclipse Git Completion and Bugzilla Collection Plan

**Audit date:** 2026-11-23
**Scope:** Read-only verification of existing Eclipse Git collection evidence and
planning for an approved Eclipse Platform/PDE Bugzilla collection
**GitHub issues, live Bugzilla, Git history, and raw JDT data:** Not collected or scanned

## 1. Executive Summary

The Eclipse Git collection is complete **within the documented five-repository
collection scope**. Existing evidence covers 183,742 repository-scoped commits
and 2,215,515 changed-file records across JDT Core, Platform, SWT, UI, and PDE.
The JDT and four other repositories are partial clones (`blob:none`) with
full-history commitment for fetched advertised refs. These Git artifacts
support repository-author inventory and code contribution/recency evidence;
they do not provide Bugzilla assignment, workload, bug text, or duplicate
labels.

Platform/PDE Bugzilla collection is **not currently feasible** with the
available access evidence. The previously documented four bounded probes all
returned HTTP 200 temporary-shutdown HTML rather than REST JSON. They did not
establish product/component metadata, bug schemas, history availability,
permissions, or terms.

No collection should begin until an official or approved alternate source
returns usable REST JSON or archive access, the source terms and privacy
constraints are accepted, and the Platform/PDE component-to-repository mapping
is reviewed.

## 2. Eclipse Git Collection Completion Audit

### 2.1 Processed repositories

| Repository | Git commits reachable from local refs | Changed-file records | Repository-scoped author keys | Collection status |
|---|---:|---:|---:|---|
| `eclipse.jdt.core` | 32,484 | 312,493 | 254 | Existing partial clone processed; JDT-only existing outputs preserved |
| `eclipse.platform` | 46,304 | 392,472 | 3,944 | Collected and validated |
| `eclipse.platform.swt` | 35,391 | 326,899 | 291 | Collected and validated |
| `eclipse.platform.ui` | 48,171 | 884,467 | 836 | Collected and validated |
| `eclipse.pde` | 21,392 | 299,184 | 2,007 | Collected and validated |
| **Repository-scoped total** | **183,742** | **2,215,515** | **7,332** | **Complete within the documented scope** |

These totals are repository-scoped and must not be treated as
identity-deduplicated developer totals.

The JDT existing combined extraction differs from the older JDT-only
changed-file table: the combined run explicitly processes first-parent merge
differences and includes 312,493 JDT file rows versus 279,322 in the older
table. The older JDT table was not modified.

### 2.2 Clone and history scope

The Platform, SWT, UI, and PDE clones are documented as:

- non-shallow
- full-history clones for fetched advertised refs
- `--filter=blob:none`
- `--no-checkout`
- without recursive submodule initialization
- validated with `GIT_NO_LAZY_FETCH=1`

They are **partial clones**, not complete blob-bearing source checkouts. A
future content checkout or file-content operation may trigger lazy blob
fetches.

The existing JDT clone is also partial, with `blob:none` filtering and a
checkout containing deleted tracked paths. It was not recollected or modified.

The collection does not prove:

- hidden or unreachable server refs
- server-side deleted objects
- complete source checkout availability
- that all refs or tags are upstream-authoritative
- complete Bugzilla or GitHub issue coverage

### 2.3 Extraction validation

The combined extraction report documents:

- commit-key uniqueness by `(repository, commit_id)`
- zero commit-file rows without a corresponding commit
- zero author keys missing from the roster
- zero invalid candidate references
- no required commit/file/roster fields missing
- optional blank author email and subject values preserved
- connectivity-only `fsck` success with no missing objects for the
  intentionally omitted promisor blobs

Merge commits use first-parent changed-path diffs. Rename detection is
disabled, so renames are represented as delete/add evidence.

## 3. Existing Collection Outputs and Coverage

### 3.1 Combined Eclipse Git outputs

`dataset/processed/cold_start/eclipse_all_repositories/` contains:

- `eclipse_git_commits.csv`
- `eclipse_git_commit_files.csv`
- `eclipse_git_developer_roster.csv`
- `eclipse_git_identity_review.csv`
- `eclipse_git_identity_candidates.csv`
- `eclipse_git_extraction_report.md`

The extraction is 183,742 commit rows, 2,215,515 changed-file rows,
7,332 developer-roster rows, 7,332 identity-review rows, and
14,037 raw candidate evidence rows.

### 3.2 Identity-review outputs

The identity-review subdirectory contains separate manual-review artifacts,
including contributor cohorts, exact-email candidates,
normalized-name candidates, and conflict queues.

Documented review inventory:

- 12,715 unique unresolved cross-repository pairs
- 1,353 exact-email pairs
- 12,684 exact-normalized-name pairs
- 31 exact-email pairs without a normalized-name match
- 5,349 missing-email identities
- 37 possible bot heuristics
- 45 possible service/automation heuristics

These numbers describe candidate evidence or heuristic flags. They are not
confirmed developer identities.

The JDT-only identity work retains 13 exact-email map entries and a separate
conservative map of nine identities. It must not be expanded into a
cross-project verified identity map without reviewed evidence.

### 3.3 Available feature evidence

Existing outputs support:

- author and committer timestamps
- repository-scoped author keys
- commit and changed-file counts
- top-level file/component evidence
- repository and first/last activity timestamps
- repository-scoped 30/90/365-day-style recency calculations
- repository-scoped contributor rosters

Existing outputs do not support Bugzilla:

- report creation/update history
- assigned-developer transitions
- status/resolution transitions
- bug text history
- comment history
- bug-fix labels
- active workload
- duplicate or related-bug labels

## 4. Known Limitations and Identity Verification

Git authors are repository-scoped keys, not confirmed Bugzilla developers.
Exact email and exact normalized name are candidate signals requiring
authorization, privacy review, and manual adjudication.

Confirmed JDT identity status is limited to the existing conservative JDT-only
mapping. A separate 13-row exact-email audit contains four entries without
audited Bugzilla user-ID evidence. Name-only candidates remain unresolved.

The current cross-repository identity work has 12,715 unresolved unique pairs.
No pair is a confirmed person merge. Bot and service-account indicators are
heuristics and may include false positives.

Git activity must not be used to conclude:

- that a Git author is a Bugzilla assignee
- that a commit fixes a particular bug
- that a contributor is cold-start or genuinely new
- that a missing commit means no expertise
- that missing workload means zero workload

For Platform/PDE, bug-level records and Bugzilla identities remain separate
collection requirements.

## 5. Previous Platform/PDE Bugzilla Probe Results

The existing bounded probe documentation records four read-only requests.
No additional request is needed for this audit.

| Product | Endpoint tested | Recorded result |
|---|---|---|
| Platform product metadata | `GET https://bugs.eclipse.org/bugs/rest/product/Platform` | HTTP 200, `text/html`, temporary-shutdown HTML, invalid REST JSON |
| PDE product metadata | `GET https://bugs.eclipse.org/bugs/rest/product/PDE` | HTTP 200, `text/html`, temporary-shutdown HTML, invalid REST JSON |
| Platform minimal bug metadata | `GET https://bugs.eclipse.org/bugs/rest/bug?product=Platform&limit=1&include_fields=id,product,component` | HTTP 200, `text/html`, temporary-shutdown HTML, invalid REST JSON |
| PDE minimal bug metadata | `GET https://bugs.eclipse.org/bugs/rest/bug?product=PDE&limit=1&include_fields=id,product,component` | HTTP 200, `text/html`, temporary-shutdown HTML, invalid REST JSON |

The requests used a 25-second timeout and were limited to product metadata or
one-record metadata-only bug queries. They returned no usable bug, product,
comment, or history data.

HTTP 200 was not evidence of a working REST service because the response body
was temporary-shutdown HTML. JSON parsing failed, and no live schema or
field availability could be verified.

The existing documentation does not identify any second operational Eclipse
Bugzilla REST endpoint or alternate live archive. The generic Bugzilla REST
API documentation is relevant to expected API semantics, but it does not prove
that the Eclipse service is available or that Eclipse permits bulk collection.

GitHub Issues, including current Platform UI issue tracking, are not substitutes
for legacy Bugzilla assignment histories.

## 6. Bugzilla API Feasibility and Prerequisites

### 6.1 Feasibility

Collection is currently infeasible for reasons established by existing
evidence:

- the known official endpoint returns shutdown HTML
- usable Platform/PDE product/component metadata is unavailable
- live bug, comment, and history schemas are unverified
- public access and bulk retrieval permissions are unverified
- Bugzilla record terms and privacy restrictions are not established

This is not a conclusion that every Bugzilla endpoint or approved archive is
unavailable. It is a conclusion that no suitable source is currently available
for the planned collection.

### 6.2 Prerequisites

Before collection begins, resolve:

1. Official service restoration or an explicitly approved, provenance-checked
   archive/API endpoint.
2. Valid JSON content type and successful minimal product/bug responses.
3. Public read access, authentication requirements, API keys, and allowed bulk
   request limits.
4. Product/component names and active/historical component taxonomy.
5. Availability of activity history, comments, old/new field values,
   resolution, status, assignee, creation, update, and relationship events.
6. Terms of use, redistribution/privacy constraints, retention, and whether
   names/emails can be stored in processed outputs.
7. A reviewed Platform/PDE Bugzilla-component-to-Git-repository mapping.
8. Pagination behavior and service-specific rate limits.
9. A bounded collection design with checkpoint and recovery behavior.
10. Approval to create raw and processed files under the repository data
    directories.

An alternate endpoint or archive must be approved separately. It must include
documented provenance, coverage, terms, completeness, timestamp semantics,
and update behavior.

## 7. Proposed Bugzilla Collection Scope and Schema

### 7.1 Approved sources

The primary proposed source is the official Eclipse Bugzilla REST API at
`https://bugs.eclipse.org/bugs/rest/`, once service recovery and access are
verified. A separate approved archive may be considered only after its
provenance and terms are reviewed.

No GitHub Issues source should be substituted for historical Bugzilla data
without an independently validated issue-to-Bugzilla event crosswalk.

### 7.2 Product/component scope

Collect Platform and PDE as separate source products. Candidate Platform
repository components are:

- `eclipse.platform`
- `eclipse.platform.swt`
- `eclipse.platform.ui`

PDE is `eclipse-pde/eclipse.pde`.

Do not assume project-page areas, repository top-level directories, or
Bugzilla component names are equivalent. Each mapping requires source-native
component names, normalized names, evidence, and review status.

The Platform SDK aggregator is not a Bugzilla component and is not required
for initial bug collection.

### 7.3 Required raw fields

Proposed bug-level fields:

- project/source product
- source bug ID
- source URL or stable key
- product and component
- summary
- description/opening text
- status and resolution
- severity and priority
- creation timestamp
- last-change/update timestamp
- creator/reporting identity reference
- assignee identity reference
- keywords and classification fields if approved
- duplicate/related relationship fields
- source text and activity history identifiers

Keep raw personal identifiers access-restricted unless a permitted identity
policy is established.

### 7.4 Required event fields

Preserve ordered assignment and lifecycle events:

- source bug ID
- event/activity ID
- event timestamp
- UTC-normalized timestamp
- field name/source field
- event type
- old value
- new value
- actor source ID if permitted
- parser/provenance status
- observed/available timestamp

Assignment transitions must distinguish direct assignment, reassignment,
removal, inbox/unassigned, and ambiguous/previous-assignee states.

### 7.5 Comments and text

Comments should remain excluded unless an explicit approved requirement and
privacy/terms review exist. If approved, retain comment ID, bug ID,
timestamp, author reference, raw text, and update/deletion semantics.

Summary and description text must retain version history. A current export
must not be labeled as a historical snapshot.

### 7.6 Relationships

Duplicate and `see_also` fields require an event-aware table:

- source bug ID
- target bug ID
- relationship type/source field
- old/new target or status
- event time
- observation time
- direction
- parser status
- provenance

Do not infer relatedness from absence of a link. Do not classify `see_also`
until source semantics are validated.

### 7.7 Proposed filenames

Use separate versioned raw and processed paths:

- `dataset/raw/eclipse_platform_bugzilla/`
- `dataset/raw/eclipse_pde_bugzilla/`
- `dataset/processed/platform_pde_bugzilla/eclipse_platform_pde_manifest.csv`
- `dataset/processed/platform_pde_bugzilla/eclipse_platform_bugs.csv`
- `dataset/processed/platform_pde_bugzilla/eclipse_pde_bugs.csv`
- `dataset/processed/platform_pde_bugzilla/bugzilla_assignment_events.csv`
- `dataset/processed/platform_pde_bugzilla/bugzilla_state_events.csv`
- `dataset/processed/platform_pde_bugzilla/bugzilla_comments.csv` only if
  separately approved
- `dataset/processed/platform_pde_bugzilla/bugzilla_text_versions.csv`
- `dataset/processed/platform_pde_bugzilla/bugzilla_duplicate_links.csv`
- `dataset/processed/platform_pde_bugzilla/bugzilla_collection_manifest.json`
- `dataset/processed/platform_pde_bugzilla/bugzilla_collection_report.md`
- `dataset/processed/platform_pde_bugzilla/bugzilla_validation_report.md`

Raw API payload filenames should include source product, page/checkpoint,
UTC collection time, and a stable response hash. Do not overwrite completed
collections.

## 8. Feature-to-Data Requirements Matrix

| Project feature | Necessary Bugzilla fields | Git complement | Known limitation |
|---|---|---|---|
| Historical developer expertise | Bug-level first/direct assignment events, event timestamps, product/component, developer identity references | Author/committer timestamps and changed paths as code-expertise evidence | Git is not assignment expertise; assignment history completeness must be established |
| Recency-aware recommendation | Creation time and assignment events; bug/component; timestamped candidate activity | Strict prior Git committer/author activity at bug cutoff | Commit availability and public visibility may differ; author/committer semantics must be selected and recorded |
| Workload-aware scoring | Assignee, status, resolution, assignment/reassignment, reopening, closure, and creation timestamps | Repository activity only; not bug queue evidence | Missing events cannot be converted to zero or total workload |
| Explainability | Bug, candidate, cutoff-valid evidence values, source event references, feature availability/coverage | Commit and changed-path evidence for code contribution explanation | No explanation should claim a score without a real recommendation scorer |
| Top-K ranking | Historical target assignment, bug creation time, candidate set, chronological splits, label tier/provenance | Optional historical contribution evidence | Out-of-pool labels are not negatives; candidate coverage must be explicit |
| Cold-start handling | Direct assignment history and creation cutoffs; reviewed identity set | Repository contributor roster with unknown/unlinked status | Git-only contributors cannot prove they are genuinely new or eligible |
| Adaptive vs fixed scoring | Available evidence flags and cutoff-valid feature values for identical bugs/candidates | Same | Requires a project-data fixed-vs-adaptive comparison on the same temporal holdout |
| Prediction confidence | Held-out prediction scores and observed outcomes later than prediction time | Optional; outcome class source remains Bugzilla/Git evidence | No real calibration set exists; do not report fabricated probabilities |
| Duplicate and related bug detection | Timestamped duplicate link events, `see_also` or equivalent events, summary/description versions, relationship removal/change semantics | No bug relationship evidence | Absence is not a negative; text snapshots and relationship semantics are missing |

## 9. Recommended Collection Workflow

### 9.1 Preconditions

1. Freeze existing Git and JDT processed outputs.
2. Confirm source terms and data handling.
3. Approve Platform/PDE products and component mappings.
4. Select REST endpoint or approved archive.
5. Establish identity handling and private-key conventions.
6. Create an explicit collection manifest and source/version record.

### 9.2 Bounded API validation

Before bulk collection, verify only a minimal set:

- product metadata
- one bug with requested fields
- one bug history/activity response
- one comment response only if approved
- response content type and JSON structure
- pagination metadata
- rate limit headers

Do not proceed if these responses are HTML, missing expected schema, or cannot
provide old/new event values.

### 9.3 Incremental collection

Use product/component and bug-ID ranges or API-supported
`last_change_time`/update cursors only after confirming server semantics.
Re-query changed/updated records while retaining a checkpoint of:

- collection stage
- product/component
- page or bug-ID cursor
- UTC checkpoint time
- source response hash
- next permitted cursor
- completed and retrying items

Persist checkpoints after each page and atomically replace the latest
checkpoint only after successful validation of that page.

### 9.4 Recovery

On an interrupted run:

- resume from the last validated checkpoint
- preserve partial raw pages
- deduplicate by source bug/event key
- retry transient HTTP failures with bounded exponential backoff
- stop on authentication, shutdown HTML, schema, or permission changes
- record skipped items and no-data responses separately
- never fill missing events or text with future state

### 9.5 Pagination and limits

Use server-provided page size and limit values. Do not assume a fixed offset
limit works for every endpoint or that a 200 response contains JSON.

Record:

- request and response timestamp
- status
- content type
- requested/returned limits
- total count if supplied
- retry count
- rate-limit or remaining-request headers
- update-window overlap strategy

No default request count or transfer size is proposed until live API behavior
is verified.

## 10. Risks, Limitations, and Validation Strategy

### 10.1 Temporal risks

- export-time bug text may contain later edits
- status/resolution and assignee fields may be final or snapshot values
- relationship fields may reflect later known state
- comment availability does not establish opening-text availability
- Git commits may be locally known before public visibility or bug resolution
- event timestamps and observation availability are separate concepts

Every snapshot and feature must use evidence timestamped strictly before the
prediction cutoff. Equal-time events require a deterministic ordering rule,
source activity index, and explicit policy.

### 10.2 Data quality checks

Required validation categories:

- unique source bug and event keys
- valid timezone-bearing timestamps
- event time not before bug creation
- unique assignment/state/event IDs
- old/new chain continuity where available
- status/reassignment/reopening consistency
- component/product catalog coverage
- source bug text and description referential coverage
- duplicate pair key uniqueness
- relationship creation-before-duplicate chronology
- no unapproved text or comments
- no raw personal identity fields in public artifacts
- source hashes and collection manifest completeness
- incremental rerun reproducibility

### 10.3 Provenance

Retain collection version, source endpoint/archive, request parameters,
response hash, collection UTC time, parser version, field mapping, and excluded
fields. Missing history, invalid history, and empty history must remain distinct.

No missing assignment or workload data is a zero. No unresolved identity is
automatically merged.

## 11. Recommended First Collection Step

The safest first step is a **new bounded availability gate**, not data
collection:

1. Confirm that the Eclipse Bugzilla service or an approved alternate source
   is operational.
2. Verify a valid JSON response for one product metadata request.
3. Verify a valid JSON response for one minimal bug request.
4. Inspect whether bug activity/history and old/new values are exposed.
5. Record content type, service/terms state, and authentication requirements.
6. Stop without pagination or extraction if the result is HTML, auth-gated,
   incomplete, or not terms-approved.

This step should create only a small validation record, not a raw bug
collection.

## 12. Final Readiness Decision

### Final answers

- **Is the current Eclipse Git collection phase complete within its planned
  scope?** Yes. It is complete for the five documented repositories and
  measured local refs, subject to partial-clone, blob omission, merge-diff,
  and repository-scoped identity limitations.
- **Is Eclipse Bugzilla collection feasible with the currently available
  access?** No. The documented official probes returned shutdown HTML rather
  than usable REST JSON.
- **What must be resolved before collection begins?** Source availability and
  legal/privacy prerequisites, live API schemas and history access,
  authentication/rate limits, product/component mapping, and a checkpointed
  collection/identity policy.
- **What is the safest first collection step?** A minimal, read-only
  product-plus-one-bug REST availability gate after the user approves the
  source and prerequisites. If JSON is valid, inspect history capabilities
  before any bulk collection.
