# JDT Dataset Gap Audit

**Audit date:** 2026-11-14
**Repository:** `Jnanika-19/Explainable-and-Recency-Aware-Intelligent-Bug-Assignment-System`
**Branch:** `feature/jdt-dataset-collection`
**Phase:** 1 — read-only audit only

## Scope and safeguards

This audit inspected existing dataset metadata, relevant reports, extraction and
validation code, utility modules, and unit tests. It did not execute collection,
extraction, regeneration, or dataset-validation scripts. It did not open or
scan the 6,377,569,970-byte raw JDT CSV. A small read-only check of the
640-row `developer_component_expertise.csv` was performed. No dataset, source,
test, or configuration file was changed.

The private, identity-linked
`research/dataset_documentation/jdt_workload_replay_mismatch_analysis.md`
appears as an untracked path in Git status. Its contents were not opened. It
must remain private and excluded from staging.

Feature statuses below describe **data readiness**, not whether a utility
exists. Each section separately distinguishes collected data, validation,
utility implementation, recommender integration, and experimental evaluation.

## Executive findings

- The existing
  `dataset/processed/developer_component_expertise.csv` is present and
  matches the reported structure: 640 developer-component rows, 335 distinct
  developers, six JDT components, and 33,246 counted direct-assignment
  records. It has no blank fields or duplicate developer-component pairs;
  per-developer shares sum to 1 within floating-point precision.
- That file is **not point-in-time safe**. Its builder groups every direct
  assignment in the audit file by developer and component and calculates a
  lifetime denominator. It has no prediction cutoff. If used for a
  recommendation on an earlier bug, later assignments affect both
  `bug_count` and `share_within_developer`.
- A separate point-in-time candidate table exists. Its total prior-direct-
  assignment count uses `bisect_left` at the bug-creation cutoff, so
  assignment events at or after that cutoff are excluded. However, the
  `prior_same_component_direct_assignment_count` calculation uses component
  values carried from the current/exported JDT rows. Component-at-cutoff
  provenance is not established, so that component-specific value is not yet
  a safe replacement for the lifetime aggregate.
- A separate temporal variant is warranted if component-level expertise is to
  be used. Existing lifecycle event outputs may support a validated subset;
  component seed/chain coverage must be measured first. The original aggregate
  must remain unchanged.
- Point-in-time Git recency data, partial workload data, assignment targets,
  candidate rows, chronological splits, cold-start scenarios, duplicate
  positive targets, and Git contribution/identity artifacts already exist.
  Their scope and limitations are summarized below. No recollection of those
  completed outputs is proposed.
- No complete active workload, integrated explanation output, ranked
  recommendations, fixed-versus-adaptive experiment, calibration prediction
  set, or leakage-safe duplicate/related retrieval dataset exists.
- No model integration or project-data feature evaluation is evidenced.

## Repository and data inventory

### Existing data

`dataset/raw/` contains the large `JDT.csv` export and `.gitkeep`. The raw
export was only stat'ed for its current size; no raw records were read.

The top-level `dataset/processed/` contains the existing assignment audit,
training tables, profiles, expertise aggregate, identity audits, duplicate
tables, and packaging archive. Existing feature subdirectories include:

- `dataset/processed/jdt_point_in_time/`
- `dataset/processed/jdt_workload/`
- `dataset/processed/jdt_workload_partial/`
- `dataset/processed/jdt_integrated/`
- `dataset/processed/jdt_duplicate_retrieval/`
- `dataset/processed/cold_start/`

`dataset/external/` contains the five existing Eclipse Git directories:
`eclipse.jdt.core`, `eclipse.platform`, `eclipse.platform.swt`,
`eclipse.platform.ui`, and `eclipse.pde`. This audit did not recollect,
checkout, fetch, or modify them. Existing
`dataset/processed/cold_start/eclipse_all_repositories/` outputs and
`research/dataset_documentation/eclipse_nine_feature_readiness.md` report
183,742 repository-scoped commits, 2,215,515 changed-path rows, and 7,332
repository-scoped author keys across the five repositories. These are local
Git contribution records, not Bugzilla assignment or workload labels.

