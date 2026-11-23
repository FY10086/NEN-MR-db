# Home Figure Light Refinement Ideation

Date: 2026-04-12
Focus: refine the homepage overview figure for `Light` theme
Status: ideation

## Grounding

The homepage currently uses a theme-switched hero figure in:

- `visualization_app/static/index.html`
- `visualization_app/static/js/theme.js`

The relevant assets are:

- dark figure: `visualization_app/static/images/nen-mrdb.png`
- light figure: `visualization_app/static/images/nen-mrdb-light.png`

The dark figure is a polished, presentation-grade raster image designed for a dark surface. The current light figure is a structurally matching recolor pass that is already usable, but it still reads like a transformed dark asset rather than a native light-mode illustration.

Observed issues in the current light figure:

- The center disc is still slightly awkward.
  It was repaired after recoloring, but it still feels like a patch over the original center treatment rather than an intentional light-mode composition.
- Internal balance is weaker than in the dark original.
  Some quadrant labels and small chart details feel partially swallowed by the larger center circle.
- Automated recoloring flattened too much local hierarchy.
  The ring, internal panel boundaries, text, legend colors, and small marks are all closer together in tone than they should be.
- Light-mode semantics are present, but not yet elegant.
  The figure fits the page better than the dark version, but it does not yet feel authored specifically for the light theme.

## Raw Direction Summary

The strongest path is not "change the idea of the figure." It is:

1. preserve the existing circular structure
2. refine the illustration as a native light-mode asset
3. hand-tune hierarchy instead of relying on global recolor logic

## Rejected Ideas

These ideas came up but do not survive critique:

- Keep the current recolor as-is.
  It is serviceable, but the homepage hero is too prominent to leave at "serviceable."
- Replace the circular figure with a completely new diagram.
  Too much scope for the current need, and it would break continuity with the project identity.
- Use the dark figure in both themes and rely on a light card behind it.
  This avoids image work, but it keeps the visual mismatch and makes the light homepage feel less intentional.
- Add more decorative gradients or effects around the figure.
  That would likely worsen the same "atmospheric haze" problem already identified in the light theme.

## Survivor Ideas

### 1. Native Light Rebuild On The Same Composition
Rank: 1

Rebuild the light figure as a new authored asset while preserving the current circular layout, labels, and conceptual sections.

Why it survives:

- It solves the actual problem instead of cosmetically hiding it.
- The circular composition already works and is recognizable.
- The homepage gains a figure that feels purpose-built for the light theme instead of algorithmically converted.

What it would change:

- Re-draw the center disc, outer rings, and quadrant dividers cleanly.
- Re-place internal labels so they are no longer competing with the center disc.
- Tune each internal mini-graphic individually instead of recoloring everything at once.

Cost:

- Higher than a patch pass, but still bounded because the composition stays the same.

### 2. Hybrid Redraw: Hand-Tuned Light Overlay On Top Of The Recolor Base
Rank: 2

Keep the current light figure as a base, then manually redraw only the weak parts.

Why it survives:

- It is the fastest route to a noticeably better result.
- Most of the structure is already good enough.
- The weak areas are concentrated: center disc, small text hierarchy, some legend/chart colors, and ring polish.

What it would change:

- Replace the center medallion completely.
- Hand-tune text color and weight in each quadrant.
- Repaint the outer ring colors and internal accent colors.
- Clean the anti-aliasing and edge transitions where the automated recolor introduced visual softness.

Best suited for:

- A quick but meaningful refinement pass that keeps scope under control.

### 3. Light Figure As A Cleaner Scientific Plate
Rank: 3

Keep the same content but shift the visual language toward a cleaner figure-plate aesthetic.

Why it survives:

- This aligns better with a database homepage than a poster-like hero.
- The current light theme increasingly wants flat, quiet, deliberate surfaces.
- It would make the figure feel more like a paper summary panel and less like an infographic transplanted from a dark deck.

What it would change:

- Reduce the prominence of the outer ring slightly.
- Make the inner quadrants cleaner and more orthogonal.
- Use stronger linework and calmer fills rather than soft glows or tonal haze.

Risk:

- If pushed too far, it could lose some of the figure's personality and recognizability.

### 4. Explicit Light/Dark Figure Pairing With Different Emphases
Rank: 4

Treat the dark and light figures as siblings rather than strict color-swaps.

Why it survives:

- Dark mode can support more poster-like drama.
- Light mode wants more clarity and less atmosphere.
- The two themes do not need to communicate identical mood as long as they communicate identical content.

What it would change:

- Dark keeps stronger contrast and richer ring color.
- Light becomes flatter, cleaner, and more text-readable.
- The pair would be intentionally asymmetric while remaining clearly part of the same system.

Constraint:

- The content mapping must stay consistent enough that users are not seeing a different diagram, only a different rendering.

## Recommendation

The best next move is:

1. take the current light figure as a base
2. do a hybrid redraw instead of another global recolor
3. treat the light figure as a cleaner scientific plate, not a direct emotional twin of the dark figure

In other words:

- choose Survivor 2 as the execution posture
- guided by the aesthetic intent of Survivor 3

This gives the best quality-to-scope ratio.

## Concrete Refinement Targets

If this moves into execution, the most valuable fixes are:

1. redraw the center disc and surrounding clearance so it no longer feels patched in
2. reposition or rescale the most crowded inner labels so they are not clipped by the center disc
3. tighten the light palette so text, dividers, ring fills, and mini-chart accents are more decisively separated
4. make the outer ring look intentionally colored for light mode rather than desaturated from dark mode
5. clean edges and anti-aliasing around the center and ring transitions

## What I Would Explore Next

If this moves into `ce:brainstorm`, I would turn it into a small spec with:

- fixed palette for ring / text / dividers / mini-chart accents
- explicit statement of what must remain identical to the dark figure
- list of elements allowed to move or rescale in the light figure
- a definition of "done" based on readability and homepage fit, not just color matching
