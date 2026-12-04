---
name: business-case
description: >-
  Builds and scores the investment case: maps the outline and supporting documents onto
  the business case and outputs a readiness map with a score out of 100, the gaps and a
  dated plan (readiness_map.py); researches options; appraises NPV, IRR and payback
  (roi_npv.py). Use when building, checking or re-running a business case, or comparing
  options.
metadata:
  version: 1.3.0
  category: artifact
  phase: initiation
  related: [project-initiation, project-closure, cost-management, project-charter, project-delivery]
license: MIT
---

# Business Case

## Overview
The business case answers "should we invest in this at all, and in which option?" It states
the problem with evidence, researches what could be done about it, compares credible options
against doing nothing, quantifies
benefits (with owners) and whole-life costs, reduces the decision to headline financials an
approver can act on, shows how much those financials can be wrong before the answer flips,
and records the funding decision. It is written before the project is authorized, re-approved
at every stage gate, and is the yardstick `project-closure` measures benefits against.

The skill works as a loop and never invents content. It takes in the outline and any
supporting documents, maps what they say onto the fields of the business case, and renders a
**readiness map**: one page with a score out of 100, what is missing or unreliable, and a
dated plan of who produces what by when. The team fills the gaps, the skill runs again on the
new content, and the page shows the new score and what moved. Every run ends with that page.
The
worked numbers use the sample Helios project (a fictional customer self-service portal used
throughout this catalog): a $500,000 build that returns net benefits of $150k, $180k, $200k,
$200k and $200k over five years, appraised at a 10% discount rate.

## When to use this skill
- The user has just passed an early gate with an outline and must now build the full business
  case: start here with the outline and whatever supports it.
- The user brings new content for a case in progress and wants the case, its score and its
  plan brought up to date.
- The user wants to justify an investment, compare options, or secure funding approval.
- The user asks for a "business case", "investment case", "cost-benefit analysis" or
  "options analysis", or for NPV, IRR, ROI or payback on a set of cashflows.
- The user wants desk research on the options: what could be done, what each candidate costs
  and what evidence there is for its benefit, before choosing.
- A case exists but must be stress-tested (sensitivity, switching values, optimism bias)
  or re-approved at a stage gate.
- Do NOT use this to formally authorize the project once justified — use `project-charter`.
- Do NOT use this to baseline or track spend during delivery — use `cost-management`.

## Methodology fit
- **Waterfall:** a full case with options table, five-year appraisal and sensitivity, approved
  at the initiation gate and re-confirmed at each stage gate before the next tranche is released.
- **Agile:** a lightweight case that frames the outcome, the funding envelope and the leading
  benefit measures; refined as evidence from each release arrives and re-checked at every
  funding checkpoint (quarterly or per MVP milestone).
- **Hybrid:** the case fixes the funding envelope, the expected return and the switching values;
  the delivery approach stays flexible, and the decision record names the checkpoint at which
  the next tranche is released if the leading measures are on track.

## Inputs you need
- The outline approved at the earlier gate, and any document that supports the case: reports,
  data extracts, quotes, earlier cases, interview notes. On a later run, the previous
  readiness map and the new documents.
- The business case template the approver expects (the organization's own file, or the gate
  deck in this skill), the date the case is due, and who is available to work on it.
- The problem or opportunity with evidence (volumes, cost, time, risk) and what it costs each
  year to leave it alone. Helios: 40% of support tickets are password resets and order-status
  questions, costing about $600,000 a year to handle.
- Candidate options: do-nothing (the baseline), do-minimum, the recommended option and at
  least one alternative. If they are not known or not evidenced, step 6 researches them.
- For the desk research: web search, or the documents to work from (quotes, price lists,
  benchmarks, past business cases, internal reports).
- Benefits with a baseline, a target, a realisation date and a named benefit owner (Helios:
  cut those two ticket types by 50% within 6 months of launch; owner Priya Nair, Head of
  Support Operations), plus the dis-benefits stakeholders will raise.