### Existing reports, code, and tests inspected

Relevant documentation includes:

- `research/dataset_documentation/dataset_availability.md`
- `research/dataset_documentation/master_dataset_inventory.md`
- `research/dataset_documentation/jdt_preprocessing_validation_report.md`
- `research/dataset_documentation/jdt_workload_event_scan_report.md`
- `research/dataset_documentation/temporal_feature_variant_audit.md`
- `research/dataset_documentation/eclipse_nine_feature_readiness.md`
- `research/dataset_handover/DATASET_INVENTORY.md`
- `research/dataset_handover/DATA_DICTIONARY.md`
- `research/dataset_handover/PREPROCESSING_METHODOLOGY.md`
- `research/dataset_handover/VALIDATION_RESULTS.md`
- `research/dataset_handover/KNOWN_LIMITATIONS.md`
- `research/dataset_handover/TEAM_HANDOVER_MATRIX.md`

Relevant source includes the scripts listed in the readiness matrix, plus
`scripts/build_jdt_integrated_dataset.py`,
`scripts/validate_jdt_workload_outputs.py`,
`scripts/validate_jdt_partial_workload.py`, and
`scripts/validate_temporal_feature_variants.py`.

The inspected utility modules include:

- `scoring_engine/workload/point_in_time.py`
- `scoring_engine/recency/point_in_time.py`
- `scoring_engine/final_scoring/explainability.py`
- `scoring_engine/cold_start/policy.py`
- `scoring_engine/confidence/prediction_confidence.py`
- `ml_model/feature_selection/adaptive.py`
- `ml_model/ranking/top_k.py`
- `bug_similarity/retrieval/point_in_time.py`

Existing unit tests are in `tests/unit/test_jdt_partial_workload.py`,
`tests/unit/test_eclipse_identity_review.py`, and
`tests/unit/test_remaining_work_modules.py`. They exercise synthetic utility
and identity/workload contracts; they are not dataset-backed recommender
evaluation tests. No test suite or dataset validator was run during this
Phase 1 audit.

## Developer component expertise: source, calculation, and leakage

### Source and calculation chain

1. `dataset/raw/JDT.csv` supplies the bug export, including current/exported
   `Component` and `History/Activity Log`.
2. `scripts/audit_jdt_developer_labels.py` parses assignment history and
   writes `dataset/processed/jdt_assignment_label_audit.csv`. It stores the
   first observed developer and first assignment event time, but the
   `component` value it writes comes from the raw export's `Component` field.
3. `scripts/build_training_dataset.py` builds
   `dataset/processed/jdt_training_primary.csv` from the audit and raw bug
   fields. Its source includes `Component`; its builder deletes existing
   primary/secondary output files before rebuilding.
4. `scripts/build_developer_profiles.py` reads the audit, keeps
   `candidate_evidence_type == "direct_assignment"`, then groups all remaining
   rows by `first_observed_developer` and `component`. It calculates
   `bug_count` and divides it by that developer's total retained assignments
   for `share_within_developer`. The assignment timestamp is used for summary
   min/max fields but not to filter the component aggregate by a cutoff.
   Writing the component table overwrites the existing output path.

### Current-file verification

The read-only check of `dataset/processed/developer_component_expertise.csv`
found:

- **640 rows** and columns `first_observed_developer`, `component`,
  `bug_count`, `share_within_developer`
- **335** unique developer values and **6** components:
  `APT`, `Core`, `Debug`, `Doc`, `Text`, `UI`
- **640** unique developer-component pairs
- **0** blank values in any of the four fields
- `bug_count` sum of **33,246**
- No developer share sum deviated from 1 by more than `2.3e-16`

`research/dataset_handover/dataset_file_manifest.csv` records the file as
640 rows, 27,936 bytes, and restricted contributor/pseudonymous activity
evidence. The file is in ignored processed data and must not be staged or
regenerated as part of this audit.

### Point-in-time determination

The lifetime aggregate is **not safe** as a predictor at an earlier
recommendation time. It includes all counted assignment records in its
denominator and has no cutoff key; future assignments can change both
component counts and within-developer shares.

