# Outline-to-business-case readiness map

Many organizations approve a project in two steps: a short **outline** first (a project brief,
a mandate, a "6-pager"), then the full **business case** at the next gate. The readiness map
is drawn at the start of the work between the two. It links every field of the business case
to the initiation deliverables that produce its content, rates each one against what the
outline already says, and shows where the weeks of work really are. The examples use the
sample Helios project (a fictional customer self-service portal used throughout this catalog).

**Gate names differ.** Where the outline is approved at "Gate 0" and the business case at
"Gate 1", Gate 1 is the check this skill calls the initiation gate. Use your organization's
names on the map; the method is the same.

## What goes in
1. **The business case template** the approver expects, as a list of fields. If the
   organization has none, use the 11 slides and 32 fields of
   `.claude/skills/business-case/assets/gate-business-case-deck-template.md`.
2. **The initiation roadmap:** the deliverables the team will produce before the gate, each
   with the week it is due. If there is none, start from the 14 deliverables in the template
   and move them onto your weeks.
3. **The approved outline** itself. Rate against the document, not against what people know.

## How to build it
1. **List the fields** of the business case, section by section, in the order of the template.
2. **List the deliverables** with their week, in groups that tell the story (what is the
   problem; what could solve it; is it worth it; can we deliver it).
3. **Link them.** For every field, name the deliverables that must produce its content. A
   field that the outline answers outright needs none.
4. **Rate every field against the outline:**

   | Rating | Meaning |
   |---|---|
   | Covered | The outline has enough to draft this now. It still needs validation |
   | Partial | Real content exists and key parts are missing |
   | Thin | Mentioned or implied only |
   | Missing | Nothing usable yet |

   Write what the outline says in your own words, and list what is still missing as short,
   checkable items ("a measured baseline for every KPI", not "more detail").
5. **Rate every deliverable** the same way, and size the work still to do:

   | Size | Meaning | Indicative effort |
   |---|---|---|
   | Light | Mostly reformatting and validating what exists | 1 to 2 days |
   | Medium | Analysis to add on an existing base | 3 to 5 days |
   | Heavy | New work that needs workshops or data collection | 6 to 10 days |

6. **Check the fit both ways.** A deliverable with no section of its own in the business case
   has nowhere to land: decide whether it gets a slide, an appendix, or stays a working paper.
   A field with no deliverable has nobody producing it: give it a home.
7. **Write five to seven points for the kick-off.** Each is one statement the team can act on,
   with the evidence from the map: what is already written, the hidden critical path (usually
   the measured baselines), the options, the cost, the people not yet named, and the slack
   before the gate.
8. **Fill the page.** Copy `assets/readiness-map-template.html`, replace the data block (the
   JSON between "DATA START" and "DATA END") and open the file in a browser. The page counts
   the ratings, adds up the effort range, draws the weeks and lists the misfits; it also
   reports any deliverable id that does not match. Compare with
   `assets/readiness-map-sample.html`.
9. **Validate it** with the sponsor and the person who wrote the outline, then use it to
   assign the deliverables. Rate again halfway to the gate: the map then shows what moved.

## The data block
| Key | Content |
|---|---|
| `meta` | Project, title and lede, the name of the outline, the two gates, the date the case is due, who assessed and when, the number of weeks, the three inputs, and the notes on method and limits |
| `points` | The kick-off points: a `title` and a `text` each |
| `deliverables` | `id`, `name`, `group`, `week` (and `weeks` if it spans several), `readiness`, `effort`, `in_outline`, `outline_ref`, `missing` (a list), and `own_section: false` with `surfaces` and `suggestion` when the business case has no section for it |
| `sections` | Each with a `ref`, a `name` and its `fields`: `id`, `name`, `readiness`, `in_outline`, `sources` (deliverable ids), `missing` (a list), and `suggested_home` when no deliverable is named |

`readiness` is covered, partial, thin or missing; `effort` is light, medium or heavy. Change
the day ranges in `meta.effort_days` if your organization sizes work differently.

## Rules that keep the map honest
- Rate what the outline **says**. If a fact lives in another document, name the document under
  what the map does not know; do not rate it as covered.
- "Covered" means draftable, not approved. Say so on the page.
- The effort sizes assume no work has started since the outline, and they are a first read.
  Put the range on the page, never a single number.
- The map holds project detail. Keep it in the project space, and keep real project content
  out of the template you share.

## Reading the result
- **Where the heavy work sits.** Several heavy deliverables in the same weeks is the first
  thing to re-plan.
- **What depends on what.** The appraisal needs the measured baselines and the cost model; if
  either is late, the case is late.
- **Work against capacity.** Compare the effort range with the days the team really has
  before the gate.
- **What the pattern says.** An outline usually covers the argument for acting (problem,
  objectives, benefits) and leaves the decision itself open (options, cost, return, plan).

## Worked example (Helios)
The sample rates a two-page outline, approved on 2026-02-13, against the 32 fields of the gate
deck and a five-week roadmap of 14 deliverables, as assessed by Sam Lee on 2026-02-16. The
outline fills 7 fields and gives partial content for 6; the other 19 are thin or empty. One
deliverable is covered, four partial, five thin and four missing, and the work left is 38 to
65 person-days against the 25 one person has in five weeks. Three deliverables have no slide
of their own (stakeholders, whole-life cost, the appraisal) and two fields have no deliverable
(the selection criteria, and whether the project is development or maintenance). The business
case went to Dana Okoro on 2026-03-20.
