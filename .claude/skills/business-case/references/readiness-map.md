# The readiness map

The readiness map is the standing output of this skill. It records, for every field of the
business case, what the documents received so far give, where that content comes from, how
complete and how reliable it is, and what is still missing; then who produces the missing
content and by when. `scripts/readiness_map.py` turns that record into a score out of 100, a
list of blockers and a dated plan, and writes the page. Every run of the skill ends with a
fresh page, so the project manager always sees the same three things: where the case stands,
what to work on, and by when. The examples use the sample Helios project (a fictional customer
self-service portal used throughout this catalog).

**Gate names differ.** Where an outline is approved at "Gate 0" and the business case at
"Gate 1", Gate 1 is the check `project-initiation` calls the initiation gate. Use your
organization's names on the map.

## The rule: nothing is invented
The map and the business case hold only what a source gives. A source is one of:
- a document the user provided (the outline, a report, a quote, an earlier case);
- a named person's statement, recorded with the name and the date;
- desk research, with each figure's source and date (`options-research.md`);
- the output of another skill or script run on the user's data.

Every source is listed under `documents` with an id, and every field rated above "missing"
cites at least one of them. The script refuses a field that has content and no source. When
the documents are silent, the field is rated missing and the gap goes on the plan. A plausible
number is not a source: do not estimate, round up from memory, or carry a figure over from
another project.

## The loop
1. **Take in.** Ask for the outline approved at the earlier gate and anything else that
   supports the case. On a later run, ask for the previous map and the new documents.
2. **Map.** Place each piece of content in the field it belongs to. Paraphrase it under
   `have` and cite it under `from`.
3. **Rate** every field for readiness and quality, list what is missing and any quality issue,
   and name the deliverable that will produce the rest.
4. **Plan.** Put the deliverables on the weeks before the gate, each with an owner.
5. **Render.** Run the script. Read out the score, the blockers, the points to act on and the
   plan, and give the page to the project manager.
6. **Work the plan,** with the team and with the other steps of this skill.
7. **Run again** when new content arrives. The page shows the new score, what moved since the
   last run, and the updated plan.

## Ratings
| Readiness | Meaning | Counts |
|---|---|---|
| Covered | Enough to draft the field now | 1.0 |
| Partial | Real content exists and key parts are missing | 0.6 |
| Thin | Mentioned or implied only | 0.3 |
| Missing | Nothing usable yet | 0 |

| Quality | Meaning | Counts |
|---|---|---|
| Sound | Measured, sourced or validated by its owner | 1.0 |
| Unverified | Stated, with no measure, source or validation behind it yet | 0.8 |
| Weak | Contradictory, out of date or not credible; the issue is named | 0.5 |