There is a distinct, safer foundation in
`scripts/prepare_jdt_point_in_time_datasets.py` and
`dataset/processed/jdt_point_in_time/jdt_candidate_features.csv`. It builds
developer assignment timelines from direct-assignment rows and uses
`bisect_left(times, cutoff)`, excluding assignments with event time equal to
or later than the prediction cutoff. The cutoff is the bug creation time.
The table contains 299,214 bug/developer rows (33,246 bugs by nine
conservatively verified candidates); 92,224 rows have prior direct-assignment
evidence, while 206,990 have none.

This protects `prior_direct_assignment_count` from future assignment events.
It does **not** make the same-component count fully leakage-safe: both
assignment-event component buckets and the target bug's component are derived
from the exported component field, and the sources do not establish that the
component was available in that state at each historical assignment/cutoff.
The integrated table's documentation explicitly treats component-at-cutoff
as unverified. Therefore:

- Reuse the strict prior direct-assignment count as an observed-history
  feature, retaining its nine-candidate and label-history limitations.
- Do not substitute `developer_component_expertise.csv` for a historical
  as-of-T feature.
- Do not claim that `prior_same_component_direct_assignment_count` is
  component-time-safe until its source-state provenance is validated.

### Proposed leakage-safe temporal variant (not created)

If component expertise remains required, derive a separate versioned output,
for example
`dataset/processed/jdt_point_in_time/jdt_component_expertise_temporal_v1.csv`.
Keep `developer_component_expertise.csv` and its package copy untouched.

Use the existing direct-assignment event times, bug-level cutoffs, verified
identity map, and component transitions in
`dataset/processed/jdt_workload/jdt_assignment_lifecycle_events.csv`, with
coverage in `dataset/processed/jdt_workload/jdt_bug_history_coverage.csv`.
For each prediction cutoff, count only verified developers' direct assignment
events strictly before the cutoff. Count a prior assignment under a component
only when that bug's component at the assignment event can be reconstructed
from a valid history seed and ordered component-change chain. Resolve the
target bug's component as of the cutoff using the same rule. Do not fill gaps
with the current/exported component.

For records without enough evidence, retain a missing feature and an explicit
reason such as missing component seed, incomplete/broken component chain,
component replay mismatch, missing assignment time, or unverified identity.
The precise usable coverage must be measured before deciding whether this
variant is useful. Existing partial-workload eligibility does not establish
component-history completeness: it specifically requires seed/chain checks
for assignee, product, and status, not a component-time audit.

## Nine-feature readiness matrix

Status definitions are applied to the **JDT data needed for the feature**.
Utility, integration, and evaluation stages are called out separately.

