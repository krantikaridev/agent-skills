---
name: ux-review
description: "Design brief before building and a usability review before calling done, for any story that changes a screen. Names the feel and references first, applies a short rule list, checks heuristics and accessibility, and requires screenshots a person has looked at."
---

# UX review

Use for any story that adds or changes a screen, a dialog or an interaction.
Run the brief before the first line of code and the review before saying done.

## Why

Tests pass on screens that look wrong or feel clumsy: an overlay hides the text it is about, a state shows only in colour, a control cannot be reached by keyboard.
Taste has to be a procedure, not luck.
A screen is done only when a person has seen it.

## 1. Design brief first

Write one short paragraph before any code. It names:

- **Feel:** for example calm, deliberate, document-like.
- **References:** one or two named designs to borrow patterns from.
- **Avoid:** what would make it read as templated or noisy.
- **Primary task:** the one thing a person comes to this screen to do.
- **Constraints:** accessibility level, content-security rules, design tokens already in the project.

Open, well-tested references, by type:

- Clinical or public services: NHS design system (code MIT), https://service-manual.nhs.uk/design-system
- Forms, tables, banners: US Web Design System (public domain), https://designsystem.digital.gov
- Content-heavy services: GOV.UK Design System, https://design-system.service.gov.uk
- Annotation or commenting: the Hypothesis annotation pattern, https://web.hypothes.is, and document-editor comments. Take these parts:
  - a popover anchored next to the selection;
  - the commented text stays highlighted;
  - margin markers for existing comments;
  - a one-tap reaction before optional text.

Check each reference's licence before copying anything beyond the idea.
Borrow patterns and spacing into the project's own tokens.
Do not add a package without approval.

## 2. Rules that separate good from templated

- One primary action per region. Everything else is visibly secondary.
- An overlay never covers the thing being acted on.
- Anchor transient UI (popover, menu, tooltip) to its trigger, not to a corner.
- Every mode has a visible state in words: on or off, saved, error. Colour alone is not a state.
- Generous whitespace and a clear type scale, both taken from tokens, not typed as literals.
- Every control has a keyboard path and a sensible focus order.
- A control that cannot be used (disabled, loading, no permission) does not look like the primary action.
- A region scrolls on its own only when it is the page's one scroll. Do not put a scroll area inside a scroll area.
- Motion only to explain a change. Respect the reduced-motion setting.

## 3. Review checklist

Go through Nielsen's 10 usability heuristics (https://www.nngroup.com/articles/ten-usability-heuristics/). Each is a check, answered yes or no:

1. Visibility of status: does the screen say what is happening or saved?
2. Match with the real world: are the words the user's, not the code's?
3. User control and freedom: can every action be undone or cancelled?
4. Consistency and standards: does it match the rest of the product and platform habits?
5. Error prevention: does the design stop the likely mistake before it happens?
6. Recognition over recall: is everything needed visible at the point of need?
7. Flexibility and efficiency: is there a fast path for repeat use?
8. Minimal design: does every element earn its place?
9. Error recovery: does each error say what went wrong and what to do?
10. Help: is guidance short, findable and in context?

Then the WCAG 2.2 AA essentials (https://www.w3.org/TR/WCAG22/):

- Text contrast at least 4.5:1.
- Focus is always visible.
- Targets at least 24px.
- No meaning carried by colour alone.
- Every input has a label.
- Everything works by keyboard alone.

## 4. Screenshot loop

1. With the project's browser test tool, capture before and after at a desktop width (about 1400x900) and a narrow width (about 390x844).
2. Capture each state that matters: empty, open, error, saved.
3. Look at every image yourself. A capture you did not open is not a check.
4. Show the images to the maintainer with the brief.
5. For each bug found, add a browser regression test that pins that state. When the same check should hold on every screen (a disabled control that looks clickable, a nested scroll area), add it to the project's shared browser-test helpers.

## 5. Output

Report briefly:

- the brief;
- screenshot paths;
- heuristics that failed and what changed for each;
- checks run, with commands and results.

Give the review a verdict, as in the verify-pattern skill:

- `PASS`: every heuristic and WCAG item was checked and holds.
- `FAIL`: name the item and the screen state.
- `BLOCKED`: it could not be seen (no browser, no launch path). Say what unblocks it. Never report BLOCKED as PASS.