- Build (one-off) and run (recurring) costs over the appraisal period, and the organization's
  discount or hurdle rate (Helios: 10%).
- The sponsor who will take the case to the approver (Helios: Dana Okoro, VP Customer
  Operations) and the board or budget holder that releases funds (Finance).

## Workflow
Steps 1 to 4 run every time and end with the readiness map. Steps 5 to 12 fill the gaps the
map shows; do the ones whose inputs exist, and never fill a gap with a figure no source gives.
Step 13 brings new content in and goes round again.

1. **Take in what exists.** Ask for the outline approved at the earlier gate and for any
   document that supports the case; on a later run, ask for the previous readiness map and
   what is new. Ask which template the approver expects, when the case is due and who can
   work on it. List every source in `documents` with an id, a name and a date: a document, a
   named person's statement with its date, the desk research, or the output of a script run
   on the user's data. With nothing to start from, say so and begin with every field missing.
   *Done: every source has an id, and the due date, the template and the people are known or
   listed as open questions.*
2. **Map and rate.** Following `references/readiness-map.md`, copy
   `assets/readiness-data-template.json` (it holds the 32 fields of the gate deck; replace them
   if the organization's template differs) and, for each field, write what the sources give
   under `have`, cite them under `from`, and rate the readiness (covered, partial, thin,
   missing) and the quality (sound, unverified, weak). List what is still missing and any
   quality issue: two figures that disagree, a number with no basis, a claim only a vendor
   makes. **Do not invent:** a field the sources are silent on is rated missing. *Done: every
   field is rated, every field with content cites a source, and every gap says what is needed.*
3. **Plan the work.** For each deliverable that must produce missing content, set the week it
   is due, an owner, its effort (light, medium, heavy), its status and what it depends on, so
   that everything lands before the gate. Name the deliverables that produce each field under
   `produced_by`. Use `project-schedule` when the dependencies are more than a short list.
   *Done: every gap has a deliverable, and every open deliverable has a week and an owner.*
4. **Render the readiness map and the score.** From the repo root:
   ```bash
   python .claude/skills/business-case/scripts/readiness_map.py .claude/skills/business-case/assets/readiness-data-sample.json --html business-case-readiness.html --draft business-case-draft.md
   ```
   The helper checks the data (it refuses content with no source), computes the score out of
   100 with its completeness and evidence parts, lists the blockers (decision-critical fields
   that are thin, missing or weak), dates the plan and flags what does not hold (a week with
   more work than the team has, no slack before the gate, a dependency in the wrong order),
   compares with the previous run, and writes the page; `--draft` writes the case as it
   stands, field by field, with its sources. Give the project manager the page and say, in
   this order: the score and what it means, the blockers, the five to seven points to act on,
   and the plan for the coming week. Helios, second run: 50 out of 100, up 16 in two weeks,
   six blockers, weeks 3 and 4 overloaded. *Done: the page is delivered, and the project
   manager knows the next actions, their owners and their dates.*
5. **State the problem and the cost of doing nothing.** Numbers, not adjectives: who is
   affected, how often, what it costs, and how that grows. *Done: a reader sees why action is
   needed and what inaction costs per year.*
6. **Research the options (desk research).** Find out what is really available before
   settling the options. Follow `references/options-research.md`: write the decision, the
   must-haves and three to six research questions; search every option family (do minimum,
   build, buy, outsource, reuse) for candidates; and record one row per option and source in a
   copy of `assets/options-long-list-template.csv`, with the cost as a range, its basis, the
   source and its tier, the date read and a confidence rating. A vendor's claim is a lead, not
   evidence: a headline figure needs a primary source or two independent ones, and a figure
   with no source is logged as an assumption. Where the plugin's `options-researcher` agent is
   available (Claude Code, Cowork), give it the frame and let it return the long list; in a
   chat, run the searches yourself; with no web access, work from the user's documents and say
   that no external research was done. Screen the long list on the must-haves and keep the
   rejected rows. Helios: eight candidates, four shortlisted, in
   `assets/options-long-list-sample.csv`. *Done: every shortlisted option has sourced, dated
   cost and benefit evidence, and every rejected candidate has a reason.*
7. **Build the options analysis** with `references/options-analysis.md`, from the shortlist.
   Keep do-nothing as the baseline, add do-minimum as a separate option, the recommended
   option and at least one alternative, and score all of them on the same criteria. Decide the cashflow basis once and
   write it in the options table: every option's cashflows are *incremental to do-nothing* (so
   do-nothing has NPV 0 by definition), or every option is on absolute cashflows including
   do-nothing's rising cost. *Done: at least three real options scored on the same criteria and
   the same basis.*