| Feature | Existing datasets and extraction scripts | Available records / validation evidence | Temporal safety and missing information | Required action | Final status |
|---|---|---|---|---|---|
| **1. Historical developer expertise** | `dataset/processed/developer_component_expertise.csv`; `developer_profile_summary.csv`; `jdt_assignment_label_audit.csv`; `jdt_training_primary.csv`; point-in-time and integrated candidate feature tables. Scripts: `audit_jdt_developer_labels.py`, `build_training_dataset.py`, `build_developer_profiles.py`, `prepare_jdt_point_in_time_datasets.py`, `build_jdt_integrated_dataset.py`. | Lifetime aggregate: 640 rows, 335 developers, six components, 33,246 assignment counts; current small-file checks pass. Separate point-in-time candidate table: 299,214 rows; nine verified candidates; 92,224 rows with prior assignment evidence. Prior point-in-time generation/validation is recorded in 2026-11-11 reports. | Lifetime component aggregates leak future assignments if applied to an earlier cutoff. Total prior assignment counts use strict event-time cutoff. Same-component counts rely on export-time component values; cutoff-time component history is unverified. Nine verified identities are a limited candidate pool. | Preserve the lifetime file. Validate component-event seed/chain coverage from existing lifecycle outputs, then, only after approval, create a separate as-of component-expertise variant with explicit exclusion reasons and a synthetic future-event regression test. | **PARTIAL** |
| **2. Recency-aware developer recommendation** | `dataset/processed/cold_start/jdt_bug_developer_temporal_features_strict.csv`; strict candidate features in `jdt_point_in_time/` and `jdt_integrated/`; JDT Git commit/path and roster tables. Scripts: `extract_jdt_git_contributions.py`, `extract_verified_git_features.py`, `create_temporal_bug_developer_features.py`, `prepare_jdt_point_in_time_datasets.py`. | 432,198 strict bug/developer temporal rows were reconstructed and validated in the recorded audit; integrated candidate coverage is 299,214 rows for nine verified candidates. Historical data report 13 source-map emails, of which nine pass the conservative identity audit. | Generator uses `committer_timestamp < bug_creation_time`; `bisect_left` enforces strict timestamp cutoff. This is timestamp-based historical evidence, not proof that every commit was publicly available at that time. Four source-map identities lack a Bugzilla user ID; missing past activity remains missing, not zero. No recency-ranked recommendations or performance evaluation exist. | Reuse the strict table; do not regenerate. Keep to verified identity scope and label commit-time availability as a proxy. Validate the existing outputs only if needed, using their non-overwriting validation path after review. | **COMPLETED (data only, within the verified candidate scope)** |
| **3. Workload-aware scoring** | `jdt_workload/jdt_assignment_lifecycle_events.csv`, `jdt_bug_history_coverage.csv`; partial snapshots, coverage, and resolution activity in `jdt_workload_partial/`; integrated candidate fields. Scripts: `extract_jdt_workload_events.py`, `reconstruct_jdt_partial_workload.py`, `build_jdt_partial_resolution_activity.py`, `validate_jdt_workload_outputs.py`, `validate_jdt_partial_workload.py`. | 63,266 coverage bugs and 287,917 lifecycle changes; 47,959 replay passes, 13,427 mismatches, and 1,880 incomplete/not-testable histories. The separate partial dataset covers 228 eligible histories with 299,214 snapshots and 33,246 cutoff coverage rows. Existing reports record structural, cutoff, and reproducibility validations. | Partial snapshots are not total active queues. Unknown or absent bugs cannot be assumed absent. Severity breakdown is unsupported. Incomplete/mismatched source histories prevent a complete active queue reconstruction. | Reuse and preserve partial outputs with `workload_scope=partial`. Do not fill gaps or use lifetime counts. No further collection is justified until a more complete authoritative assignment-history source is available and approved. | **PARTIAL** |
| **4. Explainability** | JDT candidate features include evidence/status indicators, including `explainability_status`; there is no JDT recommendation-explanation dataset. Utility: `scoring_engine/final_scoring/explainability.py`. | Synthetic unit tests check explanation/score arithmetic. No real candidate scores, per-feature explanation rows, or evidence references have been produced. | Explanations require an integrated score and its time-valid source evidence. Current readiness flags are not explanations. | No collection now. Generate explanation data only after score production is integrated; validate every contribution against its displayed value/weight and underlying cutoff-valid evidence. | **MISSING** |
| **5. Top-K developer ranking** | `jdt_point_in_time/jdt_candidate_features.csv`, `jdt_assignment_targets.csv`, `jdt_bug_splits.csv`; integrated candidate/target tables. Utility: `ml_model/ranking/top_k.py`. | 299,214 candidate rows, 33,246 targets and bug-level chronological splits. 4,069 target labels are in the conservative nine-developer pool; 29,177 are outside. Existing ranking tests use synthetic examples; no project ranking output or metrics exists. | Labels remain separate from features and splits are grouped by bug. Candidate-pool coverage is limited; out-of-pool labels are unknown for ranking, not negatives. No scored/ranked recommendations are present. | Reuse current inputs and splits. Resolve candidate coverage policy and integrate scores before computing test rankings. Do not recollect assignment labels or report utility tests as ranking evaluation. | **PARTIAL** |
| **6. Cold-start developer handling** | `jdt_point_in_time/jdt_cold_start_scenarios.csv`; `jdt_integrated/jdt_integrated_cold_start_evaluation.csv`; JDT Git roster, exact-email and candidate review files, and restricted identity audit. Scripts: `audit_bugzilla_user_ids.py`, `match_git_bugzilla_identities.py`, `clean_git_bugzilla_identity_matches.py`, `prepare_eclipse_identity_review.py`, `prepare_jdt_point_in_time_datasets.py`. | 206,990 zero-prior-assignment scenarios; 254 JDT Git author keys; nine conservatively verified mappings. The identity review has 76 unresolved rows (72 normalized-name candidates and four exact-email rows without Bugzilla user-ID evidence). | Scenario data says genuine newness is `unknown`; Git activity is not assignment history or identity proof. No fallback candidate source is supported. | Reuse existing candidates and review outputs. Do not recollect Git history or auto-merge identities. Any further mapping requires evidence-based manual review and must keep candidate/conflict states distinct from confirmed mappings. | **PARTIAL** |
| **7. Adaptive versus fixed scoring** | `jdt_integrated/jdt_integrated_candidate_features.csv` availability/readiness fields; `ml_model/feature_selection/adaptive.py`. | Feature availability and evidence fields exist in candidate data. The adaptive utility has synthetic unit tests; there is no JDT fixed-versus-adaptive score/result table or comparison. | Existing availability flags are not normalized per-feature score outputs or experimental outcomes. Workload and component expertise remain partial/unverified. | No new dataset collection. After feature integration, compute both modes on identical chronological splits/candidate sets and compare coverage and ranking metrics; keep configuration selection out of the final test period. | **PARTIAL** |
| **8. Prediction confidence** | Assignment targets and chronological split tables exist. Utility: `scoring_engine/confidence/prediction_confidence.py`. No JDT prediction/calibration dataset exists. | Target outcomes exist, but no held-out prediction scores or calibration examples have been generated. Unit tests are synthetic only. | Calibration needs out-of-sample scores, outcomes observed after prediction time, a separate calibration split, and both outcome classes. None are currently available as prediction records. | No collection now. After a scorer exists, create predictions on a distinct calibration period and validate temporal ordering, unique bugs, class coverage, and separation from final test outcomes. | **MISSING** |
| **9. Duplicate and related bug detection** | `duplicate_pairs.csv` (10,875 links), `duplicate_pairs_with_families.csv` (9,366 family pairs), `duplicate_pairs_historical_available.csv` (1,810 positives), cleaned JDT text (33,246 IDs), and integrated duplicate evaluation pairs (1,810). Scripts: `extract_duplicate_pairs.py`, `analyze_duplicate_families.py`, `validate_duplicate_pairs.py`, `prepare_jdt_point_in_time_datasets.py`. Utility: `bug_similarity/retrieval/point_in_time.py`. | Existing pair outputs preserve positive links and family structure. The point-in-time audit checks that the original bug predates the duplicate bug and keeps positives target-only. It records blank `text_snapshot_time` and `retrieval_model_ready=false`. | The duplicate-link observation time is not established by bug creation time; a current `Dupe of` link may have been added later. Cleaned text has no per-version availability timestamp. No validated related labels or defensible unrelated/negative set exists. Thus a historical duplicate edge or current text cannot be used as time-T evidence. | Reuse existing pairs/families as target-only evidence. Before any retrieval collection, review whether selected text and link history can be recovered from existing raw history. The prior scan saw 21,397 summary/description changes and 18,337 `see_also` changes but did not export their values; extracting them would require a new full 6.38-GB source pass and semantic/temporal validation. Do not run that pass without approval; it still would not create missing related/negative labels automatically. | **BLOCKED** |

