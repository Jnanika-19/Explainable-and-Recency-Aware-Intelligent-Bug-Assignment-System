# JDT Duplicate and Related-Bug Temporal Evidence Investigation

**Investigation date:** 2026-11-23
**Scope:** Read-only inspection of existing processed JDT artifacts,
extraction scripts, validation code, and public documentation
**Raw JDT export:** Not opened or scanned
**Recollection:** No Bugzilla or Eclipse Git recollection performed

## Executive recommendation

Do not build historical duplicate/related-bug retrieval from the current
processed JDT artifacts.

The artifacts contain useful target-only evidence: 1,810 unique
duplicate/original pairs have creation timestamps, and all of their original
bugs are shown as created before their duplicate bug. They do not contain the
timestamp at which a duplicate relationship became known, historical summary
or description bodies, or a versioned text snapshot at a prediction cutoff.
The existing lifecycle event export also does not retain `see_also` values or
text values, even though the earlier raw scan reported change counts.

Use the 1,810-pair audit only as target-only positive evaluation evidence.
Do not promote it to a retrieval training set, use it to construct negatives,
classify `see_also`, or generate TF-IDF/cosine features. Further extraction
is justified only if project requirements explicitly require historical
duplicate/related retrieval and an approved raw export can supply
relationship event provenance plus timestamped text.

## Files inspected

### Tagged review document

- `research/dataset_documentation/jdt_dataset_gap_audit.md`

### Relevant documentation

- `research/dataset_documentation/jdt_component_expertise_coverage_report.md`
- `research/dataset_documentation/jdt_preprocessing_validation_report.md`
- `research/dataset_documentation/jdt_workload_event_scan_report.md`
- `research/dataset_handover/DATASET_INVENTORY.md`
- `research/dataset_handover/DATA_DICTIONARY.md`
- `research/dataset_handover/PREPROCESSING_METHODOLOGY.md`
- `research/dataset_handover/KNOWN_LIMITATIONS.md`
- `research/dataset_handover/VALIDATION_RESULTS.md`
- `research/dataset_handover/TEAM_HANDOVER_MATRIX.md`

No private, identity-linked file content was included or used in this report.

### Processed datasets

- `dataset/processed/duplicate_pairs.csv`
- `dataset/processed/duplicate_pairs_historical_available.csv`
- `dataset/processed/duplicate_pairs_with_families.csv`
- `dataset/processed/jdt_bug_text_cleaned.csv`
- `dataset/processed/jdt_duplicate_retrieval/jdt_duplicate_positive_pairs_audit.csv`
- `dataset/processed/jdt_integrated/jdt_integrated_duplicate_evaluation_pairs.csv`
- `dataset/processed/jdt_workload/jdt_assignment_lifecycle_events.csv`
- `dataset/processed/jdt_workload/jdt_bug_history_coverage.csv`
- `dataset/processed/jdt_workload_partial/jdt_partial_resolution_activity.csv`
- `dataset/processed/jdt_point_in_time/jdt_bug_splits.csv`
- `dataset/processed/jdt_point_in_time/jdt_candidate_features.csv`

### Source and validation scripts

- `scripts/inspect_duplicate_links.py`
- `scripts/extract_duplicate_pairs.py`
- `scripts/analyze_duplicate_families.py`
- `scripts/validate_duplicate_pairs.py`
- `scripts/prepare_jdt_point_in_time_datasets.py`
- `scripts/build_jdt_integrated_dataset.py`
- `scripts/extract_jdt_workload_events.py`
- `scripts/validate_jdt_workload_outputs.py`

## 1. Historical duplicate relationship events

**Measured result:** The processed duplicate artifacts contain current/exported
directed duplicate links: `Dupe of` is converted to
`duplicate_bug_id -> original_bug_id`.

The source scripts confirm this provenance:

- `scripts/extract_duplicate_pairs.py` reads `ID`, `Summary`, `Resolution`,
  and `Dupe of` from the raw export and creates positive pairs.
- `scripts/analyze_duplicate_families.py` applies union-find to those current
  directed pairs and derives connected family IDs.
- `scripts/prepare_jdt_point_in_time_datasets.py` derives creation times from
  the processed historical subset and sets `text_snapshot_time` to blank.

The processed measurements are:

| Artifact | Rows | Temporal interpretation |
|---|---:|---|
| `duplicate_pairs.csv` | 10,875 | Extracted current/exported duplicate links |
| `duplicate_pairs_historical_available.csv` | 1,810 | Links whose original creation time precedes duplicate creation time |
| `duplicate_pairs_with_families.csv` | 9,366 | Usable family-derived pair rows; not a label-complete event dataset |
| Duplicate retrieval audit | 1,810 | Target-only positive pairs |
| Integrated duplicate evaluation table | 1,810 | The same positive pairs, marked evaluation-only |

