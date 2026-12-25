# Universal Hook Styles & All-Purpose Playbooks (10 Modes, 12 Styles)

Read this guide whenever drafting hooks for **`short_video`**, **`social_thread`**, **`speech_keynote`**, **`marketing_copy`**, or **`creative_fiction`**—or when selecting 6 divergent styles for any audience mode in Stage 2.

---

## Section A — The 12 Universal Hook Styles

### Core High-Trust Styles (1–6)
1. **`broken_model` (Empirical / Conceptual Anomaly):** State a standard rule or expectation that failed in a concrete, measurable way. *Mechanism:* PACE Prediction Error.
2. **`micro_artifact` (Hyper-Specific Oddity):** Open on one odd physical object, number, or cost constraint implying a bigger obsession. *Mechanism:* Brysbaert concreteness anchoring.
3. **`counterintuitive_claim` (Challenge Consensus):** Flip conventional wisdom in Sentence 1 and back it immediately with lived proof. *Mechanism:* Cognitive dissonance.
4. **`in_medias_res_friction` (Mid-Action Tension):** Drop mid-crisis, mid-failure, or mid-decision without preamble. *Mechanism:* Mirror neurons / immediate orientation.
5. **`unexpected_collision` (Two-World Juxtaposition):** Collide two seemingly unrelated domains sharing a real mechanism or irony. *Mechanism:* Pattern interrupt + analogical surprise.
6. **`disarming_admission` (Self-Implicating Honesty):** Admit a real, falsifiable blunder or blind spot upfront. *Mechanism:* Drops reader skepticism instantly.

### Cross-Media Expansion Styles (7–12)
7. **`pattern_interrupt` (Habituation Reset):** Sharp command, contradiction, or surprising contrast that breaks scroll autopilot (*"Stop tuning hyperparameters until you check your tokenizer"*). *Best for:* `short_video`, `social_thread`, `general`.
8. **`curiosity_loop` (Zeigarnik Open Loop):** Open a specific, high-stakes puzzle or promised payoff and delay closure (*"We tested 14 open weights models on one broken prompt—number four broke our eval."*). *Best for:* `short_video`, `social_thread`, `general`. *(Anti-Cloning Guard: pair with concrete specifics; never use generic clickbait.)*
9. **`pain_agitate` (Acute Frustration / PAS):** Name a specific, visceral friction the target user suffers right now before hinting at relief. *Best for:* `marketing_copy`, `pitch_cold`, `social_thread`.
10. **`what_is_vs_could_be` (Nancy Duarte Spark):** Contrast the painful present status quo against a vivid, radically better alternative. *Best for:* `speech_keynote`, `marketing_copy`, `fellowship`.
11. **`visual_prop_disconnect` (Prop / Frame Clash):** Pair an unexpected physical prop or `[VISUAL]` frame with a contrasting `[VERBAL]` statement. *Best for:* `short_video`, `speech_keynote`.
12. **`strange_normal` (Enigmatic Baseline / World-Build):** State an unusual reality or character rule in deadpan, matter-of-fact prose (*"My mother had four rules for dealing with the dead..."*). *Best for:* `creative_fiction`, `general`.

*(Optional domain variants: `statistical_anchor` [shocking concrete stat] and `historical_parallel` [unexpected century-old parallel] map cleanly onto `micro_artifact` or `unexpected_collision`.)*

---

## Section B — Recommended 6-Style Divergent Set per Audience Mode

Use this table in **Stage 2** to pick 6 orthogonal styles for the active `audience`:

