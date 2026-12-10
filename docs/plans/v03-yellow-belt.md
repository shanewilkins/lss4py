# 0.3 Yellow Belt workflow and delivery plan

Updated 2026-12-04. This is the implementation queue for the
[roadmap's 0.3 gate](../roadmap.md). [Current status](../STATUS.md) separates
published behavior, unreleased additions and parked work.

## Scope decision

The five analytical workflows below and their shared Riverside acceptance
journey are the 0.3 delivery scope. The
[book's Yellow Belt workflow contract](yellow_belt_workflow_contract.md) supplies
the chapter sequence, learner inputs and portfolio acceptance criteria. Book,
course/data, FLO and instructor deliverables are tracked here as dependencies of
the teaching milestone. LSS4PY owns the analytical interface, result evidence,
wheel and its part of the shared verification.

Taguchi quality loss is explicitly outside Yellow Belt. Preserve its existing
kernel, exports, typed results, bundle handling, plotting, tests and R fixtures
as parked unreleased work in progress. Do not continue that investigation or
make its completion a 0.3 gate. UR-027/TR-026 remain later product requirements
without a committed release.

## Workflows and acceptance deliverables

| Workflow we are teaching | Required LSS4PY support and reviewable deliverable |
| --- | --- |
| **Prepare evidence → define a cohort → calculate process measures** | Supported paths from Polars tables to elapsed-time, deadline, first-pass-yield and route-specific rolled-yield calculations. Keep denominator populations, exclusions, unfinished cases and units explicit. Retain prepared/intermediate tables and source keys so a learner can hand-check the result. |
| **Describe → stratify → visualize** | Counts, proportions, mean, median, SD, quartiles/IQR and percentiles; inputs or helpers for histograms, Pareto charts, scatterplots and time-ordered displays. Declare percentile conventions and return inspectable intermediate tables. Preserve group identity, ordering and missingness so pooled summaries do not conceal population changes. |
| **Specify a null model → enumerate/simulate → interpret** | Lady Tasting Tea plus repeatable sampling/randomization examples. Show the null model, statistic, enumeration space or sampling procedure, seeds, assignments and calculated results. Separate exact enumeration from simulated estimates and state the tail/counting convention and finite-simulation limitations. |
| **Estimate → compare → assess practical importance** | Confidence intervals and introductory one-sample, paired and independent-sample t workflows using established statistical implementations. State input requirements, estimand/design, effect estimates and limitations, with interpretation against an operational threshold. Keep matched-pair identity and exclusions inspectable; do not infer causality or automatic method suitability. |
| **Read process behavior over time** | Produce instructor-reviewed control-chart examples with explicit baseline, subgrouping, limits and signal rules. Retain the ordered data, baseline/phase identity, limit method and flagged observations so instructors can verify the chart. Learners interpret supplied charts; independent chart selection remains later work. |

The complete deliverable is a small, runnable set of Yellow Belt investigations
with visible input, calculation, output and interpretation, demonstrated in the
intended notebook workflow and from an installed wheel. Riverside supplies the
process case; Lady Tasting Tea and sampling/randomization are separate teaching
investigations. Do not force every method into one dataset or project.

## Audit baseline

The 2026-11-28 audit at source revision `7015015` passed 2,767 tests with five
expected failures for model-driven wait time and process-cycle efficiency. All
three local Riverside archive checksums matched the course stage index. In the
initial archive, referral `RV2-0002006` ran from January 1 to January 3, 2025,
with administrative completion event `EV00013211`. Polars date subtraction
followed by `describe` reproduced two calendar days. The full extract contains
102,187 referrals, with 85,174 recorded completions and 17,013 without a
recorded completion. These are extract-wide audit counts. Chapter 24 still
needs its own eligible cohort and follow-up rules.

The course's installed 0.2.0 rejected the FLO 0.5.0 generic starter export.
The local 0.2.2 release wheel accepted it with an explicit step mapping. Both
releases declare Python 3.14 support. The course and optional workbook target
Python 3.15. The installed course environment imported 0.2.0 under 3.15.
At the time of the audit, the generic starter was the verified projection
fixture, and declared runtime support and the joint course rerun were open.

### 2026-12-01 smoke check and boundary verification

The current course checkout now pins LSS4PY 0.2.2. A fresh locked Python 3.15
learner environment ran the Riverside smoke check and the prepared marimo
notebook. The check reproduced the introductory two-day referral and the
three AP17 hand checks (0 days, 6 days, and one unresolved). It exported the
worked referral model and both SVG views, saved a source-linked observation
table and Box 3 reference, and verified a clean regeneration against the
saved evidence. The published 0.2.2 wheel declares Python 3.14 support. The 0.3
candidate declares Python 3.14 and 3.15 support, and CI and release workflows
verify the same wheel on both. The learner environment stays pinned to 3.15.
The SPPM render passed visual inspection. Long labels overlap in the FLO 0.5.0
swimlane render, which still needs print verification after a renderer fix.

A replay of the investigation extract left all 547 late-recorded completions
unresolved at the initial cutoff and visible by the investigation cutoff.
Regression checks cover duplicate and conflicting records, missing model
steps, stale revisions, changed evidence bytes, and the supplied packet
practice routes. The standard completed route gives stage first-pass counts
4/6 and 5/6, a stage product of 5/9, and observed end-to-end first-pass success
of 3/6. The unresolved packet remains in the practice inventory. The existing
binary-funnel API now returns the completed count with its endpoint fraction.
The December 2 route-yield slice adds the reusable
[`route_yield` contract](../defect-yield.md#first-pass-and-rolled-yield-by-route),
installed-wheel checks for the pinned fixture, and a Box 3 marimo companion.
The course checker retains its independent reference calculation.
The [deadline follow-up slice](../deadline-followup.md) adds calendar-date
classification and a Box 3 companion with six synthetic referrals and a
2/3 mature, evaluable miss fraction. The course still needs to confirm the
operational Riverside target and coverage before applying the measure to
the full cohort. Full teaching acceptance remains open.

### 2026-12-03 Box 3 summaries and displays

The Riverside course companion uses the pinned initial extract and new
referrals ordered January through November 2025. It retains 90,751 eligible
referrals, including 75,930 with a recorded completion and 14,821 unresolved.
The pooled observed median is 3 calendar days and P90 is 10. The export
includes pooled and 27 specialty summaries, whole-day histogram bins, monthly
medians and counts, and the complaint Pareto. The complaint denominator is
3,423 recorded complaints from the initial extract. The largest theme accounts
for 26.6% of that denominator.

An independent CSV calculation checked all specialty and monthly results,
histogram counts and complaint shares. Two runs in the locked learner
environment generated identical evidence ZIPs with chart inputs, SVGs and
source fingerprints.

### 2026-12-03 null-model and sampling exercise

The course's Lady Tasting Tea notebook enumerates 70 equally likely sets of
four labels. The observed perfect score has one outcome in the upper tail,
for an exact probability of `1/70`. The notebook compares two PCG64 seeds at
100, 1,000 and 10,000 draws and exports every assignment ID in draw order.
The evidence records the null, score, tail, seeds and software versions.
Combinatorial counts and SciPy's hypergeometric tail verify the exact result.
The notebook also includes a checked standard-normal tail example. The learner
can reopen and run the investigation in the locked course environment.

### 2026-12-04 Riverside interval and t-comparison workbook

The course workbook uses constructed referral-owner lookup records for
one-sample, paired and independent Welch comparisons. It shows source
records and matching, outcome quality, effect directions, intervals,
p-values and sample-size effects on precision. The paired exercise retains
one difference per coordinator and counterbalances packet and view order.
The estimated saving is 20.75 seconds, with a 95% interval from 15.27 to
26.23 seconds that straddles the 20-second teaching threshold.

The worked calculations use `mean_confidence_interval` and explicit SciPy
t procedures. Independent arithmetic checks the effects, standard errors,
degrees of freedom, intervals and p-values. The downloadable study evidence
includes the protocol, source records and results for the locked learner
environment. The existing nonrandom operational pilot remains the transfer
discussion for interpreting the limits of those results.

### 2026-12-04 Riverside monitoring workbook

The course companion supplies two constructed chart-reading exercises. The
X-bar/R exercise uses five lookups per session and freezes the Phase I
limits. The p-chart exercise pools the Phase I numerator and denominator and
uses each week's mature, evaluable denominator to set its limits. The
two-calendar-day threshold applies to the teaching fixture. Both exercises
preserve gaps and flag only points strictly outside their limits.

Independent tests verify the calculations, the expected signals and gaps,
and the limits after Phase II outcomes change. The evidence ZIP contains the
inputs, ordered chart points and limit flags, baseline IDs, SVGs, and hashes.
Student and instructor beta review is pending with the course owner. Using
the p chart operationally still requires confirming the outcome threshold,
eligible coverage, and a comparable baseline for the Riverside pilot.

### 2026-12-04 Box 3 timed observations, defects and print evidence

The January practice packet companion retains all eight packet boundaries
and explicitly identifies the two timed packets and the six inspected
standard-route packets. OBS-01 and OBS-03 have 9 and 23 minutes of recorded
touch time. Their pooled process-cycle efficiency is 12 value-adding
minutes over 120 elapsed minutes, or 10%, under the supplied classroom
convention. The first-inspection exercise retains four defects across six
packets and 18 opportunities, giving 0.667 defects per unit and approximately
222,222 defects per million opportunities.

The December initial-extract workbook adds a scatterplot of eligible
daily order volume and mean elapsed time among recorded completions. The
334 daily records retain completion coverage and distinguish weekdays from
weekends. The practice packet metrics use the January observations and their
own denominators.

The course's AP17 intake model revision 1.1 shortens labels for print and
retains step IDs, roles and routes. Both letter-page views and the portable
JSON regenerate from the model. The January observations remain linked to
their own practice records. The real-pilot deadline and integrated teaching
acceptance remain open.

### 2026-12-04 API guide

The [practitioner API guide](../api.md) maps common questions to functions,
result types, and the fields or tables to inspect next. It includes runnable
examples, yield denominators, the documented grouped-summary return type,
plot imports, and examples of the published and 0.3 checkout surfaces.

### 2026-12-04 Downstream package release

[0.2.3](../releases/v0.2.3.md) makes the current library APIs available for
downstream pins. The 0.3 teaching gate still requires the course's locked
installed-wheel rerun, integrated evidence, and student and instructor review.

### 2026-12-04 FLO 0.5.1 compatibility

The bridge accepts the exact 0.5.1 producer version under the same portable
exchange schema as 0.5.0. It retains the actual producer version, restores
legacy projections, and preserves the meaning of empty structured rework
objects and first-class value classifications.

The Riverside rehearsal used the course's locked Python 3.15 learner
dependencies with two local wheels substituted. The FLO 0.5.1 wheel was built
from FLO commit `84fc6e59ee4b5dcd69164fdde6964794dbbe52da`, which includes
the swimlane fixes. Its package version was set in an isolated source copy
and built with the pinned elkjs 0.12.1 runtime. The LSS4PY candidate kept
0.2.3 package metadata locally. Public LSS4PY 0.2.3 rejected the candidate
FLO export as an unsupported producer version.

With both candidate wheels installed, the course's `scripts/check_yb_journey.py`
ran on the pinned Riverside 2.0.0 initial archive through December 31, 2025.
The two-day introductory check and the AP17 checks of zero days, six days,
and unresolved matched the released baseline. The two completed AP17
observations had a mean of three calendar days. The portable export, step
mapping and rework payload matched the 0.5.0 baseline, with distinct exact
producer versions in provenance. The `--verify` rerun accepted the saved
`box3-evidence.json` and its linked observation CSV. Both printed SVGs were
reviewed. The candidate kept the declared swimlane names and wrapped the
original long AP17 labels. A separate check of the book's display-only timing
profiles produced no `timing-invalid-duration` diagnostics.

FLO and LSS4PY release owners still need to publish the compatible wheels.
The course owner can then update the learner lock and repeat the smoke check
from the published artifacts.

### 2026-12-10 published FLO 0.5.1 verification

The LSS4PY integration extra now pins published FLO 0.5.1. The installed-wheel
ecosystem tests passed on Python 3.14 and 3.15. The Riverside Box 3 journey passed
on Python 3.15 with the locally built LSS4PY wheel and published FLO 0.5.1,
including the saved-evidence verification rerun.

## Remaining work, in order

| Work item | Lead and required acceptance | Engineer-days |
| --- | --- | ---: |
| **1. Align and verify the learner environment (YBW-01)** | Course and LSS4PY. Use the locked 3.15 learner environment with FLO 0.5.0. Verify the same LSS4PY release wheel on 3.14 and 3.15. Update the course and workbook to the published wheel that declares 3.15 support. In a fresh learner environment install that exact wheel, verify imports and JSON projection, and run the documented prepare and marimo launch commands with recovery instructions. | 2–3 |
| **2. Deliver the Riverside Box 3 journey (YBW-02/03/04/05)** | Course/data leads cohort and notebook work, FLO leads the model/export, and LSS4PY verifies analytics and evidence. Pin OPS-I, select the denominator and observation cutoff, and join to the first recorded administrative completion with deterministic handling of same-date events. Retain a row per referral, the selected event ID, eligibility, recorded completions, exclusions and unresolved cases. Derive calendar-day durations on Polars Date columns, then run released `describe` on a collected table. Independently reproduce the two-day hand check and cohort counts. Validate a revisioned Riverside FLO source with stable step IDs, roles, handoffs, branches, parallel work and clarification/rework. Verify portable JSON, explicit activity mapping, SVG for notebook and print, and the labeled observation table and A3 reference together. Include the completed observed touch-time/PCE exercise in the integrated learner rerun, with its explicit value-add inputs and denominator. | 4–7 |
| **3. Close deadline and route-yield gaps (YBW-03)** | LSS4PY and course/data. Verify the operational deadline clock, eligibility and coverage in the course before applying the new `deadline_followup` path to a full cohort. Use `deadline_performance` for the existing complete numeric fixed-deadline case. Build the packet-check fixture and a reusable first-pass and route-specific rolled-yield path. Define route membership, stage entrants, conditional denominators, retries and incomplete follow-up. Keep stage and route counts and case-level exclusions inspectable. Independently check branches, repeated attempts, unfinished and empty populations, and distinguish a stage-product estimate from observed end-to-end first-pass success. Include the completed `process_yield` DPU/DPMO example in the exact-wheel rerun, with its declared units and opportunities. | 3–6 |
| **4. Deliver checked summaries and displays (YBW-03/06)** | Course and LSS4PY. Use `describe` and `distribution_profile` for descriptive and histogram results, Polars for categorical counts and denominators, and Matplotlib for Pareto, scatter and time-ordered displays. Check sample SD, the chosen quartile/percentile convention, missingness, strata and pooled comparisons. Export the chart inputs with group, order, units and source references. Inspect the labeled artifacts. | 2–4 |
| **5. Deliver null-model and sampling examples (YBW-07)** | Course with LSS4PY verification. Use plain Python for exact Lady Tasting Tea enumeration and NumPy/SciPy for standard-normal calculations and seeded sampling/randomization. Keep the assignment space, statistic, tail and counting convention, generator, seeds and sampled assignments visible. Verify the exact answer independently and demonstrate finite-simulation variation and repeatability. | 1–2 |
| **6. Deliver introductory interval and t workflows (YBW-08)** | Book/course supplies reviewed STUDY designs. LSS4PY and course verify `mean_confidence_interval` and explicit SciPy paths for one-sample, paired and independent tests and mean-difference intervals. Retain pair IDs, target, units, eligibility/exclusions, confidence level, alternative, variance policy, sample sizes, effect estimate, interval and test output. Verify reference answers, invalid/degenerate inputs and interpretation against a practical threshold. Keep the nonrandom operational pilot separate from the controlled teaching designs. | 2–4 |
| **7. Deliver instructor-reviewed monitoring (YBW-06/10)** | Instructor and course supply the operational and X-bar/R examples. LSS4PY verifies the existing Phase I/frozen Phase II MR(2) path where applicable, and a reviewed reference calculation supplies X-bar/R. Retain time order, subgroup and baseline identity, limits, rules and flags. Independently verify the calculations, fixed-baseline behavior, incomplete-data handling and the rendered chart. | 2–4 |
| **8. Verify integrated delivery and release (YBW-10)** | LSS4PY and course. Run the investigations and regeneration script from the exact installed wheel and locked learner environment. Verify the results, intermediate tables, IDs, source hashes, exclusions, evidence links, notebook and print artifacts, and required error recovery. Record interfaces, versions, dependency owners, launch commands and confirmation dates. Run applicable quality/security/build/metadata and installed-wheel gates, reconcile traceability, and complete release notes, migration and publication/index verification. Track inherited White Belt Chapter 9 acceptance separately under UR-046/TR-045. | 2–4 |

Start with items 1 and 2. The environment and first elapsed-time Box 3
milestone are **6–10 engineer-days**. The technical delivery estimate is
**18–34 engineer-days**, including the notebook and verification work above.
It assumes explicit SciPy t procedures, a checked X-bar/R reference
calculation, and a labeled observation table alongside the model. If native
LSS4PY t procedures and X-bar/R both become required, budget **6–12 additional
engineer-days** for typed results, validation and reference testing.

## Shared teaching dependencies

The audit provisionally budgets **20–40 person-days** for additional book and
course/data evidence authoring, chapter work and learner review. Technical
integration and notebook checks are included in the table above. External owner
commitments are awaiting confirmation in the book contract.

- **Chapters 19–24 (YBW-02/03/04/05/06/09):** Confirm the stakeholder, Kano, messy-export, and approval materials against
  the taught outcomes. The course now has the packet-check fixture, timed
  observations and the Riverside model with verified current-state exports.
  Review those artifacts and the repair exercise in the integrated journey.
- **Chapters 27–29 (YBW-06/07/08):** Keep OPS-U a separate dated release and
  supply the cause-investigation materials, TEA teaching artifact and reviewed
  controlled-study fixtures for the supplied t designs.
- **Chapters 30–33 (YBW-05/06/09/10):** Supply the separately revisioned proposed
  FLO model, current/proposed views, pilot protocol and implementation record,
  business/risk/stakeholder and 5S examples, and the dated OPS-F extract. Provide
  instructor-reviewed charts, safeguards, a control plan and an owned work
  instruction.
- **Chapters 34–35 (YBW-10):** Deliver the reviewable nine-box Riverside A3
  package and a separate inventory/ordering capstone with staged inputs,
  starter files, authority and intervention rules, checked outputs, rubric and
  feedback. Verify practice and transfer at the level required by the
  [shared acceptance criteria](yellow_belt_workflow_contract.md#shared-acceptance-evidence).

## Integration context: FLO responsibilities

FLO owns the describe/validate/render/revise example's native model authoring,
validation and rendering, attachment/display of model evidence, and readable
current/proposed process-model exports. LSS4PY owns its bounded analytical
projection, calculations and result/evidence contracts. Reuse the documented
[exchange](../ecosystem-integration.md) and
[FLO-backed example](../flo-book-workflow.md).

Keep observations, modeled/estimated/synthetic values and unknowns distinct.
When a LSS4PY calculation consumes model-related data, retain units, observation
counts, sources, population and explicit mapping. Unknown must not become zero.
Parallel effort is not elapsed time; exclusive routes are not all traversed by
one case; rework occurrences must not be silently counted once or twice. These
are relevant analytical boundaries, not a mandate to implement FLO's diagram
comparison or a general graph-total engine. Unsupported totals stay unavailable
with a reason. Current documented measured overlays remain unsupported; separate
labeled observed summaries must not be described as working overlays.

## Requirement traceability and explicit deferrals

| Workflow / retained obligation | Requirement families and release treatment |
| --- | --- |
| Process measures and explicit cohorts | UR-001–005/UR-014–016/UR-022/UR-047–049; TR-001–005/TR-013/TR-046, with TR-040–044 retained for the specific book fixture. Existing Satisfied rows cover their recorded slice; they do not establish acceptance of new route-specific Yellow Belt cases. |
| Descriptive, stratified and visual evidence | UR-004/UR-029/UR-030/UR-041; TR-009/TR-022/TR-032/TR-035. 0.3 owns the taught summary/Pareto/display slice; broader multimodality, violin and contingency-analysis families remain later completion. |
| Null-model and reproducible sampling examples | UR-007/UR-045; TR-012/TR-033/TR-037. Transparent supplied examples and independent reference answers satisfy this slice without committing to a DOE or simulation framework. |
| Introductory interval/t comparisons | UR-008/UR-021/UR-038; TR-028. Bounded 0.3 slices cover the specified supplied designs and effects; full parametric/nonparametric portfolios, multiplicity workflows, independent design/method selection and DOE remain v0.4/v0.5. |
| Instructor-reviewed charts | UR-010/UR-025/UR-029; TR-024/TR-032. Support production/verification of supplied teaching charts in 0.3. Full chart selection, broader chart families and rule engines remain v0.4/v0.5; existing MR work is retained. |
| Cross-cutting evidence and delivery | UR-005/UR-007/UR-012/UR-016/UR-033; TR-007/TR-009/TR-011/TR-012/TR-019/TR-020/TR-033/TR-038/TR-046. Retain result restoration, provenance and applicable backend/installed-wheel checks. |
| Taguchi quality loss (UR-027/TR-026) | Parked unreleased WIP, outside Yellow Belt; no committed later release. Preserve implementation, tests and R fixtures without further feature investigation on this path. |
| Other former 0.3 feature gates | Full R map/fishbone parity (UR-019/UR-020), composed capability figures (UR-024), extra diagnostic families (UR-030/TR-022) and persistent control-plan services (UR-044/TR-036) are not prerequisites for the five workflows. Full acceptance remains v0.5; existing work is retained. |

The milestone claim is support for these five declared Yellow Belt analytical
workflows, not completion of every broader requirement or R compatibility family.
Cross-release families remain Partial/Planned until their full criteria are met.
This is an explicit release-scope revision; it does not claim full-family Must
acceptance or mark a family Satisfied from planning text.

## Completion rule for changes

Preserve existing source, tests and fixtures. Select the established primitive
and input/design/missingness/unit/identity policies before coding. Follow accepted
ADR-0020/0021/0023/0026/0028 boundaries. New package behavior needs typed
results/restoration where applicable, guidance and actionable errors, positive/
invalid/boundary and independent numerical evidence, supported eager-backend
parity with PyArrow, and applicable installed-wheel checks. Rendering consumes
results or explicit governed inputs without hidden estimation and needs actual
artifact inspection when changed. Run the locked R verifier if R evidence changes.
Dated source checks do not establish new release or book acceptance.
