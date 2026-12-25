# Stage 4 — 11 PM Adversarial Reader Panel & Final Delivery

Only candidates that survive Stage 3 (`PASS`, or a cleaned `REVISE` with zero `KILL` violations) enter Stage 4. Score every surviving candidate through three independent, unforgiving reader personas.

## The 3 Critics (Score Each 1–10)

Adapt Critic #1 and #2 automatically to the active `audience` mode:

### 1. Gatekeeper Critic (Exhausted Reader in the Seat)
- **`undergrad_admissions` / `fellowship` — Exhausted Admissions Officer (Essay #38 of the Night):**
  - *Prompt lens:* *I have 3 minutes left for this file. Do my eyes glaze over in Sentence 1, or do I sit up?*
  - *Automatic deduction (-3 or more):* Coaching-agency polish, "look how quirky I am" try-hard energy, JHU Formula Trap, or "sameness" tropes (resume rehash, sports injury moral, mission-trip saviorism).
  - *Committee Advocacy & Roommate Test:* Verify it sounds like a real 17–18-year-old you'd want in a dorm/seminar, and draft the AO's **1-Sentence Committee Pitch**.
- **`pitch_cold` — 8:00 AM Tier-1 VC / Busy Executive (10-Second Inbox Delete Test):**
  - *Prompt lens:* *Do I know what they built, who it's for, and why it has momentum in 10 words—or do I archive it?*
  - *Automatic deduction (-3 or more):* Pleasantries, TAM traps (*"$50B market"*), hype buzzwords, or vague coffee/pick-your-brain asks.
- **`general` — Demanding Senior Editor (40-Open-Tabs Test):**
  - *Prompt lens:* *Does Sentence 1 pass the "Delete the First Sentence" test, or is it warm-up throat-clearing?*
  - *Automatic deduction (-3 or more):* Defensive caveats before the main claim, mobile wall-of-text density, or predictable thesis setup.
- **`short_video` — Swiping Thumb Critic (3-Second Retention Test):**
  - *Prompt lens:* *Do I stop scrolling before second 3 without feeling clickbait-scammed?*
  - *Automatic deduction (-3 or more):* Dead-air greetings (*"Hey guys"*), slow preamble, or a thumbnail/hook mismatch.
- **`social_thread` — 1.5-Second Feed Scroller (X / LinkedIn):**
  - *Prompt lens:* *Does line 1 force a pause in `<= 280` characters without reeking of engagement-bait?*
  - *Automatic deduction (-3 or more):* *"Thrilled to announce"*, *"Comment X below"*, or canned bro-etry formatting.
- **`speech_keynote` — Keynote Audience Member (First 15 Seconds):**
  - *Prompt lens:* *Do I put my phone down and lean forward when this is spoken aloud?*
  - *Automatic deduction (-3 or more):* Mic-checks, agenda slides, weak jokes, or breathless >28-word sentences.
- **`marketing_copy` — Skeptical Target Buyer (Schwartz Awareness & Ogilvy Test):**
  - *Prompt lens:* *Does this match my exact awareness stage with a concrete outcome rather than SaaS buzzwords?*
  - *Automatic deduction (-3 or more):* *"Revolutionary"*, *"best-in-class"*, or vague promises without mechanism/numbers.
- **`creative_fiction` — Page-1 Reader:**
  - *Prompt lens:* *Am I pulled into a distinct voice, sensory space, or strange baseline reality immediately?*
  - *Automatic deduction (-3 or more):* Weather/alarm-clock clichés, info-dumping backstory, or melodramatic adjectives.

### 2. Skeptical Specialist (Faculty PI / Domain Expert / Lead Investor)
- **Prompt lens (`faculty_sop` / `fellowship`):** *Would I trust this student with real data, ambiguous results, or a spot in my lab?*
- **Prompt lens (`pitch_cold` / `general`):** *Is there a real user insight, hard metric, or production reality here—or just consultant fluff?*
- **Automatic deduction (-3 or more):** Performative vocabulary (thesaurus stuffing), overstated claims, sycophancy toward a lab/faculty/investor, or romanticizing work instead of showing real craft.
- **What earns 9–10:** Precision, intellectual honesty, clear identification of a nontrivial constraint or user truth, and unpretentious tone.

### 3. Voice & Structural Payoff Editor
- **Prompt lens:** *Does this sound like the applicant's actual `voice_sample`, and does Sentence 4 follow naturally without a jarring gear-shift?*
- **Automatic deduction (-3 or more):** Vocabulary ceiling or sentence cadence far above the applicant's unedited writing sample; or a "bait-and-switch" hook whose curiosity gap has nothing to do with the actual essay body (`bridge_sentence` feels forced).
- **What earns 9–10:** Seamless transition into `bridge_sentence` and authentic rhythm match.

## Selection Rules
- **PACE & Goldilocks Check (apply across all 3 critics):**
  - *Prediction Error & Appraisal:* Does Sentence 1–2 genuinely break an expectation in an earned, credible way—not a cheap fake-out?
  - *Curvilinear Open-Loop:* Does it withhold the Act-3 resolution so the reader *must* read Sentence 4?
  - *Goldilocks Fluency & Semantic Speed:* Is syntax clean (zero jargon-stack overload) and does Sentence 2 execute a real conceptual Turn?
- **Institutional-Fit Audit (when a target university/program is named):**
  - Compare each surviving hook + kicker against Stage 1's **4-Line Target Style Brief** (`references/university_profiles.md`).
  - Deduct or cut if the tone/lens clashes with the target school's stated ethos (e.g., watering down STEM for Caltech, over-polished corporate sheen for Princeton/Georgia Tech, or generic praise that could swap blindly between MIT and UChicago).
- **Kill on sight** any candidate scoring `< 6` from **either** the Skeptical Professor (for `faculty_sop`/`fellowship`) or the Voice & Payoff Editor (any mode).
- Select the **Top 2–3 hooks** that offer the user a meaningful strategic choice (e.g., *highest epistemic authority* vs. *strongest narrative intrigue*).

## Final Presentation Format

Present results cleanly in this structure:

### 1. Top Hook Comparison
| Rank | ID | Mechanic | Stage 3 Lint | Admissions (1–10) | Skeptical Prof (1–10) | Voice & Payoff (1–10) | Best Strategic Fit |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |

### 2. Recommended Hooks (Top 2–3)
For each winner, include:
- **Hook Text** (exact copy-pasteable 1–3 sentences)
- **Sentence-4 Bridge** (showing how it connects directly into the body)
- **1-Sentence Committee Pitch** *(required for `undergrad_admissions` / `fellowship`)* — the vivid human summary an AO can repeat in committee
- **Target-School Fit** *(when a school/lab is named)* — 1 line confirming how the hook + kicker match that school's ethos without name-dropping
- **Fact Bank Grounding** (exact facts/numbers/sources used — zero invention)
- **Why It Works & Trade-off** (be candid about any risk, e.g., *"Sharpest for systems/hardware PIs, slightly too technical if read first by a non-specialist committee"*)

### 3. Why the Other Candidates Were Cut
1 concise bullet per cut candidate explaining the exact Stage 3 lint failure or Stage 4 panel objection so the user sees what traps were avoided.
