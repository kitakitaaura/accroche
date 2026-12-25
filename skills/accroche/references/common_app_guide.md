# Common App Personal Statement Guide (`undergrad_admissions`)

Read this guide whenever `audience=undergrad_admissions`. Built from official admissions rubrics, lawsuit/transparency disclosures, and former officer commentary across **Harvard, Stanford, Yale, MIT, Johns Hopkins, and Georgia Tech**.

---

## 0. What Actually Gets Files Accepted (Holistic Committee Reality)

At 3–5% acceptance rates, **80–90% of applicants clear the academic bar**. Holistic review is a 1–6 rating and sorting system where essays decide **Personal Rating / Intellectual Vitality** and **Committee Advocacy**:

1. **The "Spike" vs. the Generalist Trap:** Committees build a *balanced class*, not balanced individuals. A 4.0/1550 generalist across 5 disconnected clubs gets replaced; an unmistakable **Spike** (deep, verifiable obsession in 1–2 areas) stands out.
2. **File Coherence ("Receipts & Cross-Checking"):** Officers actively cross-check your personal statement against your **Activities List** (the receipts) and **Teacher Recommendations** (third-party validation). Never duplicate the Activities List, *and* never project a persona your activities/recs contradict.
3. **The Regional Advocate:** Your regional specialist reads in **8–12 minutes** and must pitch you to dozens of committee members who haven't read your essay word-for-word. Your essay is their primary human weapon in that room.

---

## 1. What Selective Colleges Actually Evaluate (8–12 Minute Read)

Admissions officers (AOs) spend roughly **8 to 12 minutes** on an entire application. Because thousands of applicants have similar GPAs and test scores, the 650-word personal statement is **not** a graded English paper—it is a **humanizing and committee-advocacy tool**:

1. **How You Think (Insight > Event):** Your transcript and Activities List already state *what* you did. The essay shows *how your mind notices, doubts, connects, and reflects*.
2. **Core Values & Character:** What you pay attention to when nobody is grading you (intellectual vitality, humor, empathy, stubborn curiosity, self-awareness).
3. **Authentic Teenage Voice:** Reads like a sharp, genuine 17- or 18-year-old speaking—never like an adult PR consultant, corporate press release, or thesaurus dump.
4. **The Roommate Test & Committee Advocacy:** When the AO pitches your file in committee, they need one vivid, memorable human handle (*"Why this kid? What do they add to our dorms and seminars?"*).

---

## 2. The 650-Word Fork: Narrative vs. Montage

Before writing Sentence 1, identify which structural lane the essay uses:

- **Narrative (Single Story — Change Over Time):**
  - *Best for:* High-stakes failures, turning points, or mindset shifts over one focused arc.
  - *Rule:* Protect at least **~40% of the 650 words for reflection**—don't burn Sentences 1–3 on long chronological setup.
  - *Best opening mechanics:* `in_medias_res_friction`, `broken_model`, `disarming_admission`.
- **Montage (Mosaic — Depth of Character):**
  - *Best for:* A unifying lens, obsession, or quirk traced across 3–4 separate moments/domains.
  - *Rule:* Never let a montage devolve into a club laundry list. Sentence 1 must establish the *unifying conceptual thread* or vivid micro-artifact that ties the snapshots together.
  - *Best opening mechanics:* `micro_artifact`, `unexpected_collision`, `counterintuitive_claim`.

---

## 3. The "Sameness" Graveyard & Topic Salvage Protocol

Georgia Tech, Harvard, and Yale officers warn most strongly against **"sameness"**—predictable scripts where readers know Sentence 10 after reading Sentence 1:

- **Sports Injury / "The Big Game" Play-by-Play:** *"The scoreboard read 48–49, sweat stung my eyes..."* → predictable arc (*"learned the true meaning of teamwork"*).
- **Mission Trip / Voluntourism Epiphany:** *"I went there to change their lives, and they ended up changing mine"* → signals sheltered privilege rather than sustained commitment.
- **Resume Rehash (Prose CV):** *"In ninth grade I joined X, by tenth grade I was captain of Y..."* → duplicates the Activities List verbatim.
- **Thriller Fake-Out:** Staged emergency or fake crisis revealed in Paragraph 2 to be a spelling bee or violin audition → feels manipulative.
- **Grand Universal Declarations:** *"Since the dawn of time, humanity has struggled..."* → says zero about the applicant.

### The 3-Step Topic Salvage Rule & Automatic Salvage Micro-Interview
If an applicant genuinely wants to write about sports, service, or a familiar life event, **never reject the topic blindly—salvage the treatment.** Whenever Stage 1 detects a high-risk "Sameness" topic (sports injury, big game, mission trip, robotics/debate tournament, moving schools, generic volunteering), automatically run this **optional 3-question micro-zoom** before Stage 2:
1. **30-Second Micro-Moment:** *Skip the whole season or trip—what is one awkward, funny, or quiet 30-second moment nobody else noticed?*
2. **Physical Object / Weird Detail:** *Name one specific physical object, smell, tool, or line of dialogue from that moment.*
3. **Broken Assumption:** *What petty or naive expectation did you have going in that turned out to be wrong?*

Use those answers (or proceed via Fast-Track if `skip` is given) to enforce:
1. **Zoom In to 30 Seconds** instead of the macro-arc.
2. **Pass the Swap Test** on an un-Googlable detail.
3. **Shift to Internal Logic** rather than plot recap.

*(Tip: If the user supplies their 10 Common App Activities blurbs in `activities.txt`, pass `--activities activities.txt` to `hook_lint.py` so Stage 3 blocks any hook that duplicates the Activities List.)*

---

## 4. The Two Pre-Submission Audits (Run in Stage 4)

1. **The Read-Aloud Teenager Check:** Read Sentences 1–3 aloud. If your close friends or a favorite teacher wouldn't recognize the cadence as yours, strip the ornate diction.
2. **The 1-Sentence Committee Pitch:** After reading the hook + `bridge_sentence`, write the exact 1-sentence pitch an AO could repeat in committee. If the pitch sounds generic (*"Hardworking STEM student who likes helping others"*), the hook isn't sharp enough yet.
