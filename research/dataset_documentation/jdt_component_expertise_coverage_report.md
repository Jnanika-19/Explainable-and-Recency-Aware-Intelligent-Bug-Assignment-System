# JDT Component Expertise Coverage Report

**Investigation date:** 2026-11-14
**Scope:** Read-only analysis of existing processed data
**Raw JDT export:** Not opened or scanned

## Executive result

Existing lifecycle data can support a **separate, strictly cutoff-aware,
observed-history component-expertise artifact for a small subset**. They do
not support a comprehensive point-in-time expertise feature with verifiable
complete history.

Key measured results:

- The lifecycle table has 15,866 component-change events across 13,013 bugs.
  A non-empty first-old-value seed is available for all 13,013; 13,011 have a
  continuous ordered chain that reaches the export-time component. Two chains
  are internally discontinuous.
- There are 50,253 coverage bugs without a retained component-change event.
  For these bugs, coverage contains only the current/exported component, not a
  historical seed. That value is not used as a historical feature.
- Among the 33,246 candidate bugs, 6,308 have a component chain usable under
  the retained-history replay checks. This supports 56,772 of 299,214
  candidate rows for a target component at the creation cutoff, conditional
  on the event history being complete.
- Of 4,832 lifecycle assignee changes whose new assignee is one of the nine
  verified developers, 1,128 occur on bugs with a usable component chain.
  Seven of the nine verified developers have at least one such event.
- Only **85 candidate bug/developer/cutoff rows** have at least one prior
  verified-developer assignment event and have usable component chains for
  the target bug and every observed prior assignment event. This is a
  conditional observed-history count, not proof that no assignments are
  missing from source history.
- Thus, a limited versioned artifact is technically derivable from existing
  processed files without recollection. A comprehensive feature, or confirmed
  zero-expertise values, is not supported by the current evidence. Do not
  generate a dataset until this report is reviewed and approved.

## Files inspected

### Requested processed data

- `dataset/processed/jdt_workload/jdt_assignment_lifecycle_events.csv`
- `dataset/processed/jdt_workload/jdt_bug_history_coverage.csv`
- `dataset/processed/jdt_point_in_time/jdt_candidate_features.csv`
- `dataset/processed/jdt_assignment_label_audit.csv`
- `dataset/processed/cold_start/jdt_identity_review/jdt_verified_identity_map.csv`

### Supporting public documentation and source

- `research/dataset_documentation/jdt_workload_event_scan_report.md`
- `research/dataset_documentation/jdt_preprocessing_validation_report.md`
- `research/dataset_documentation/jdt_dataset_gap_audit.md`
- `research/dataset_handover/DATA_DICTIONARY.md`
- `research/dataset_handover/KNOWN_LIMITATIONS.md`
- `scripts/extract_jdt_workload_events.py`
- `scripts/validate_jdt_workload_outputs.py`
- `scripts/audit_jdt_developer_labels.py`
- `scripts/prepare_jdt_point_in_time_datasets.py`

The identity map was read only for its schema and row count. No identity,
email, or account values are reproduced here. No builders, collectors,
dataset validators, tests, or Git commands were run for this investigation.
The reported counts were calculated in memory from the named processed CSVs;
no intermediate or output data files were created.

## Existing schemas and relevant fields

- **Lifecycle events** — 287,917 rows; columns:
  `record_index`, `bug_id`, `creation_time`, `event_time`, `activity_index`,
  `change_index`, `field`, `source_field_name`, `old_value`, `new_value`.
  The extractor maps Bugzilla `assigned_to` changes to `field=assignee` and
  maps assignments to verified accounts to the verified developer ID. The
  component state-change stream is represented by `field=component` and its
  old/new values.
- **Bug history coverage** — 63,266 rows; relevant fields:
  `bug_id`, `creation_time`, `component_at_export`, `history_parse_status`,
  `source_history_event_count`, `tracked_lifecycle_change_count`,
  `assignment_change_count`, `component_change_count`, and
  `replay_consistency`. It does not contain an initial component value or a
  component-specific replay status.
- **Candidate features** — 299,214 rows; relevant fields:
  `bug_id`, `prediction_cutoff`, `component`, `developer_id`,
  `prior_direct_assignment_count`, and
  `prior_same_component_direct_assignment_count`. The candidate `component`
  is the export-time value; it is not used in this investigation as a
  historical state.
- **Assignment label audit** — 63,266 rows; relevant fields:
  `bug_id`, `component`, `first_observed_developer`,
  `first_assignment_time`, `first_added_developer`, `first_added_time`,
  `candidate_evidence_type`, and `history_status`. Direct assignment rows
  are first-assignment target evidence, not a complete assignment lifecycle.