Write `missing` as short, checkable items ("a measured baseline for every KPI", not "more
detail"). Write `issues` for quality problems: two figures that disagree, a number with no
basis, a date that has passed, a claim only a vendor makes.

## The score
- A field earns `weight × readiness × quality`. The score is the points earned as a share of
  the points available, out of 100.
- **Weight 2** marks a decision-critical field: the options, their costs, the effect on the
  benefits, the selection criteria, the recommended solution, the baseline and target of the
  benefits, the risks, the timeline and the budget. The template sets these; change them to
  match what your approvers decide on.
- **Completeness** is the share of content present; **evidence** is how reliable that content
  is. A case can be complete and still score low if little of it is verified.
- A **blocker** is a decision-critical field that is thin, missing or weak.
- **Verdict:** ready for the gate at 85 with no blocker; nearly ready at 85 with blockers;
  a draft from 60; early below that. Set `ready_at` and `draft_at` in `meta` to change them.

The score measures the case against its template. It does not say the project is a good
investment; the appraisal does that.

## The plan
Each deliverable has a week (and a span if it takes several), an owner, a status (not started,
in progress, done), an effort size and, where it matters, the deliverables it depends on.

| Effort | Meaning | Indicative days |
|---|---|---|
| Light | Mostly reformatting and validating what exists | 1 to 2 |
| Medium | Analysis to add on an existing base | 3 to 5 |
| Heavy | New work that needs workshops or data collection | 6 to 10 |

With `week1_starts` the script gives every deliverable a due date (the Friday of its last
week). It then reports:
- the **points** each open deliverable can still add to the score, which is the order to work in;
- the work left in person-days, and the days between the last deliverable and the gate;
- **flags:** a week with more work than `capacity_days_per_week`, a deliverable due after the
  gate or before something it depends on, one that is overdue, and a field whose deliverables
  are all done while it is still short.

For a plan with more dependencies than this, sequence it with `project-schedule`.

## Checking the fit
A deliverable with no section of its own in the business case has nowhere to land (mark it
`own_section: false` and say where it surfaces): decide whether it gets a slide, an appendix
or stays a working paper. A field with no deliverable has nobody producing it: give it a home.
The page lists both.

## The data
Start from `assets/readiness-data-template.json`, which holds the 32 fields of the gate deck
and a default list of 14 deliverables.

| Key | Content |
|---|---|
| `meta` | Project, title and lede, the two gates, `target_date`, `assessed_on`, `assessed_by`, `week1_starts`, `weeks`, `capacity_days_per_week`, the thresholds, and the notes on method and limits |
| `documents` | Every source: `id`, `name`, `date`, `note` |
| `points` | The five to seven points to act on: `title` and `text` |
| `deliverables` | `id`, `name`, `group`, `week`, `weeks`, `owner`, `status`, `depends_on`, `readiness`, `effort`, `have`, `from`, `missing`; `own_section: false` with `surfaces` and `suggestion` when the template has no section for it |
| `sections` | Each with `ref`, `name` and `fields`: `id`, `name`, `weight`, `readiness`, `quality`, `have`, `from`, `issues`, `missing`, `produced_by` (deliverable ids), and optionally `draft` (the text for the business case) and `suggested_home` |
| `history`, `computed` | Written by the script: one entry per run, and the score, blockers, plan and changes |

## Running it
From the repository root:

```bash
python .claude/skills/business-case/scripts/readiness_map.py my-readiness.json --html business-case-readiness.html --data-out my-readiness.json --draft business-case-draft.md
```

- The page carries its own data. To run again, give the script the previous page or the JSON,
  after updating it with the new content and the new `assessed_on` date.
- `--draft` writes the business case as it stands: each field's content with its source, and
  what is still to complete. Missing fields stay marked missing.
- Exit code 1 lists what fails a check (a rating that is not one of the allowed values, an id
  that does not exist, content with no source) and writes nothing. Fix the data and run again.

## Reading the result with the project manager
- **The score and the verdict** say how far the case is from the gate; the change since the
  last run says whether the work is moving it.
- **The blockers** are what the approvers will stop on. Close them before polishing anything.
- **The points per deliverable** say where the next day of work pays most.
- **The flags** say where the plan does not hold: too much work in a week, no slack, a
  dependency in the wrong order.
- **Quality issues** are as important as gaps: an unsupported figure in a decision-critical
  field is a blocker even when the field looks filled.

## Worked example (Helios)
`assets/readiness-data-sample.json` and `assets/readiness-map-sample.html` show the second run.
- **Run 1, 2026-02-16.** One source: the two-page outline approved on 2026-02-13. Score 34.
  The outline covers the problem, the objective and the target; the options, the costs and
  the plan are thin or empty; three figures are rated weak because nothing supports them.
- **Run 2, 2026-03-02.** Five more sources after two weeks of work: the monthly ticket
  reports, the stakeholder interview notes, the options long list from the desk research, the
  current-systems note and the draft benefits register. Score 50, up 16; sixteen fields moved
  up. Six blockers remain, and the page flags weeks 3 and 4 as holding more work than the
  team has, with no slack before the business case is due on 2026-03-20.