| Audience Mode | Recommended 6 Styles for Stage 2 |
| :--- | :--- |
| `undergrad_admissions`, `faculty_sop`, `fellowship` | `broken_model`, `micro_artifact`, `counterintuitive_claim`, `in_medias_res_friction`, `unexpected_collision`, `disarming_admission` |
| `pitch_cold` | `micro_artifact`, `broken_model`, `pain_agitate`, `counterintuitive_claim`, `disarming_admission`, `what_is_vs_could_be` |
| `general` | `broken_model`, `in_medias_res_friction`, `counterintuitive_claim`, `unexpected_collision`, `curiosity_loop`, `pattern_interrupt` |
| `short_video` | `pattern_interrupt`, `curiosity_loop`, `visual_prop_disconnect`, `in_medias_res_friction`, `counterintuitive_claim`, `disarming_admission` |
| `social_thread` | `counterintuitive_claim`, `pattern_interrupt`, `curiosity_loop`, `micro_artifact`, `pain_agitate`, `disarming_admission` |
| `speech_keynote` | `what_is_vs_could_be`, `visual_prop_disconnect`, `curiosity_loop`, `counterintuitive_claim`, `disarming_admission`, `in_medias_res_friction` |
| `marketing_copy` | `pain_agitate`, `what_is_vs_could_be`, `counterintuitive_claim`, `micro_artifact`, `pattern_interrupt`, `curiosity_loop` |
| `creative_fiction` | `strange_normal`, `in_medias_res_friction`, `micro_artifact`, `unexpected_collision`, `disarming_admission`, `curiosity_loop` |

---

## Section C — Playbooks for the 5 All-Purpose Modes

### 1. `short_video` (TikTok, Reels, YouTube Shorts, YT First 15s — Paddy Galloway Retention Rules)
- **Budget:** 6–28 spoken words (1–3 crisp phrases; 0–3 seconds). Cut every breath, filler, and greeting.
- **Format:** Deliver the spoken hook (`text`), and optionally pair `[VISUAL]` + `[TEXT ON SCREEN]` cues inside `bridge_sentence` or notes.
- **Trap Kills (`VIDEO_DEAD_GREETING`):** Never open with *"Hey guys"*, *"What's up guys"*, *"Welcome back to my channel"*, *"In this video I'm going to..."*, or *"Before we start, hit subscribe."*

### 2. `social_thread` (X/Twitter, LinkedIn, Bluesky)
- **Budget:** 8–45 words, strictly **`<= 280` characters** (`SOCIAL_OVER_280` flags > 280 chars). Must stop a scrolling thumb in 1.5 seconds.
- **Formulas That Work:** Hard case-study metric (`We went from A to B...`), industry lie / contrarian observation, or 1–2 punchy whitespace lines.
- **Trap Kills (`SOCIAL_SPAM_BAIT`):** Never use *"Like and retweet"*, *"Comment X below"*, *"I'm thrilled/excited to announce"*, *"Humbled and honored"*, or *"Repost this if you agree."*

### 3. `speech_keynote` (TED Talks, Keynotes, Presentations — Chris Anderson & Nancy Duarte)
- **Budget:** 10–55 words; **every sentence must stay breath-friendly (`<= 28` words)** (`SPEECH_BREATH_RUNON`).
- **What Works in First 15s:** Dramatic/direct question, startling concrete stat, holding up a physical prop, or Duarte's *"What Is vs. What Could Be"* contrast.
- **Trap Kills (`SPEECH_DEAD_OPEN`):** Never open with *"Can everyone hear me?"*, *"Thank you so much for having me"*, *"Good morning everyone"*, *"Today I'm going to talk about..."*, or an agenda slide.

### 4. `marketing_copy` (Landing Page H1/H2, Ads, Email Subject Lines — Schwartz & Ogilvy)
- **Awareness Fit (Eugene Schwartz):** Match the buyer's stage—*Unaware* (symptom/identity), *Problem-Aware* (pain), *Solution-Aware* (mechanism), *Product-Aware* (proof/objection), *Most-Aware* (offer + CTA).
- **Budget:** 4–22 words (1–2 crisp lines). Follow Ogilvy: specific numbers, timeframes, and concrete benefits outperform clever puns 5-to-1. Pair **H1 (Big Promise)** with **H2 (Mechanism)** when appropriate.
- **Trap Kills (`COPY_VAGUE_HYPE`):** Never write *"revolutionary solution"*, *"next-generation platform"*, *"best-in-class"*, *"elevate your..."*, *"unlock your full potential"*, *"seamless experience"*, or *"all-in-one solution."*

### 5. `creative_fiction` (Short Stories, Novels, Narrative Scripts)
- **Budget:** 6–60 words. Prioritize sensory immersion, distinct narrator voice, or a premise-breaking baseline rule (`strange_normal`).
- **Trap Kills (`FICTION_CLICHE_OPEN`):** Never open with *"It was a dark and stormy night"*, *"Once upon a time"*, waking up to an alarm clock, or *"Let me introduce myself."*
