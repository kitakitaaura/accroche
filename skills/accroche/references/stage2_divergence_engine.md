# Stage 2 — Forced-Divergence Candidate Generation

Asking an LLM to "write 5 hooks" produces 5 slight rewordings of the same cliché. Before drafting, read `references/exemplar_bank.md` for taste priming (and obey its Anti-Cloning Guard so no candidate copies an exemplar's surface syntax). Force structural diversity by generating **6 orthogonal candidates** that vary along **both** mechanic and Fact Bank anchor.

## Non-Negotiable Constraints
1. **Six Distinct Hook Styles:** Read `references/universal_hook_styles.md` and select the **6 recommended styles** for the active `audience` mode (e.g., the 6 core high-trust mechanics for academic/admissions; `pattern_interrupt`, `curiosity_loop`, `pain_agitate`, `what_is_vs_could_be`, `visual_prop_disconnect`, `strange_normal`, etc. for creator/copy/speech/fiction).
   - *Note for `faculty_sop`:* Every style must stay crisp, analytical, and free of creative-writing melodrama.
   - *Note for `short_video` / `marketing_copy`:* For `short_video`, optionally put `[VISUAL]` / `[TEXT ON SCREEN]` cues in `bridge_sentence`; for `marketing_copy`, put H1 in `text` and H2 subhead in `bridge_sentence`.
2. **Distinct Fact Bank Anchors:** Do not reuse the exact same centerpiece anecdote across all 6 candidates. Pull different angles/numbers/artifacts from `facts.json`.
3. **Mode-Appropriate Word Budget:** Respect the target budget for the active `audience` (`25–65` words for essays/SOPs; `6–28` words for `short_video`; `<= 280` chars for `social_thread`; `<= 28` words/sentence for `speech_keynote`; `4–22` words for `marketing_copy`).
4. **Zero Throat-Clearing:** Start where the friction or concrete artifact actually begins. Cut introductory adverbs (*"Recently,"*, *"Interestingly,"*) and closing thesis-summary padding.
5. **Mandatory Sentence-4 Bridge:** Every candidate must include a `bridge_sentence` proving the hook cleanly hands off to the rest of the essay (no orphaned "shock" openers).
6. **Attention-Science Laws (`references/attention_science.md`):**
   - **Keep the Loop Open:** Never close the curiosity gap with an Act-3 moral (*"This taught me..."*, *"Ultimately I learned..."*).
   - **High-Speed Setup → Turn:** Sentence 2 must introduce a genuine conceptual or empirical shift from Sentence 1—never paraphrase Sentence 1.
   - **Goldilocks Fluency:** Strip defensive hedges (*"somewhat"*, *"essentially"*, *"potentially"*) and stacked nominalizations (`-tion/-ment/-ity` chains).

## Contrast Examples (Calibrate Quality Bar)

### `faculty_sop` Example (Topic: Low-cost soil respiration sensor)
- **Bad (Default LLM Slop — Fails Stage 3):**
  *"Ever since I was young, I have been fascinated by the hidden world beneath our feet. It wasn't just dirt—it was a silent symphony of life waiting to be decoded."*
  *(Why it fails: childhood awakening, `hidden world`, `It wasn't just X—it was Y`, `silent symphony`, 0 concrete facts.)*
- **Good (`broken_model` — Passes Stage 3 & 4):**
  *"My first soil-respiration sensor proved that my backyard lawn was somehow producing more CO2 than a compost pile at midnight. It took three weeks of recalibrating a $9 thermistor before I realized the bug wasn't in my code—it was in the textbook equation I had copied without checking its humidity assumptions."*
  *(Wait—check the Stage 3 lint rule on `"wasn't in X—it was in Y"`! Notice how that phrasing flirts with AI antithesis! Prefer crisp causal prose without the em-dash antithesis crutch:)*
  *"My first soil-respiration sensor proved that my backyard lawn was producing more CO2 than a compost pile at midnight. After three weeks of recalibrating a $9 thermistor, I traced the error to a textbook gas-flux equation whose humidity assumptions failed in damp turf."*

### `undergrad_admissions` Example (Topic: Amateur radio astronomy)
- **Bad (Default LLM Slop — Fails Stage 3):**
  *"As Carl Sagan once said, somewhere something incredible is waiting to be known. Little did I know that a crisp autumn morning in my garage would spark my lifelong passion for astrophysics."*
- **Good (`micro_artifact` / `in_medias_res_friction`):**
  *"I spent three months soldering a 20 MHz dipole antenna out of copper plumbing pipe just to hear radio storms on Jupiter. For the first eleven weeks, all I recorded was my neighbor's garage door opener."*

## Required JSON Output Schema (`candidates.json`)

Write all 6 candidates into a JSON array matching this schema before calling `scripts/hook_lint.py`:

```json
[
  {
    "id": "cand_1",
    "mechanic": "broken_model",
    "fact_refs": [
      "backyard lawn CO2 anomaly",
      "$9 thermistor",
      "three weeks",
      "humidity assumptions in textbook equation"
    ],
    "text": "My first soil-respiration sensor proved that my backyard lawn was producing more CO2 than a compost pile at midnight. After three weeks of recalibrating a $9 thermistor, I traced the error to a textbook gas-flux equation whose humidity assumptions failed in damp turf.",
    "bridge_sentence": "That calibration failure pushed me to build a moisture-compensated chamber and later ask how field sensors bias national carbon-flux datasets."
  }
]
```