The 1,810 positive count is a measured result. It is not evidence that 1,810
relationships became known at their duplicate bug creation times.

## 2. Known-time for duplicate relationships

**Cannot be established from existing processed artifacts.**

Available fields include duplicate creation time and original creation time,
but no duplicate-link event time or change-history timestamp. The 1,810
preparation step uses chronology to verify only that the original bug existed
before the duplicate bug. This establishes referential possibility, not
relationship-observation time.

No processed event table links a duplicate relationship to an activity,
comment, resolution change, old value, new value, or known-at timestamp.
The duplicate relationship therefore cannot be replayed at a cutoff.

## 3. Historical summary and description versions

**Not stored with historical bodies or version timestamps.**

`jdt_bug_text_cleaned.csv` contains 33,246 rows with only:

- `bug_id`
- `summary_clean`
- `description_clean`
- `combined_text`

It has no text-version timestamp, change sequence, or provenance for when each
summary or description state became available.

The earlier workload extraction/report provides measured metadata:

- 21,397 raw history text-change entries were observed for `summary`.
- 17,826 coverage rows in the existing table have
  `text_revision_change_count > 0`.
- Text values were not exported into the lifecycle event CSV.
- The processed lifecycle event CSV retains only component, assignee, status,
  resolution, severity, priority, and product fields.

The presence of revision metadata establishes that changes occurred, not the
text values or exact snapshot boundaries.

## 4. Text snapshots at a prediction cutoff

**Cannot be reconstructed reliably.**

The cleaned text is current/exported text. It has no text revision old/new
value, revision event time, bug creation tie-breaking rule, or complete history
chain. No timestamped summary/description snapshot can be derived for a
prediction cutoff.

As a result:

- The duplicate retrieval audit explicitly blanks `text_snapshot_time`.
- `retrieval_model_ready=false` is preserved for all 1,810 pairs.
- The integrated table also marks these pairs `evaluation_only=true`.
- Historical text use would require a separate, approved text-history source
  or raw-field extraction.

## 5. `see_also` relationship classification

**Not reliably classifiable from existing processed files.**

The earlier workload scan measured 18,337 raw `see_also` history-field
changes. However:

- `jdt_assignment_lifecycle_events.csv` does not retain `see_also` event rows.
- It does not retain `see_also` old/new values or relationship targets.
- No processed dataset translates `see_also` entries into bug-pair labels.
- No schema documents whether an entry means duplicate, related, blocks,
  depends-on, cross-reference, URL, or another relationship type.

Even if the old/new values were later available, they would still require
Bugzilla semantics and relationship-directedness review. No reliable
duplicate, related, or negative class can be inferred from `see_also` alone.

## 6. Positive and negative retrieval examples

### Positive examples

The 1,810 target-only pairs are defensible observed positives for their
current/exported relationship status. They are suitable only for
post-hoc/target evaluation if no text or relationship was allowed to affect
candidate construction before the query cutoff.

### Negative examples

Defensible negatives were not constructed. The repository contains no
evidence-based negative labeling rule. Randomly selected bugs, bugs that do
not share a family, or bugs that do not contain a current `Dupe of` link do
not establish “not duplicate” or “not related.”

Absence of a `Dupe of` link may mean no known duplicate, incomplete history,
or an unresolved relationship. Absence of a `see_also` entry has the same
limitations. No existing field provides relationship-not-known-at-cutoff
ground truth.

## 7. Safe reuse as target-only evaluation evidence

| Existing artifact | Reuse decision |
|---|---|
| `duplicate_pairs_historical_available.csv` | Reuse as source positive targets only; do not treat creation chronology as known relationship time. |
| `jdt_duplicate_positive_pairs_audit.csv` | Reuse as an evaluation target table; keep `retrieval_model_ready=false`. |
| `jdt_integrated_duplicate_evaluation_pairs.csv` | Reuse only for isolated downstream evaluation; respect `evaluation_only=true`. |
| `duplicate_pairs.csv` | Not sufficient for temporal retrieval; current/exported 10,875-link evidence only. |
| `duplicate_pairs_with_families.csv` | Reuse for family structure/descriptive analysis only; family-pair edges must not become independent labels or negatives. |
| `jdt_bug_text_cleaned.csv` | Do not use for prediction-time retrieval or cutoff snapshots. It is current cleaned text, with missing version provenance. |

Existing assignment point-in-time, split, workload, and temporal-recency
datasets are outside duplicate text/relationship scope. They remain reusable
for their originally scoped assignment/recency questions, subject to their
own reported limitations.

