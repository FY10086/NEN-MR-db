# Module Size Boundary

Date: 2026-04-13
Focus: reduce context burden from oversized modules while treating 500 lines as a soft boundary rather than a hard rule
Status: ideation

## Grounding

Current large files in the repository:

### Backend

- `visualization_app/backend/simple_render.py`: 2267 lines
- `visualization_app/backend/api.py`: 497 lines

### Frontend

- `visualization_app/static/css/style.css`: 2629 lines
- `visualization_app/static/js/app.js`: 1105 lines
- `visualization_app/static/eqtl.html`: 529 lines

These files are not merely long. They also carry multiple responsibilities:

- `simple_render.py`
  - MR forest rendering
  - volcano rendering
  - heatmap rendering
  - single-cell feature/density/categorical rendering
  - PIL drawing helpers
  - color logic and export shaping
- `style.css`
  - global tokens
  - portal pages
  - dataset catalog
  - results workspace
  - gene canvas
  - light-theme overrides
  - About page overrides
- `app.js`
  - data fetch
  - query state
  - result table
  - forest/heatmap/volcano selection sync
  - gene view state
  - image lightbox
- `eqtl.html`
  - search view
  - results view
  - figure controls
  - gene view
  - lightbox markup

So the context burden is caused by both file length and responsibility breadth.

## Principle

`500` lines should be treated as a **soft warning line**, not a rigid style law.

The better rule is:

- under `~500`: usually fine
- `500-800`: acceptable if the file is strongly cohesive
- `800+`: requires justification
- `1200+`: almost certainly carrying too many responsibilities

A single coherent renderer or a dense style token file can reasonably exceed `500`.  
A multi-subsystem file that keeps accumulating unrelated behavior should not.

## Rejected Ideas

- Enforce a hard 500-line limit everywhere.
  Rejected because this creates mechanical file chopping and can worsen navigation.
- Ignore file size and only care about function quality.
  Rejected because huge files impose real review and context costs even when local functions are decent.
- Split everything immediately.
  Rejected because not all large files have equal leverage; some are much more urgent than others.

## Survivor Ideas

### 1. Treat 500 As A Warning, 800 As A Trigger
Rank: 1

Use two thresholds:

- `500` lines: review for cohesion
- `800` lines: actively justify or split

Why it survives:

- It matches the user's preference for flexibility.
- It avoids bikeshedding around a rigid number.
- It still creates a real pressure against giant files.

### 2. Prioritize By Responsibility Count, Not Just Length
Rank: 2

Split files first where multiple domains are fused together.

Why it survives:

- `simple_render.py` is worse than `api.py` even beyond raw line count because it mixes many rendering families and utility layers.
- `style.css` is worse than some long design-system files because it combines global theme, page-specific rules, and one-off overrides.

What it would change:

- large but cohesive files can survive longer
- mixed-responsibility files become the first split targets

### 3. Use “Context Cost” As The Real Refactor Signal
Rank: 3

Ask whether a contributor must scroll across unrelated logic to safely change one feature.

Why it survives:

- This is the real pain the user described.
- It captures why a 700-line cohesive module can be tolerable while a 450-line mixed file can still be annoying.

## Priority Targets In This Repo

### 1. `visualization_app/backend/simple_render.py`
Rank: highest

This is the clearest split candidate.

Recommended direction:

- `backend/renderers/mr.py`
- `backend/renderers/single_cell.py`
- `backend/renderers/pil_utils.py`
- `backend/renderers/color_logic.py`

Why first:

- very high line count
- multiple feature families
- active file with ongoing churn
- high review and edit burden

### 2. `visualization_app/static/js/app.js`
Rank: second

Recommended direction:

- query/results workflow
- figure sync and gene selection
- gene view
- shared DOM/media helpers

Why second:

- strong interaction complexity
- many state transitions
- easy to regress because unrelated concerns live together

### 3. `visualization_app/static/css/style.css`
Rank: third

Recommended direction:

- global tokens and primitives
- portal pages
- workspace/results
- gene canvases
- light-theme overrides
- about-page overrides

Why third:

- very large
- theming and page-specific rules are mixed
- visual changes now require too much scroll and grep

### 4. `visualization_app/static/eqtl.html`
Rank: fourth

Recommended direction:

- split template fragments by major panel or view if the stack allows it
- if not, at least introduce clearer section comments and partial-like grouping discipline

Why fourth:

- slightly above the warning line, but less harmful than the giant logic/style files

### 5. `visualization_app/backend/api.py`
Rank: low urgency

At `497` lines it is near the warning boundary, but still not the main problem.

Why not first:

- it is close to the line, not far beyond it
- its responsibility is more coherent than `simple_render.py`

## Recommended Working Rule

Use this repo-level heuristic:

1. aim for `<= 500` when practical
2. allow `500-800` for cohesive modules
3. require a reason above `800`
4. automatically consider refactor above `1200`

And add one stronger rule:

> A file that spans multiple product areas should be split earlier, even if it is below the line-count threshold.

## What I Would Explore Next

If this moves into `ce:brainstorm`, the best next artifact would be a small refactor strategy for:

- `visualization_app/backend/simple_render.py`
- `visualization_app/static/js/app.js`
- `visualization_app/static/css/style.css`

with explicit target module boundaries and a migration order that avoids breaking current behavior.
