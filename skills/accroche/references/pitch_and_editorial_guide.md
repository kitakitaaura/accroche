# Pitch & Editorial Guide (`pitch_cold` and `general`)

Read this guide whenever `audience=pitch_cold` or `audience=general`. It applies the exact anti-slop rules used by tier-1 investors, busy executives, and senior editors—zero clickbait, zero buzzwords, zero throat-clearing.

---

## Section A — `pitch_cold` (YC / Paul Graham / Sequoia VC & Executive Cold Emails)

Top investors and executives scan dozens of cold notes a week. **AI-polished "hard-hitting journalistic" prose** and generic hype trigger instant deletion.

### 1. The 3-Sentence High-Signal Architecture
1. **Product + Target User (First 10 Words) OR Thesis Link:** Explain *what it is* and *who it's for* in plain English—or link directly to a thesis/paper/investment they published.
2. **User Insight OR Credibility Anchor:** *Paul Graham's #1 rule:* state a counterintuitive truth learned by watching real users struggle, or your unfair founder-market background.
3. **Hard Traction Proof:** Concrete numbers (`$42K MRR`, `25% MoM`, `40 design partners`, `1,200 active devs`).

### 2. The Pitch Graveyard (Instant Delete)
- **Pleasantries & Filler:** *"Hope this email finds you well"*, *"I am reaching out to..."*
- **The TAM Trap:** *"Targeting a \$50B untapped market"*, *"multi-billion-dollar enterprise workflow space"* (amateurs substitute market size for product truth).
- **Hype Lexicon:** *"visionary founders"*, *"cutting-edge AI"*, *"game-changing"*, *"disrupting the industry"*, *"synergy"*, *"massive interest"*.
- **Vague CTAs:** *"pick your brain"*, *"grab coffee sometime"*, *"touch base soon"*. Replace with a concrete, low-friction next step (*"Free for a 10-minute Zoom Tuesday at 2 PM?"*).

### 3. `pitch_cold` Exemplars (Absorb Mechanism, Never Clone Syntax)
- **Traction Cold Note:** *"We built [Product], an open-source tool that lets backend engineers write database migrations in plain SQL instead of custom DSLs. We're at \$42K MRR, growing 25% MoM, with 40 design partners live."*
  - *Mechanism:* Product + user in Sentence 1, undeniable velocity in Sentence 2.
- **YC User-Insight Pitch:** *"After interviewing 50 logistics managers, we found they spend 4 hours a day reconciling spreadsheets because legacy ERPs crash on multi-stop routing."*
  - *Mechanism:* Quantified user friction exposes *why* existing tools fail before pitching the solution.
- **Sequoia Relevance + Credibility Note:** *"Seeing your recent seed work on developer security, I spent 4 years leading infra at Stripe before building [Product] to catch leaked IAM tokens in CI."*
  - *Mechanism:* Earned relevance + concrete domain authority without flattery.

---

## Section B — `general` (Substack, Technical Blogs, Op-Eds & Longform)

Readers on a phone or with 40 open browser tabs bounce within 5 seconds of a warm-up intro.

### 1. Editorial Lede Rules
- **The "Delete the First Sentence" Test:** Highlight Sentence 1 and delete it—if Sentence 2 is sharper, Sentence 1 was throat-clearing (*"Lately, I've been thinking about..."*, *"Code reviews are an important part of..."*).
- **Lead with Tension or a Broken System:** Start inside a failed production deploy, a shocking metric, or a contrarian thesis that flips industry consensus.
- **Postpone the Curse of Knowledge:** Move caveats, edge cases, and footnotes below Paragraph 2. Clear the main highway of the argument first.
- **Mobile Rhythm & White Space:** Keep paragraphs to **1–3 sentences**, alternate short punchy sentences with explanatory ones, and open one explicit **curiosity loop** early.

### 2. Editorial Kicker Options (Endings)
- **Circular Callback:** Return to Sentence 1's image or bug with transformed stakes.
- **Forward Horizon:** Show what breaks next if the industry ignores the warning.
- **Sharp Debate Question:** Leave readers with one concrete tension worth arguing over—never *"In conclusion, architecture matters..."*.

### 3. `general` Exemplars
- **Production-Failure Tech Lede:** *"We spent three weeks tuning our Postgres query planner, only to watch checkout latency spike to 14 seconds the minute we shipped because of one missing partial index."*
  - *Mechanism:* Effort + specific metric + crisp root-cause irony.
- **Contrarian Op-Ed Lede:** *"Design patterns are quietly making your codebase slower to change."*
  - *Mechanism:* Short, falsifiable thesis challenging sacred dogma; Sentence 2 must immediately back it with concrete engineering evidence.