- **Verified identity map** — 9 rows; columns:
  `developer_id`, `bugzilla_user_id`, `bugzilla_email`, `git_author_key`,
  `identity_evidence`. The map supports an aggregate count of verified
  developers; unverified and conflicting identities are not merged.

## Measurement rules

Counts below are measured from the existing CSVs. “Complete chain” means
complete with respect to the component events retained in those files; it
does **not** certify that the underlying Bugzilla history contains every
historical event.

1. Group `field=component` events by bug and order by
   `(event_time, activity_index, change_index)`.
2. Treat the first event's non-empty `old_value` as the event-derived seed.
   Require parseable history, event times and ordering indices, non-empty
   old/new values, and each later `old_value` to equal the previous
   `new_value` (case-insensitive, consistent with the extractor).
3. Require the final reconstructed value to match `component_at_export`.
   Do not use `component_at_export` as the historical seed. It is used only
   for this terminal consistency check.
4. For an assignment event, identify the assignee-change event and reconstruct
   component state by event order at that bug. For a prediction cutoff, include
   only component and assignment events strictly earlier than the cutoff;
   equal-time component changes are not treated as known-before-cutoff.
5. Candidate support counts require a reconstructed target-bug component and
   check all observed prior assignment transitions to that verified developer.
   They remain conditional on event-history completeness.

The lifecycle scan report records 45 tracked events before bug creation across
all tracked fields. The independent component-event tally found no component
events before their bug creation times.

## Component history coverage

| Measure | Count | Interpretation |
|---|---:|---|
| Bugs in coverage table | 63,266 | One row per bug. |
| Parsed non-empty histories | 61,386 | Historical scan report; not a guarantee of complete source history. |
| Invalid JSON histories | 1,670 | No usable parsed component event stream. |
| Empty histories | 210 | No usable parsed component event stream. |
| Bugs with retained component-change events | 13,013 | 15,866 total component-change rows. |
| Bugs with a valid event-derived seed | 13,013 | First component event has non-empty old value and usable parsed event ordering. |
| Bugs with a complete ordered chain | 13,011 | Seed, old/new continuity, event ordering, and terminal export value all pass. |
| Bugs with broken component chain | 2 | Adjacent component transitions do not join (`previous new_value` differs from `next old_value`). |
| Component chains with terminal mismatch to export | 0 | No endpoint mismatch was found among the checked chains. |
| Overall replay statuses naming component as a mismatch | 0 | The coverage status is aggregate; independent component replay was also checked. |
| Bugs without any retained component-change event | 50,253 | Includes 48,373 parsed histories with no component change and 1,880 invalid/empty histories. No event-derived component seed is available. |
| Component event rows with blank old/new values | 0 | All 15,866 retained component rows have both values populated. |
| Bugs where coverage and event component-change counts disagree | 0 | The event rows reconcile to `component_change_count`. |

The two internally broken chains are distinct from terminal replay mismatches:
the retained final values still match the export value, but the transition
sequence itself is not continuous. The overall coverage table reports 13,427
replay mismatches, but its mismatch fields are `assignee`, `status`, and/or
`resolution`; none names `component`. These global mismatches still matter to
assignment-event completeness.

For the 33,246 candidate bugs specifically:

- 6,308 have a seeded, continuous component chain with a matching endpoint.
- 26,938 have parsed histories but no component-change event and therefore no
  event-derived seed. Their current/exported component is not a substitute.
- No candidate bug with a usable chain has a component event at exactly its
  creation cutoff; the target-component count below still applies the strict
  cutoff rule.

## Assignment timestamps and identity coverage

### Assignment label audit

- Direct assignment audit rows: **33,246**.
- Missing or invalid `first_assignment_time` values in those rows: **0**.
- Rows whose first-observed developer maps to the verified identity table:
  **4,069**, covering all **9** verified developers.
- All 4,069 verified direct-label rows matched a lifecycle assignee event by
  bug, event time, and verified developer ID.
- Of those 4,069 direct-label rows, **901** belong to bugs with a complete
  component chain; those events cover **7** verified developers.

### Lifecycle assignment changes

- Lifecycle rows with `field=assignee`: **59,791**.
- Rows whose new assignee is one of the verified developers: **4,832**.
- Those verified assignment events on bugs with a complete component chain:
  **1,128**, covering **7 of 9** verified developers.
- Missing or invalid event timestamps among retained assignee events: **0**.
  The earlier workload validator also reported no invalid tracked-event
  timestamps.

