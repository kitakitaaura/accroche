# Stage 5 — Runway (Sentences 4–8), 650-Word Spine & Earned Peak-End Kickers

**Never require the user to know their ending takeaway upfront.** Once a winning opening hook clears Stages 1–4, `Accroche` automatically designs the Paragraph-1 runway, the 4-beat essay spine, and 2 earned closing-paragraph ("kicker") options—then lints the kickers with `scripts/hook_lint.py --mode ending`.

---

## 1. The Peak-End Science Behind Memorable Endings

- **Fredrickson & Kahneman (1993, *JPSP*) & Kahneman et al. (1993, *Psychological Science*):** Human memory exhibits **Duration Neglect**—readers do not score an essay as a running average of every sentence. They judge the whole piece disproportionately by **the Peak** (highest emotional/intellectual turn) and **the End** (the final impression).
- **John McPhee / *The New Yorker* "Kicker":** A great ending is *"an eternal flame that keeps a story alive,"* never a high-school book-report summary.
- **College Admissions & Faculty Convergence:** Yale, Harvard, Stanford, MIT, and JHU admissions officers reject wrap-up morals (*"This taught me..."*, *"In conclusion..."*, university sales pitches); Stanford, MIT EECS Comm Lab, and UC Berkeley faculty reject summary recaps and *"Thank you for considering my application"* filler.

---

## 2. Paragraph-1 Runway (Sentences 4–8)

Hooks fail most often in Sentences 4–8 when the writer either over-explains the opening or abruptly dumps a resume bullet.

1. **Zero Warm-Up / Zero Over-Explanation:** Never spend Sentence 4 defining the hook's metaphor or explaining why it was funny/ironic.
2. **Micro → Context (Not Micro → Thesis):** Widen the lens just enough to show *where you are, what constraint you hit, or what you physically did next*.
3. **Action-Reaction Rule:** Follow an observation with physical action or immediate consequence; follow dialogue or an anomaly with what you did to test it.
4. **The Integration Test:** If deleting Sentence 1 leaves Sentences 4–8 reading like a clean standalone paragraph, the hook was a detached gimmick. Sentence 4 must feel incomplete without Sentence 1.

---

## 3. Auto-Generated 4-Beat Structural Spine

Choose the spine matching the user's `audience` and structural lane:

- **`undergrad_admissions` — Narrative Spine (650 words):**
  1. *Hook + Runway (~90 words):* Specific friction/artifact → immediate context & action.
  2. *Complication (~180 words):* What broke, escalated, or embarrassed your initial model.
  3. *Internal Shift (~260 words — ~40% of essay):* How your thinking changed; nuances you noticed.
  4. *Earned Kicker (~90–120 words):* Resonant image, callback, or forward stride—zero preachy wrap-up.
- **`undergrad_admissions` — Montage Spine (650 words):**
  1. *Unifying Micro-Artifact + Runway (~100 words):* Establish the lens/obsession.
  2. *Vignette 1 (~150 words):* First concrete domain where this lens shows up.
  3. *Vignettes 2–3 (~280 words):* Escalating depth across distinct contexts (never a club list).
  4. *Synthesis + Earned Kicker (~120 words):* Quiet recontextualization of the opening lens.
- **`faculty_sop` — Research Spine:**
  1. *Problem/Bottleneck Hook + Capability Snapshot (Paragraph 1):* Specific sub-field anomaly + prior work proof.
  2. *Technical Evidence (Projects 1–2):* Methods, failed assumptions fixed, concrete outputs.
  3. *Open Questions + Target Lab Fit:* Unresolved bottlenecks you are prepared to tackle (shared intellectual itch).
  4. *Forward-Vector or Puzzle-Callback Close:* Scholarly routing instruction for the committee.

---

## 4. Auto-Generated Kicker Playbook (Choose Top 2 & Lint Them)

### A. For `undergrad_admissions`, `fellowship`, and `general`
1. **`mirror_callback` (The Bookend):** Return to the exact object, setting, or routine from Sentence 1 with **one altered detail** that silently proves internal change.
2. **`quiet_snap` (Micro-Resolution):** End inside a small, unvarnished physical action or concrete moment—trusting the reader to supply the emotional weight.
3. **`open_horizon` (Forward Mid-Stride):** Point toward how your mind approaches the next question—**without** naming the target university or begging for admission.
4. **`deadpan_turn` (Understated Reality):** A dry, factual closing line whose quiet precision lingers longer than adjectives.

*Automatic Ending Kills (`hook_lint.py --mode ending`):*
- Summary transitions (*"In conclusion"*, *"To summarize"*, *"As you can see"*)
- 3-adjective Values Shopping List (*"taught me leadership, resilience, and empathy"*)
- College Sales Pitch (*"I look forward to bringing these qualities to [School]..."*)
- Famous-quote mic-drops

### B. For `faculty_sop`
1. **`forward_vector` (Scholarly Routing Instruction):** State in 3–4 crisp sentences: *(1) the immediate research question you plan to tackle, (2) the unique lab/department ecosystem enabling it, and (3) your 5-year scholarly trajectory*.
2. **`puzzle_callback`:** Loop back to the exact scientific bottleneck opened in Sentence 1 and anchor it to concrete work in the target program.

*Automatic SOP Ending Kills (`hook_lint.py --mode ending`):*
- Summary/recap closes (*"In conclusion, my coursework and internships..."*)
- Courtesy filler (*"Thank you for considering my application"*)
- Swappable find-and-replace fluff (*"make a lasting impact on humanity"*)

---

## 5. Mandatory Stage-5 Verification

Before presenting the final output to the user, run `hook_lint.py --mode ending` on your generated kicker candidates:

```bash
python3 <skill_dir>/scripts/hook_lint.py \
  --mode ending \
  --candidates endings.json \
  --facts facts.json \
  --audience <audience> \
  --voice-sample voice_sample.txt \
  --format markdown
```

Only deliver kickers that achieve **`PASS`** (zero summary clichés, zero college pitches, zero hallucinated numbers, and clean voice alignment).
