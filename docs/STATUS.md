# Current status and continuation

Updated 2026-12-04. Start here for the implemented state; use the
[0.3 checklist](plans/v03-yellow-belt.md) for the remaining work and acceptance
criteria. The [roadmap](roadmap.md) owns release scope and the
[requirement catalogs](requirements/README.md) own status and criteria.

## Package releases and teaching acceptance

[0.2.4](releases/v0.2.4.md) updates the optional integration to FLO 0.5.1.
The Riverside Box 3 rehearsal passed with the release candidate on Python 3.15.

[0.2.3](releases/v0.2.3.md) packages the current analytical work for downstream
use on Python 3.14 and 3.15. It adds moving-range charts with frozen Phase II
limits, composed capability studies, route-specific first-pass yield and
calendar deadline follow-up. Use the [API guide](api.md) to choose a method.

[0.2.2](releases/v0.2.2.md) introduced the canonical Polars/private Pandera
boundary for supported eager analytical inputs. Earlier verification records
identify the source and artifact they tested.

## Verified baseline

The [2026-11-05 code review and completion addendum](assessments/code-review-2026-11-05.md)
record the three corrected chart/integrity defects and closure of all five review
recommendations. The follow-up source suite passed 2,708 tests with five expected
failures and 96.07% statement coverage. The wheel stages passed 34 base, 46
pandas, 48 storage and 62 ecosystem tests. These are dated verification results,
not a promise that later edits have passed the same checks.

Completed review follow-through includes genuine mixed-backend study comparisons,
independent chart scaling/translation properties, malformed nested evidence
rejection, an installed composed-study journey and a runnable
[monitoring example](../examples/yellow_belt/monitoring.py).

## Next work

Start with the [0.3 analytical workflow plan](plans/v03-yellow-belt.md#remaining-work-in-order).
The maintainer's five LSS4PY workflows define the remaining gate:

1. Prepare evidence, define cohorts, and calculate elapsed time, deadlines, FPY
   and route-specific RTY with explicit denominators/exclusions/unfinished cases.
2. Describe, stratify and visualize using inspectable tables and declared
   summary/percentile conventions.
3. Specify null models, enumerate/simulate and interpret Lady Tasting Tea and
   repeatable sampling/randomization examples with visible seeds and assignments.
4. Estimate and compare through intervals and introductory one-sample, paired and
   independent-sample t workflows, including effects and practical importance.
5. Produce instructor-reviewed control-chart examples with explicit baseline,
   subgrouping, limits and rules. Learners interpret supplied charts;
   independent chart selection remains later work.

The 2026-11-28 audit mapped these investigations to existing APIs and recorded
2,767 passing source tests with five expected failures at revision `7015015`.
The 0.2.4 package enables the FLO 0.5.1 downstream pin update. The course needs a
fresh locked rerun with the installed wheel, a verified Riverside Box 3 and A3
handoff, and student and instructor acceptance.

Taguchi quality loss remains parked outside the Yellow Belt and 0.3 gates.
The 0.2.3 distribution contains the experimental code and exports.
UR-027/TR-026 retain their later acceptance criteria.

Existing MR/capability and other analytical work is retained. Broad inference/SPC
portfolios, full capability presentation, persistent control plans and full R
map/fishbone parity are not extra gates. Requirement families remain Partial/
Planned until their own full acceptance is met.

The White Belt preview and all 39 reconstructed orders are implemented and tested
from wheels. **Book deployment remains recorded as unverified:** confirm the
sibling book's ordinary published-package dependency/lockfile and render Chapter 9
against the pinned answers before closing UR-046/TR-045. No local-source override
or new analytics is required for that deployment step.

Completed implementation plans, release notes and assessments remain historical
records. Their old pending tasks and test counts are not the current work queue.
