# Interface review — 12 December 2026

Guidance: local UI normal-mode design rules, animation craft and its bundled Unslop critique rubric. Standalone `/unslop` skill is not installed at the former path; no independent skill execution is claimed. Website copy uses concrete actions, measured counts and visible limitations. Scientific source text and model responses are preserved rather than rewritten.

Observed in the in-app browser at desktop and 390×844: introductory layout, case selector, compound filter, both policies, initial and merged outputs, missing-word treatment, saved notes and reload, source-method disclosure, checker missing-word and compound/boundary cases, invalid input and reset. The downloaded compound-01 review JSON was independently opened and checked against the selected case, calls and typed notes.

A real phone-layout failure was found: the horizontal case rail expanded its grid track to 1454px. Added min-width:0 to grid children and minmax(0,1fr) to the phone grid. Recheck: document width390 equals viewport390. The case detail, chips and stage controls wrap without page overflow in the inspected phone state.

Concept: a writing desk with an annotated final paragraph. Flat cool-paper surfaces, burgundy selection/action ink, a compact case rail and a source-bound text panel. No repeated floating-card layout, decorative gradients or invented chart values. Source model output is visibly verbatim and may itself sound formulaic; it is scientific evidence.

Remaining checks before calling QA complete: replay/pause behavior, all family/stage selections, checker export, load-error/retry and hosted interactions. No full VoiceOver speech, Lighthouse, exhaustive contrast audit or OS reduced-motion emulation has been performed. Reduced-motion handling exists in source but is not a passed manual emulation test. The source-code check and browser evidence are separate.
