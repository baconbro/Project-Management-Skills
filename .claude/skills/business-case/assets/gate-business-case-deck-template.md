# Gate business case deck: <Project name>

> **Template.** The business case as a deck for a gate review: 13 slides, of which 11 carry
> content, with 32 fields to fill. Use it when the approver expects slides instead of the
> document in `business-case-template.md`; the content is the same case in a different layout.
> If your organization has its own slide file, fill that file slide by slide with the same
> fields. Replace every `<placeholder>`, and keep one idea per cell: a gate deck is read in
> minutes.

## Slide 1 · Title
- **<Project name>**
- Business case – <gate name, for example Gate 1>
- <Date>

## Slide 2 · Contents
Project · Context · Options of solutions · Recommended solution · Expected benefits ·
Assumptions, constraints, risks · Project plan · Project structure · Project resource plan ·
Project budget · Decision

## Slide 3 · Project
| Field | Content |
|---|---|
| **Name** | <project name> |
| **Business area** | <the business area, portfolio or ecosystem the project belongs to> |
| **Members** | Sponsor: <name> · Process owner: <name> · Subject-matter expert: <name> · Project manager: <name> · Architect: <name> · Technical lead: <name> · Other: <role and name> |
| **Development / maintenance** | <new development, or maintenance of an existing system> |

## Slide 4 · Context
| Field | Content |
|---|---|
| **Current system** | <what exists today: systems, tools and how the work is done> |
| **Technical / functional obsolescence** | <why the current way no longer holds: end of support, capacity, cost, missing function; with dates and facts> |
| **Main processes affected** | <the named processes that change, each with its owner> |
| **Objectives** | <three to five objectives the sponsor has validated> |
| **Expected results** | <the measurable results, each with a target> |
| **Strategic alignment** | <the strategy goal or plan objective this advances> |

## Slide 5 · Options of solutions
Compare the options on the same rows and the same basis. Option 3 is the status quo (the
do-nothing baseline). Option 2 is the strongest alternative from the shortlist; the other
shortlisted options and the rejected candidates stay in the options long list.

| | Option 1 (recommended) | Option 2 | Option 3 (status quo) |
|---|---|---|---|
| **Description** | <> | <> | <what happens if nothing is done> |
| **Main opportunities** | <> | <> | <> |
| **Main risks and disadvantages** | <> | <> | <> |
| **Impact on benefits** | <which benefits it delivers, how much and when> | <> | <> |
| **Timeline** | <duration and key dates> | <> | <> |
| **OPEX** | <running cost per year> | <> | <today's running cost and how it grows> |
| **CAPEX** | <one-off investment> | <> | <> |
| **Lifespan** | <years> | <years> | <years> |

## Slide 6 · Recommended solution
| Field | Content |
|---|---|
| **Selection criteria used** | <the criteria and their weights, agreed before the options were scored> |
| **Detailed description of the recommended solution** | <what will be delivered, what is in and out of scope, the phases, and the target design in one paragraph> |

## Slide 7 · Expected benefits
| Description | KPI | Actual value | Target value |
|---|---|---|---|
| <benefit> | <how it is measured> | <measured value today, with its source and date> | <target and the date it is due> |
| <> | <> | <> | <> |

Each benefit also has a named owner outside the project team; keep the owners in the benefits
register.

## Slide 8 · Assumptions, constraints, risks
| Assumptions | Constraints | Risks |
|---|---|---|
| <what must hold for the numbers to be right, and who validates each> | <deadline, budget ceiling, technology, contract, regulation> | <the top five, each with probability, impact, owner and response> |

## Slide 9 · Project plan (timeline)
<Phases with their durations, the milestones inside each phase, the gate dates, the main
dependencies and what is delivered when. A picture or a five-row table; not the full schedule.>

## Slide 10 · Project structure
<Structure chart: steering committee (members) → project management (project manager) →
business team · delivery or IT teams · other units involved · procurement. Name the people.>

## Slide 11 · Project resource plan
<Effort by role and by period, split into existing staff and new or external people, and when
each role is needed.>

## Slide 12 · Project budget
<Budget by year for the whole project, split into CAPEX and OPEX, one-off and recurring, with
contingency shown separately; name the workbook that holds the detail. State the headline
return here or in the appendix: NPV, payback and the switching values.>

## Slide 13 · Decision: gate sign-off
The project team recommends to approve:
- the recommended option;
- the timeline and the resource plan presented;
- the budget presented;
- the transition of the project to its planning phase.

| Decision (approve / reject / defer) | Approver | Conditions | Date |
|---|---|---|---|
| <> | <name, committee> | <> | <date> |

## Appendix (add what the approvers will ask for)
<Financial appraisal and sensitivity · the options long list with sources · current and target
architecture · whole-life cost by year · benefit quantification.>

---

## Where each slide comes from
| Slide | Fields | Produced by |
|---|---|---|
| 3 Project | Name, business area, members, development / maintenance | `project-charter` (sponsor, project manager), `stakeholder-management` (process owner, experts) |
| 4 Context | Current system, obsolescence, processes, objectives, results, alignment | `business-case` (the problem and the cost of doing nothing; strategic alignment) |
| 5 Options of solutions | Description, opportunities, risks, impact on benefits, timeline, OPEX, CAPEX, lifespan | `business-case`: the desk research and options long list, the options analysis and the whole-life costs |
| 6 Recommended solution | Selection criteria, detailed description | `business-case` (criteria and recommendation), `scope-and-requirements` (in and out of scope) |
| 7 Expected benefits | Description, KPI, actual value, target value | `business-case` (benefits register with measured baselines and owners) |
| 8 Assumptions, constraints, risks | Assumptions, constraints, risks | `project-charter` (assumptions and constraints), `risk-register` (top risks) |
| 9 Project plan | Timeline | `project-schedule` at milestone level |
| 10 Project structure | Structure chart | `project-charter` (governance), `stakeholder-management` |
| 11 Project resource plan | Resource plan | `resource-management`, `estimation` |
| 12 Project budget | Budget | `business-case` (whole-life cost and the appraisal from `roi_npv.py`) |
| 13 Decision | Approvals requested | `business-case` (the decision record) |

The readiness map of this skill rates each of these 32 fields against the documents received
so far, scores the case out of 100 and plans the work that is left; run it with
`.claude/skills/business-case/scripts/readiness_map.py`.
