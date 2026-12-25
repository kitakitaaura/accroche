# Stage 1 — Three-Layer Deep Research & Applicant Excavation

## Layer A: Verified Taste & The Cliché Graveyard

### What Actually Stops Academic & Editorial Readers
Admissions officers spend **2–8 minutes** per application. Faculty professors reading PhD/MS Statements of Purpose skim dozens of files between grant deadlines and lab meetings. Neither group wants "creative writing" tricks that announce themselves as hooks.

- **`faculty_sop` (Professors / PIs — Stanford CS, MIT Comm Lab & Berkeley guidance):** Looking for future research colleagues. Despise childhood stories (*"When I was seven, my grandfather..."*), dictionary quotes, theatrical metaphors, and flattering name-drops. Never bury the lede: state your specific sub-field, research bottleneck, or empirical anomaly immediately, and prove competence inside Paragraph 1.
- **`undergrad_admissions` (Admissions Officers — Yale Admissions *What Works/Doesn't Work*, MIT Blog, JHU *Essays That Worked*):** As *Inside the Yale Admissions Office* stresses, the opening "sets the table" for who you are—not a thriller trailer. Officers explicitly reject grandiose quotes, thesaurus show-off vocabulary, deceptive fake-out cliffhangers, and pre-emptive thesis summaries, alongside MIT's *"Yankees Cap at a Yankees Game"* fallacy and the *"JHU Formula Trap"* (mundane anecdote → forced grand life lesson). Respond to *in medias res* grounding, real voice, and micro-mystery.
- **`fellowship`:** Requires both the intellectual urgency of `faculty_sop` and the distinctive human stakes of `undergrad_admissions`.
- **`general` (*Quanta*, *The New Yorker*, *The Atlantic*):** Built on the **Setup → Turn** architecture—pair a tactile, hyper-specific micro-observation with a sharp conceptual turn or empirical paradox.

### The 6 Structural Mechanics (Principles, Not Templates)

1. **`broken_model` (Empirical / Conceptual Anomaly)**
   - State a concrete expectation or standard rule that failed in an unexpected, measurable way.
   - *Best for:* `faculty_sop`, `fellowship`, STEM/social-science `undergrad_admissions`.
2. **`micro_artifact` (Hyper-Specific Concrete Oddity)**
   - Open on one verifiable, slightly strange object, number, marginal note, or cost constraint that implies an entire obsession behind it.
   - *Best for:* `undergrad_admissions`, `faculty_sop`, `fellowship`.
3. **`counterintuitive_claim` (Quiet Challenge + Immediate Proof)**
   - Assert a non-obvious, grounded claim that flips conventional wisdom in the field or hobby, and immediately back it in Sentence 2 with lived action.
   - *Best for:* `faculty_sop`, `fellowship`, `general`.
4. **`in_medias_res_friction` (Mid-Craft / Mid-Decision Tension)**
   - Drop directly into a real troubleshooting impasse, design trade-off, or awkward failure—focused on craft/judgment friction, zero Hollywood melodrama.
   - *Best for:* `undergrad_admissions`, `faculty_sop`.
5. **`unexpected_collision` (Authentic Two-World Juxtaposition)**
   - Place two genuinely unrelated domains from the applicant's real life side-by-side in Sentence 1 where one unexpectedly illuminates or breaks the other.
   - *Best for:* `undergrad_admissions`, `fellowship`.
6. **`disarming_admission` (Self-Implicating Epistemic Honesty)**
   - Admit a specific, falsifiable mistake or naive assumption the applicant held—demonstrating intellectual maturity and earning instant reader trust.
   - *Best for:* `faculty_sop`, `undergrad_admissions`, `fellowship`.

### The Cliché Graveyard (Automatic Kills)
- **Childhood awakenings:** *"Ever since I was young..."*, *"From a young age..."*, *"For as long as I can remember..."*
- **Dictionary definitions:** *"Merriam-Webster defines resilience as..."*
- **Famous quotes:** Opening with Einstein, Aristotle, Maya Angelou, or Steve Jobs.
- **Movie-trailer melodrama:** *"The fluorescent lights hummed"*, *"Time seemed to slow down"*, *"My heart pounded"*, *"The buzzer sounded"*, *"Hit me like a wrecking ball"*, *"The smell of ozone"*.
- **Stock admissions epiphanies:** *"Little did I know..."*, *"That moment changed my life"*, *"Ignited a passion"*, *"Opened my eyes to"*, *"In today's fast-paced world..."*
- **Sycophancy (`faculty_sop`):** *"Ever since I read Dr. X's groundbreaking paper..."*, *"I have long admired your pioneering lab..."*, *"prestigious institution"*, *"dream program"*.
- **AI Structural Tells:** Antithesis crutches (*"It wasn't just X—it was Y"*, *"Not just A, but B"*), purple-prose lexicon (*tapestry, symphony, delve, testament, crucible, beacon, catalyst, labyrinth, mosaic, interplay, embark, unravel, hidden world, profoundly, transformative*).

---

## Layer B: Target & Faculty Deep-Research Protocol

Run live web search whenever the user specifies a school, department, lab, professor, or fellowship:

1. **For `faculty_sop` (Target Lab / Professor / Department):**
   - Search the PI's recent 2–3 years of papers, preprints, talks, or lab "Join Us" / research philosophy pages.
   - Identify **what unsolved tension or methodological bottleneck** the lab actually wrestles with (e.g., *sim-to-real failure modes*, *noisy low-resource labels*, *non-equilibrium thermodynamics*, *reproducibility under cost constraints*).
   - **Anti-Sycophancy Rule:** Do **NOT** flatter or cite the professor by name in the 1–3 sentence hook. Use the research strictly to pick the angle from the applicant's *own* work that resonates with that intellectual itch.

2. **For `undergrad_admissions` / `fellowship` (Target Institution / Program):**
   - Read [university_profiles.md](university_profiles.md) and execute its **3-Step Live-Search Checklist** (official admissions blog/podcast, current-cycle supplemental criteria/division split, school-specific essay traps).
   - Output the **4-Line Target Style Brief** before Stage 2 (`Target & Mode`, `Institutional Ethos`, `Opening & Ending Calibration`, `School-Specific Trap to Avoid`) so Stages 2, 4, and 5 stay locked to that school's real ethos without cheesy name-dropping.

---

## Layer C: Optional Applicant Excavation & Verified Fact Bank

**Never write hooks from fabricated details.** Handle raw material in two modes:

- **Fast-Track Mode (Default when material is rich or user says `skip`):** If the user already gave concrete facts, project notes, or a rough draft—or replies `skip`—extract `facts.json` immediately and proceed straight to Stage 2.
- **Optional Excavation Prompt (When input is still generic/thin):** Present these questions with an explicit opt-out header:
  > *Optional — answer whichever 2–3 spark a concrete memory, or reply `skip` to work straight from what you already shared:*

1. **The Broken Expectation:** *What is one thing you built, tested, read, or tried where the result embarrassed your initial assumption—and what specific number, error, or symptom gave it away?*
2. **The Hyper-Specific Artifact:** *Name one cheap, weird, or hyper-specific tool, measurement, line of code, archival note, or physical object from your work (exact dollar cost, latency, date, sample size, or phrase).*
3. **The Field Pet Peeve:** *What do textbooks, peers, or standard explanations in your interest area quietly gloss over or get wrong?*
4. **The 2 A.M. Rabbit Hole:** *What small, ungraded question pulled you down a rabbit hole when nobody was watching or grading you?*
5. **The Changed Mind:** *What did you genuinely believe 1–2 years ago about your field/community that you would now argue against?*
6. **The Payoff / Essay Arc (Ending Takeaway Optional):** *Once the reader finishes Sentence 3, where roughly does this essay go next?* *(You do NOT need to know your ending takeaway—Stage 5 generates and lints earned endings automatically. For `undergrad_admissions`, see [common_app_guide.md](common_app_guide.md) and note whether the essay is **Narrative** or **Montage**.)*
7. **Optional Voice, Activities & Taste Calibration (`voice_sample` / `activities` / `taste_refs`):** *Optionally paste (a) 1–2 paragraphs of unedited writing for Voice Lock, (b) your Common App Activities List or CV bullets so Stage 3 prevents redundancy (`--activities`), and/or (c) 1–2 admired openings (`taste_refs`).*

### Verified Fact Bank Format (`facts.json`)
Before Stage 2, compile every verified fact, number, entity, and constraint into a JSON list of strings so `scripts/hook_lint.py` can enforce strict Fact-Lock:

```json
[
  "Built a low-cost soil-respiration sensor using a $9 thermistor",
  "First test showed backyard lawn producing more CO2 than a compost pile at midnight",
  "Spent three weeks recalibrating the thermistor before finding the bug",
  "Copied textbook respiration equation without checking its humidity assumptions"
]
```

**Explicit Fictional / Demo Runs Only:** When the user explicitly asks to "hallucinate it," "make up a candidate," or run a synthetic test, wrap the invented facts with `"synthetic": true` and pass `--synthetic` to `hook_lint.py` (Fact-Lock still enforces consistency against this list so invented drafts don't drift mid-essay):

```json
{
  "synthetic": true,
  "facts": [
    "Marched baritone for two seasons behind the bleachers at 144 BPM",
    "Brass tech taped a $3 bubble level to the baritone bell to stop flinching"
  ]
}
```

Never use `synthetic: true` on a real user's application, SOP, pitch, or draft.