8. **Identify benefits and dis-benefits** with `references/benefits.md`. Classify each benefit
   (cashable, non-cashable, intangible), record its baseline, target, leading and lagging
   measure, realisation date and owner in a copy of `assets/benefits-register-sample.csv`, and
   list the dis-benefits with an affected group and a mitigation. *Done: every benefit has a
   baseline, a target, a date and an owner; dis-benefits are named, not hidden.*
9. **Capture whole-life costs** — build (one-off) and run (recurring: licences, hosting,
   support, retraining) over the full appraisal period, not just the project price. Net the run
   cost into the benefit years the same way for every option. *Done: costs span the appraisal
   period and the netting rule is the same for every option.*
10. **Record the cashflows and run the appraisal.** Copy `assets/cashflows.csv` (one net
   cashflow per period, period 0 = today's outlay) or, to compare several options in one run,
   `assets/cashflows-options-sample.csv` (an `option` column). From the repo root:
   ```bash
   python .claude/skills/business-case/scripts/roi_npv.py .claude/skills/business-case/assets/cashflows.csv --rate 0.10 --all
   python .claude/skills/business-case/scripts/roi_npv.py .claude/skills/business-case/assets/cashflows-options-sample.csv --all --format md
   ```
   The helper prints the per-period discounted and cumulative values, then NPV, IRR, ROI and
   payback; with several options it ranks them by NPV in one comparison table, and `--format md`
   emits rows you can paste into the template. Read the labels: NPV is discounted at `--rate`;
   ROI and simple payback are **undiscounted** (ROI's denominator is the gross cost column, or
   the net outlay when you give only net cashflows), so `--discounted-payback` is there when the
   approver expects it. Helios: NPV $196,174, IRR 23.6%, ROI 86%, payback 2.85 years, discounted
   payback 3.47 years. Rows written as calendar years need `--start-year 2026`; a rate written
   as `10` is refused — pass `0.10` or `10%`. *Done: headline financials computed per option on
   the same basis.*
11. **Stress the case: sensitivity, switching values and optimism bias.** Run
   ```bash
   python .claude/skills/business-case/scripts/roi_npv.py .claude/skills/business-case/assets/cashflows.csv --sensitivity 0.05:0.25:0.025 --stress --break-even
   ```
   and read `references/financial-appraisal.md`. Report the *switching values* — the benefit
   shortfall, cost overrun and discount rate at which NPV reaches 0 — and the stressed case
   (benefits x0.8, costs x1.2 by default; `--benefit-factor`/`--cost-factor` for your own).
   Apply an explicit optimism-bias uplift to costs and haircut to benefits and say where it came
   from. Helios: benefits can fall 28% or costs rise 39% (net benefits; costs = the up-front
   build) before NPV turns negative; the combined 0.8/1.2 stress takes NPV to -$43,061, so the
   recommendation must carry a condition. *Done: the recommendation survives the downside
   cases, or the exposure is stated and a condition set.*
12. **Fill `assets/business-case-template.md`** — problem, options table, benefits and
   dis-benefits, costs, financial appraisal (paste the `--format md` table), sensitivity and
   switching values, risks and assumptions, and a clear recommendation with the funding ask.
   When the gate expects slides, deliver the same case in
   `assets/gate-business-case-deck-template.md` (11 content slides, 32 fields, with the
   approvals requested on the last one); when the organization has its own template file,
   fill that file with the same fields. *Done: no angle-bracket placeholder left, in the form
   the approver expects.*
13. **Run again when new content arrives.** Add the new documents to the sources, update the
   fields they change (content, source, readiness, quality, what is still missing), mark the
   finished deliverables done, set the new assessment date, and repeat steps 2 to 4 on the
   previous map (the helper reads the data back out of the page). Report the new score, what
   moved up or down since the last run, the blockers that remain and the updated plan.
   *Done: a new page shows the change since the last run, and the plan reflects what is left.*
14. **Present the case and record the decision.** Take it to the approver or investment board
   with the sponsor; record in section 11 of the template the decision (approve / reject /
   defer), the approver, the conditions, the funding released (full or first tranche) and the
   date, plus the next re-approval point. Hand the approved figures to `project-charter` (budget
   range), `cost-management` (the funding envelope the baseline must fit) and `project-closure`
   (the benefits register to confirm against). *Done: decision recorded, dated and conditioned.*

## Quality checklist
- [ ] A readiness map was rendered at the end of this run, with its score, blockers and plan.
- [ ] No field holds content that no listed source gives; gaps are rated missing and planned.
- [ ] Every open deliverable has an owner and a due date before the gate, and every plan flag
      (overloaded week, no slack, wrong order) has been raised with the project manager.
- [ ] Problem stated with evidence and the yearly cost of doing nothing.
- [ ] An options long list exists: every figure has a source, a date and a confidence rating,
      no headline figure rests on a vendor's claim alone, and every rejected candidate has a
      reason.
- [ ] Do-nothing kept as the baseline; do-minimum, recommended and an alternative compared on
      the same criteria and the same cashflow basis, stated in the table.
- [ ] Every benefit has a type, a baseline, a target, a realisation date, a leading and a
      lagging measure, and a named owner; dis-benefits listed with a mitigation.
- [ ] Costs are whole-life (build + run) over the full appraisal period, netted consistently.
- [ ] Every cashable benefit names the budget line it removes or avoids.
- [ ] NPV computed at a stated discount rate; ROI and simple payback labelled undiscounted
      (discounted payback given where the approver expects it); IRR reported.
- [ ] Sensitivity run; switching values and the optimism-bias adjustment recorded; the case
      tested at a benefit haircut and a cost overrun.
- [ ] A clear recommendation and funding ask, with no unresolved placeholders.
- [ ] Decision recorded with approver, conditions, funding released and date.

## Anti-patterns
- Filling a gap with a plausible figure, or carrying a number over from another project, so
  the case looks complete and cannot be defended.
- Delivering the business case without the readiness map, so nobody sees what is weak.
- Rating a field covered because the team "knows" the answer while no document says it.
- Merging do-nothing and do-minimum into one row so two options pass for three.
- Appraising do-nothing on absolute cost and the recommendation on incremental benefit — the
  numbers are not comparable.
- Inventing the alternatives at the desk with no research, or quoting a vendor's return
  calculator as the benefit.
- Loading the alternatives so the recommendation wins by construction.
- Counting only project cost and ignoring multi-year run costs, or netting run costs into one
  option's benefits and not another's.
- Inflating benefits to clear the hurdle (optimism bias), leaving them unowned, or claiming
  them with no baseline so "improvement" can never be proven.
- Ranking options on ROI or payback instead of NPV — a tiny option with a high ROI is not the
  best use of the money.
- A single-point case with no sensitivity, so nobody knows how wrong it can be before the
  answer changes.
- A case that is filed but never decided, or approved with conditions nobody tracks.

## Resources
- `references/readiness-map.md` — the loop, the no-invention rule, the readiness and quality
  ratings, how the score, the blockers and the plan are computed, the data keys, and how to
  read the result with the project manager.
- `scripts/readiness_map.py` — checks the readiness data, scores the case out of 100, dates the
  plan, compares with the previous run, and writes the page (`--html`), the data
  (`--data-out`) and the draft case (`--draft`); `--format table|json|csv|md`. Run
  `python .claude/skills/business-case/scripts/readiness_map.py --help` for the ratings, the
  formula and the exit codes.
- `assets/readiness-data-template.json` — the data to fill: the 32 fields of the gate deck with
  their weights and a default list of 14 deliverables.
- `assets/readiness-map-template.html` — the page the helper fills; it loads nothing from the
  network and is not edited by hand.
- `assets/readiness-data-sample.json` and `assets/readiness-map-sample.html` — the Helios map at
  its second run: 50 out of 100, with the history of the first.
- `references/options-research.md` — desk research for the options: framing, option families,
  source tiers, what to record, the reference class, screening, research hygiene, and working
  with or without web access; with the Helios long list.
- `references/options-analysis.md` — the mandatory options (do-nothing baseline, do-minimum,
  recommended, alternative), the scoring criteria and the cashflow basis, with the Helios comparison.
- `references/benefits.md` — benefit types, baseline/target/date/owner, leading and lagging
  measures, dis-benefits, and the Helios benefit table.
- `references/financial-appraisal.md` — discount rate, NPV/IRR/ROI/payback formulas, sensitivity,
  switching values, optimism bias, and how to read the helper's output.
- `assets/business-case-template.md` — fill-in template with options, benefits and dis-benefits,
  financial appraisal, sensitivity and switching values, and the decision record.
- `assets/gate-business-case-deck-template.md` — the case as a gate deck: project, context,
  options of solutions, recommended solution, expected benefits, assumptions, constraints and
  risks, plan, structure, resource plan, budget and the decision; with the skill that
  produces each slide.
- `assets/options-long-list-template.csv` — fill-in long list (`<placeholders>`): one row per
  option and source, with cost range, benefit evidence, tier, date, confidence and screening.
- `assets/options-long-list-sample.csv` — the Helios long list: eight candidates, four
  shortlisted, with the reason each of the others was rejected (its vendors are fictional).
- `assets/cashflows.csv` — the Helios sample cashflows (one net cashflow per period); copy it,
  replace the rows, keep the header. Also the script's sample input.
- `assets/cashflows-options-sample.csv` — the four Helios options in one sheet (`option` column)
  for a ranked comparison.
- `assets/benefits-register-sample.csv` — the Helios benefits and dis-benefits with baseline,
  target, measures, value, owner and date; the register `project-closure` confirms against.
- `scripts/roi_npv.py` — NPV, IRR, ROI, simple and discounted payback, `--sensitivity`,
  `--stress`/`--benefit-factor`/`--cost-factor`, `--break-even`, `--start-year`, per-option
  comparison and `--format table|json|csv|md`. Run
  `python .claude/skills/business-case/scripts/roi_npv.py --help` for columns, formulas and exit codes.
- The plugin's `options-researcher` agent — runs the desk research of step 6 on its own in
  Claude Code and Cowork and returns the long list; a chat has no agents, so the step is done
  in the conversation there.
- Unfamiliar term? See the PM glossary in the `senior-pm` skill.

## Related skills
- `project-initiation` — the phase that commissions this case and sequences it before the charter.
- `project-closure` — confirms at the end of the project that the benefits promised here were
  realized, using the benefits register.
- `cost-management` — receives the approved funding envelope and whole-life cost as the ceiling
  the cost baseline must fit.
- `project-charter` — formally authorizes the project this case justifies and carries its budget
  range and objective.
- `project-delivery` — re-runs this appraisal at each milestone gate (Helios M4, M6) with the
  current EAC and benefit forecast, and logs the sponsor's continue/stop decision against the
  charter's switching values.
