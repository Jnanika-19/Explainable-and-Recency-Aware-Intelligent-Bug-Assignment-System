# MEMBER 3 – INTELLIGENT ASSIGNMENT AND SCORING ENGINE

## Project
Explainable and Recency-Aware Intelligent Bug Assignment System

## 1. Responsibilities

Member 3 is responsible for:
1. Recency calculation
2. Workload calculation
3. Cold-start handling
4. Prediction confidence
5. Final recommendation scoring
6. Top-K developer ranking

## 2. Implemented Modules

| Module | File |
|---|---|
| Recency calculation | scoring_engine/recency/recency_calculator.py |
| Workload calculation | scoring_engine/workload/workload_calculator.py |
| Cold-start handling | scoring_engine/cold_start/cold_start_handler.py |
| Prediction confidence | scoring_engine/confidence/estimate.py |
| Final scoring and Top-K ranking | scoring_engine/final_scoring/rank.py |

## 3. Recency Calculation

Recency uses exponential decay:

R = 2^(-days_since_activity / half_life_days)

Default half-life: 1,095 days (distribution-informed provisional value).

Features:
- Timestamp parsing and UTC normalization.
- Recency calculation from timestamps or elapsed days.
- Developer-level and all-developer recency.
- Exclusion of future and same-timestamp activity.

Historical activity uses assignment_time rather than the separate dataset-entry timestamp.

## 4. Workload Calculation

The workload module:
- Counts historical assignment events within a configurable window.
- Uses a default 30-day observation window.
- Excludes future events and the target bug.
- Includes eligible developers with zero recorded assignments.
- Normalizes workload using the median activity of developers with positive assignment counts.

Workload pressure:

assignment_count / (assignment_count + reference_median)

Workload suitability:

1 - workload_pressure

Zero recorded activity is represented as unavailable evidence, not proof of zero actual workload.

Limitation: This is a historical assignment-activity proxy. It does not measure current unresolved bugs or live developer availability.

## 5. Cold-Start Handling

Minimum historical assignment threshold: 5.

Developers are classified as:
- sufficient_history
- limited_history
- no_assignment_history

The module:
- Uses historical events strictly before prediction time.
- Excludes the target bug.
- Evaluates component evidence for developers with limited history.
- Identifies when additional external evidence is required.
- Produces a cold-start assessment for eligible developers.

## 6. Prediction Confidence

Confidence is an evidence-aware heuristic, not a calibrated probability.

It combines:
- Ranking separation.
- Historical verified bug evidence.
- Component assignment evidence.
- Similar-bug evidence.

Formula:

0.50 * ranking_separation_score + 0.50 * evidence_strength_score

Confidence levels:
- High: score >= 0.75
- Medium: score >= 0.45
- Low: score < 0.45

Cold-start or unsupported recommendations are restricted to low confidence and may require manual review.

Output includes confidence level, confidence score, ranking margin, evidence strength, evidence details, manual-review requirement and explanatory reasons.

## 7. Final Recommendation Scoring

The final scoring module combines normalized ML ranking and workload suitability.

Final Score = 0.90 * normalized ML rank + 0.10 * workload suitability

Implementation:
- ML margins are normalized within the candidate set.
- Normalized ML scores are not probabilities.
- Missing workload evidence receives a neutral score of 0.50.
- Developer ID provides deterministic tie-breaking.
- Top-K recommendations are returned.
- Global recency evidence is attached for explainability but is not counted again in the final ranking formula.

## 8. Testing and Validation

Latest complete test result:
- 100 passed
- 15 subtests passed

Tests cover recency calculations, timestamp boundaries, workload normalization, cold-start classification, confidence estimation, final scoring and ranking.

A previous end-to-end Member 3 validation using bug 308612 processed 79 developer candidates and produced five final recommendations with confidence and manual-review information.

## 9. Known Limitations

1. Workload is based on historical assignment activity, not actual unresolved workload.
2. Confidence is heuristic and not statistically calibrated.
3. The 1,095-day recency half-life is provisional.
4. Historical data cannot establish current developer availability.
5. Full API integration with the newer Phase 4 recommender remains to be verified by the team.

## 10. Integration Handoff

Expected recommendation evidence includes:
- days_since_last_activity
- days_since_last_component
- historical_verified_bug_count
- verified_component_assignment_count
- similar_bug_count
- cold_start

The receiving application should preserve these evidence fields and attach Member 3 scoring, workload, cold-start and confidence information to the final recommendation response.

Member 4 is responsible for backend, frontend and database integration.

## 11. GitHub Information

Repository:
Jnanika-19/Explainable-and-Recency-Aware-Intelligent-Bug-Assignment-System

Branch:
member3-ml-integration

Latest pushed commit:
3288e54

Commit message:
Add global recency evidence to Member 3 scoring

## 12. Completion Status

Member 3's six core responsibilities have been implemented and tested.

The remaining work involves handoff and integration verification with the other team members. Further code changes should be made only when an actual integration defect is identified.