## Collection, extraction, and validation risks

No collection or extraction entry point was run. Existing scripts have
different overwrite and cost behaviors, so they must not be invoked casually:

- `scripts/build_developer_profiles.py` writes directly to
  `developer_profile_summary.csv` and `developer_component_expertise.csv`.
  The latter is the existing validated dataset and would be overwritten.
- `scripts/audit_jdt_developer_labels.py` streams the entire raw JDT export
  and opens `jdt_assignment_label_audit.csv` for writing.
- `scripts/build_training_dataset.py` reads the raw export and unlinks the
  existing primary and secondary training files before rebuilding them.
- `scripts/create_temporal_bug_developer_features.py` writes directly to the
  strict temporal output path.
- `scripts/extract_duplicate_pairs.py` reads the raw export and writes
  `duplicate_pairs.csv`; it is not an incremental collector.
- `scripts/extract_jdt_workload_events.py` performs a streaming pass over the
  raw export and refuses if its outputs already exist. The existing
  `jdt_workload_event_scan_report.md` reports a 70.5-second pass over the
  6.38-GB source; this is only a prior runtime reference, not a guarantee of
  future cost.
- Existing point-in-time and integrated builders have
  `--validate-existing` paths described as temporary-stage comparisons, but
  none was executed during this audit.