## 8. Temporal leakage risks

1. **Future duplicate resolution leakage:** `Resolution=DUPLICATE` and
   `Dupe of` are export-time outcomes and must not be features available
   before the duplicate relation was known.
2. **Future text leakage:** cleaned summaries/descriptions reflect the
   exported current bug text, not a snapshot at each bug or duplicate
   creation cutoff.
3. **Family over-expansion:** union-find family members can include
   relationships observed at later times. Every member is not necessarily
   a valid positive at every query time.
4. **Related-label leakage:** `see_also` entries from the raw history may
   include later cross-references or changes. Their values are not retained
   in processed relationship tables.
5. **Original-existed-only is not relationship-known:** confirming that an
   original bug predates a duplicate only proves referential ordering.
6. **Negative-label leakage:** bugs not observed as duplicate at export are
   not proven non-duplicate at a historical cutoff.
7. **Target/text referential mismatch:** pair audit validation checks bug/text
   referential coverage, not historical snapshot availability.

## Missing timestamps and provenance

The following are genuinely missing:

- Timestamp for the addition, change, or removal of a duplicate link.
- Provenance for the actor or source that established a duplicate relationship.
- A normalized relationship event table for duplicate and `see_also` links.
- Old/new target IDs for `see_also` relationship changes.
- `see_also` semantics and whether entries are directed or bidirectional.
- Historical summary and description values.
- Historical text change old/new values and exact event timestamps in processed
  artifacts.
- A text snapshot key tying a bug to a known-as-of timestamp.
- Defensible negative/related labels and a labeling policy.
- A complete relationship-history replay pass with coverage/exclusions.

## Relationship classification limitations

There is no existing reliable basis to classify:

- duplicate versus merely related
- duplicate versus blocks/depends-on
- bidirectional versus directed `see_also`
- added versus removed versus unchanged relationship
- relationship active versus historical-only at a cutoff
- duplicate family edge validity at a historical timestamp

Treating every `see_also` entry as related or duplicate would be invented
semantics. Treating no `see_also` entry as negative would be an invented
absence label.

## Whether further extraction is justified

**No further extraction is justified under the current objective as written.**

The next valid decision gate is a requirement decision: if the project
explicitly needs historical duplicate/related retrieval, then only a bounded
raw extraction and validation program should proceed after approval.

At minimum, that extraction would need to prove:

1. Timestamped duplicate link event or resolution transition.
2. Timestamped `see_also` old/new relationship values and semantics.
3. Timestamped summary and description old/new text values.
4. Bug creation time and text snapshot boundaries.
5. Relationship event ordering and removal/reversal behavior.
6. A label policy that distinguishes duplicate, related, and negative.

No raw scan, script execution, or Git data collection is approved or necessary
for this report.

## Estimated processing requirements if raw extraction becomes necessary

Counts below are prior measured evidence, not estimates of newly available
values:

- Prior raw JDT export size: 6,377,569,970 bytes.
- Prior raw-file lifecycle scan: 70.5 seconds on the existing environment.
- Prior derived lifecycle output size: 39,003,900 bytes.
- Existing raw scan read a 63,266-bug export in a streaming pass.
- Existing raw scan recorded 287,917 tracked lifecycle changes.
- Existing raw scan observed 18,337 `see_also` field changes and 21,397
  text-change metadata entries.

Requirements for an approved future extraction would be:

- Modify or add a streaming extraction utility that reads only the approved
  raw fields and writes temporary staging data; do not overwrite existing
  processed outputs.
- Retain exact old/new text and relationship values, event timestamps,
  activity/change indices, and source JSON key-presence state.
- Preserve blank versus missing values; do not impute text or relationships.
- Validate duplicate and `see_also` event chronology against bug creation
  time, relationship removals/reversals, unique bug/relationship keys, and
  text snapshot referential coverage.
- Generate only a separate versioned output after an explicit design approval.
- Estimate storage, runtime, and full row counts only after extraction
  coverage is measured. No unavailable count is claimed here.

## Clear conclusion

The existing JDT processed evidence supports only a small, target-only
historical duplicate positive audit. It does not support:

- known-time duplicate relationship replay
- historical text reconstruction
- reliable `see_also` classification
- defensible negative examples
- leakage-safe duplicate or related-bug retrieval training/evaluation

**Recommendation:** preserve all existing outputs unchanged, preserve
`duplicate_pairs_historical_available.csv` and the 1,810-pair target audit as
target-only evidence, and do not initiate raw extraction or dataset
regeneration until historical relationship events and text snapshots are
explicitly approved requirements.