The 4,832 count includes all retained assignee transitions to verified
developers, not only the first target label per bug. The 4,069 label-audit
rows and 4,832 lifecycle events answer different questions and should not be
added together.

## Candidate point-in-time coverage

The existing candidate table has 33,246 bugs by nine verified candidates
(299,214 rows). Applying the event-derived component-chain and strict-cutoff
rules gives:

| Candidate evidence measure | Rows | Meaning |
|---|---:|---|
| Target component reconstructable at the bug-creation cutoff | 56,772 | 6,308 bugs × 9 candidates; relies on the retained first-old seed and complete-history assumption. |
| Target component not reconstructable from a component event chain | 242,442 | 26,938 bugs × 9 candidates; do not fall back to the export-time component. |
| Supported target component plus at least one prior verified assignment transition | 14,330 | Prior assignment event time is strictly before cutoff; this alone does not establish that every prior assignment has a usable component. |
| Supported target component plus at least one prior event, with every observed prior verified assignment event on a complete component chain | 85 | Strict non-empty observed-history subset; not a complete-history guarantee. |
| Supported target component and all observed prior verified assignment chains pass, including zero observed prior events | 42,527 | Includes 42,442 rows with zero observed prior assignment transitions. Those zeroes are not confirmed historical zero expertise. |

**Comprehensive valid-feature count: unavailable.** The 85 rows are the
measured non-empty subset satisfying the stated checks against retained
events. They cannot be described as fully complete historical expertise:
the processed history includes assignment replay mismatches, and the source
reports explicitly caution that current-state replay is not proof of complete
historical coverage. The 42,442 zero-observed-prior rows must remain unknown
or unavailable where history coverage cannot establish that no prior
assignment existed.

## Temporal safety assessment

The existing inputs have useful temporal structure:

- Lifecycle events retain event timestamps and activity/change indices.
- Component transitions can be replayed from the first recorded old value
  without using the current component as an intermediate historical state.
- Assignee transitions can be matched to the nine verified developer IDs.
- The candidate cutoff is the bug creation time, so assignment events at or
  after it can be excluded with a strict `< cutoff` comparison.
- Same-timestamp assignment/component ordering can be resolved where both
  changes are present in the lifecycle stream using activity/change indices.

Important limitations remain:

- The first recorded component `old_value` is an event-derived seed, not an
  independently archived creation-time component snapshot. Reconstructing
  earlier states assumes the retained activity history has no omitted prior
  component changes.
- A parsed history with no component-change row has no event-derived component
  seed. The coverage table's current component cannot prove the component at
  bug creation or assignment time.
- Two component chains are discontinuous; 1,880 histories are invalid or
  empty; and 13,427 overall replay rows mismatch in at least one field,
  predominantly assignee. No assignment-history completeness certificate is
  available for every candidate cutoff.
- The candidate component field and same-component count in the existing
  candidate feature file are export-time-derived. They remain unsuitable as
  historical values without the component replay described here.
- An assignment label's timestamp can be present while its bug's component
  history is unavailable. Timestamp availability alone is not enough.

Consequently, a future artifact must store component evidence status and
reason per bug/developer/cutoff, rather than filling missing expertise with
zero or using the export-time component. It should also distinguish the
observed first-assignment-label scope from all retained lifecycle assignee
transitions.

## Feasibility and recommendation

**Technically feasible as a limited, explicitly evidence-scoped derivative:**
the processed lifecycle events, coverage rows, verified identity map, and
candidate cutoffs are sufficient to derive a new versioned table for rows
passing the measured checks, without reopening or scanning
`dataset/raw/JDT.csv`.

**Not feasible as a comprehensive or fully certified historical expertise
dataset from these files alone.** Most candidate bugs have no component-change
seed; only 85 candidate rows have non-empty prior verified assignment
evidence with all observed prior assignment component chains passing. Missing
or incomplete history prevents interpreting the other rows as true zero
expertise or as complete queue/history evidence.

Recommended next step: **do not generate the proposed CSV yet.** Review
whether an observed-history artifact this sparse is useful. If approved,
create a separate versioned output (never overwrite
`dataset/processed/developer_component_expertise.csv`) with explicit states
such as `available_observed_history`, `no_component_seed`,
`broken_component_chain`, `invalid_or_empty_history`,
`missing_assignment_time`, `unverified_identity`, and
`incomplete_prior_assignment_history`. Keep unsupported rows unavailable,
and keep the lifetime aggregate unchanged.

No datasets, source files, tests, or documentation other than this report
were modified. No collection, raw-data scan, builder, or validator was run.
This investigation makes no change to Git staging, commits, or remotes.