Existing processed data, exact-email maps, integrated tables, duplicate files,
Git clones, and the private mismatch report must remain untouched. Do not stage
raw or processed data, virtual environments, external clones, or identity
files.

## Phase 2 proposal — review only, no collection authorized

| Work type | Proposed action after explicit approval |
|---|---|
| **Reuse** | Keep the current expertise aggregate as descriptive lifetime evidence only; reuse the existing point-in-time candidate features, strict Git recency table, candidate/target/split tables, partial workload, identity review outputs, and duplicate/family tables. Do not regenerate them. |
| **Validate only** | If needed, use existing non-overwriting `--validate-existing` paths for the point-in-time, integrated, partial-workload, and strict temporal outputs. Avoid re-reading raw JDT. Do not claim those historical validations were rerun in this audit. |
| **Targeted derived variant** | Measure component history seed/chain completeness from existing lifecycle events and coverage. If sufficient, create a separate versioned point-in-time component-expertise file from existing derived data. Enforce `assignment_event_time < prediction_cutoff`, as-of component reconstruction, verified identity scope, and explicit missing/exclusion reasons. Never overwrite the lifetime file. |
| **No collection yet** | Recency data is already available in the verified candidate scope. Workload remains partial without a more complete source. Explainability, Top-K, adaptive comparison, and confidence require integrated predictions rather than new source collection. Cold-start mappings require evidence-based review, not another Git scrape. |
| **Potential raw-history extraction** | Only if approved, evaluate a narrowly filtered streaming extraction for historical summary/description versions and timestamped relationship events from the existing JDT export. A full input pass is still required; report source checksum/provenance, collection/extraction time separately from Bugzilla event time, filters, parser exclusions, and cost. Preserve all existing output paths. Treat `see_also` as unclassified until its semantics are validated. |
| **Validation/tests** | For any new temporal expertise output, test schema/types, unique `(bug_id, developer_id, cutoff)` keys, missingness/reason fields, source references, strict cutoff boundaries, component event ordering, and a regression where adding a future assignment or component change cannot alter an earlier snapshot. Verify chronological train/validation/test grouping and record output row counts and coverage. |

No collection, code change, dataset write, test addition, inventory update,
staging, commit, or push is part of this Phase 1 result. The proposed output
and plan require review and explicit approval first.

## Stage separation and remaining limitations

| Stage | Current evidence |
|---|---|
| Dataset collected | JDT Bugzilla-derived assignment, text, duplicate, and history evidence exists; JDT and four other Eclipse Git histories are already processed. |
| Dataset validated | Several outputs have passing validations recorded in dated 2026-11-11 reports. The small expertise aggregate was independently checked for rows, keys, missing fields, component coverage, counts, and shares in this read-only audit. Full dataset validators were not rerun. |
| Feature utility implemented | Workload, recency, explanation, cold-start, confidence, adaptive scoring, Top-K, and retrieval utilities exist. This does not make their data complete. |
| Feature integrated into recommender | No complete nine-feature recommender or application flow was found. |
| Feature evaluated experimentally | No project-data model/feature evaluation or held-out recommendation metrics were found. Existing unit tests are not experimental evaluation. |

The raw export and derived datasets have no collection timestamp established by
this audit. File modification time is not treated as source collection time.
For future temporal outputs, retain Bugzilla/Git event time and extraction or
collection time as separate fields/metadata. Do not substitute one for the
other, infer missing timestamps, or infer absent records from incomplete
history.
