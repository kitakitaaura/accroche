# Stage 6 — Body Paragraph Architecture & Full-Draft Audit

Use this guide whenever turning a winning Stage-4 hook and Stage-5 spine into a **complete full essay** (Common App 400–650w, fellowship personal statement, or PhD/MS SOP). Never write middle paragraphs ad hoc outside the linter's checks.

## Target Ratios (Enforced by `hook_lint.py --mode audit`)

| Metric | `undergrad_admissions` (Common App) | `fellowship` | Penalty if Missed |
| :--- | :---: | :---: | :--- |
| **Total Word Count** | **400–650 words** (tight welcome; 650 cap) | Target prompt cap | `ESSAY_OVER_WORD_LIMIT` (KILL) / `ESSAY_UNDER_WORD_TARGET` |
| **Overall Reflection Ratio** | **28–45%** (hard floor 18%, content-scored) | **28–45%** (hard floor 18%, content-scored) | `LOW_REFLECTION_PLOT_HEAVY` |
| **Second-Half Reflection** | **>= 30%** | **>= 30%** | `FLAT_SECOND_HALF_REFLECTION` |
| **Body Concreteness (Brysbaert)** | **>= 2.85 / 5.0** (aim > 3.2) | **>= 2.85 / 5.0** | `BODY_LOW_CONCRETENESS` |
| **Explicit Shift in Body** | >= 1 reflective sentence | >= 1 reflective sentence | `BODY_MISSING_SHIFT` |

## The 3-Beat Middle-Paragraph Blueprint (~320–420 words)

1. **Paragraph 2 — Complication & Escalation (~120–150w)**
   - Widen from the Paragraph-1 runway into **stakes and resistance**: what failed, pushed back, or exposed a hidden habit?
   - Keep concrete physical/action nouns high (avoid summarizing six months in two generic sentences).
   - End on a friction point, not a neat lesson.

2. **Paragraph 3 — Internal Shift / Blind-Spot Break (~110–140w)**
   - This is where the **reflection ratio climbs** past 30%.
   - Show the **old assumption** you were protecting through concrete motive, reframing, or changed behavior — you do **not** need filler trigger words like *"I realized"* or *"I understood"*.
   - Contrast thought vs. action — never stack three abstract values nouns (*"leadership, resilience, and empathy"*).

3. **Paragraph 4 — Evidence & Second-Domain Transfer (~90–130w)**
   - Prove the internal shift **outside the original arena** (e.g., from marching band to a lab bench, classroom, or family obligation) without turning it into a CV list.
   - Anchor the transfer with **one concrete verified fact** from `facts.json` (no invented side scenes or new proper nouns on real runs).
   - Hand off cleanly to the Stage-5 Peak-End kicker.

## Mandatory Full-Draft Audit Command

Run this before returning any full essay:

```bash
python3 <skill_dir>/scripts/hook_lint.py \
  --mode audit \
  --draft essay.txt \
  --facts facts.json [--synthetic] \
  --audience <mode> \
  [--activities activities.txt] \
  [--min-words <min>] [--max-words <max>] \
  --format markdown
```

- Copy the literal `RECEIPT:` line into the final `Pipeline Receipt`.
- If `status != PASS`, revise the flagged paragraphs (plot-heavy middle, flat second-half reflection, low concreteness, word limit, or unverified entities/artifacts) and re-run `--mode audit` before presenting the draft.
