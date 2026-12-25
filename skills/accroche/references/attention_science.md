# Attention Science — Peer-Reviewed Evidence Behind Unforgettable Openings

Every rule in `Accroche` is grounded in cognitive science, psycholinguistics, neuroeconomics, and large-scale empirical A/B studies—not copywriting folklore.

## 1. The 8 Empirical Foundations

1. **Loewenstein (1994), *Psychological Bulletin* 116(1), 75–98** — *"The Psychology of Curiosity: A Review and Reinterpretation"*
   - Curiosity is a **cognitively induced deprivation** triggered when attention locks onto a specific, salient gap between what the reader knows and what they suddenly realize they want to know.
   - *Rule:* Generic curiosity (*"I wondered about science"*) fails; the reader needs a **concrete reference frame** before a gap feels urgent.

2. **Aubin Le Quéré & Matias, *Scientific Reports*** — *"When curiosity gaps backfire: effects of headline concreteness on information selection decisions"* (meta-analysis of 8,977 A/B experiments)
   - Engagement follows a **curvilinear (inverted-U) relationship** with concreteness/information density:
     - **Too vague:** Ambiguity feels like clickbait (*"I don't even know what this is about"*).
     - **Too resolved:** Giving away the full conclusion closes the gap immediately (*"I already know how it ends"*).
   - *Rule:* Give concrete situational grounding (`$2 sponge`, `6:15 AM`, `backyard turf`), then stop **just short** of the conceptual resolution so the reader *must* read Sentence 4.

3. **Kang et al. (2009), *Psychological Science* 20(8), 963–973** (*"The Wick in the Candle of Learning"*) & **Gruber & Ranganath (2019), *Trends in Cognitive Sciences*** (*PACE Framework: Prediction, Appraisal, Curiosity, Exploration*)
   - Prediction errors trigger epistemic curiosity, activate dopaminergic midbrain/caudate reward circuitry, and enhance hippocampal memory encoding for what comes immediately afterward.
   - **Critical catch (Appraisal):** In Gruber & Ranganath's PACE loop, the brain rapidly *appraises* whether the surprise is genuine and resolvable. Cheap thriller fake-outs or inflated melodrama fail Appraisal—switching attention off into skepticism.

4. **Kidd, Piantadosi & Aslin (2012), *PLOS ONE*** (*"The Goldilocks Effect"*) & **Hale / Levy Surprisal Theory** ($\text{Surprisal} = -\log P(\text{word} \mid \text{context})$)
   - Attention peaks at **intermediate surprisal and complexity**.
   - Low-surprisal openings (*"Ever since I was young..."*, clichés) induce instant skimming; ultra-high-surprisal jargon stacks (*"thermomechanical diagnostics expeditiously elucidated..."*) cause abandonment.

5. **Freeling, Doubleday & Connell (2019), *PNAS* 116(2), 341–343** — *"How can we boost the impact of publications? Try better writing"*
   - High-impact papers immediately ground the reader in concrete context, eliminate multi-noun stacks (*noun chunks*), and strip out defensive hedging (*"somewhat"*, *"essentially"*, *"potentially"*).

6. **Boyd, Blackburn & Pennebaker (2020), *Science Advances* 6(32), eaba2196** — *"The narrative arc"* (~60,000 texts)
   - Engaging texts obey a clean linguistic sequence: **Staging** (concrete nouns/scene orientation) → **Plot Progression** (action/tension) → **Cognitive Tension & Resolution** (late-stage reflection words like *realize*, *learned*, *because*).
   - *Rule:* Dropping Act-3 reflection/moralizing (*"This taught me the value of..."*) into Sentences 1–2 collapses the narrative arc before it starts.

7. **Toubia, Berger & Eliashberg (2021), *PNAS*** — *"How quantifying the shape of stories predicts their success"*
   - **Semantic speed** (conceptual distance covered per text unit) and trajectory shape predict audience evaluation and citation impact.
   - *Rule:* Sentence 2 must execute a real conceptual **Turn** from Sentence 1—never paraphrase or linger on the same claim.

8. **Brysbaert, Warriner & Kuperman (2014), *Behavior Research Methods* 46(3), 904–911** — *"Concreteness ratings for 40 thousand generally known English word lemmas"*
   - Imageable, concrete nouns and physical verbs anchor working memory faster than abstract nominalizations (`innovation`, `resilience`, `potential`, `optimization`).

---

## 2. The 4 Operational Laws of Attention Capture

Use these 4 laws across Stage 2 drafting, Stage 3 linting (`hook_lint.py`), and Stage 4 scoring:

1. **PACE Prediction Error:** Sentence 1–2 must violate an expected baseline (a broken model, absurd constraint, or surprising juxtaposition) in a way that passes the reader's **Appraisal** check as authentic and earned.
2. **Curvilinear Open-Loop:** Ground the reader in high-concreteness details (`Brysbaert` high-concreteness nouns + verified numbers), **and withhold the Act-3 moral/solution** (`Boyd/Pennebaker`, `Aubin Le Quéré & Matias`) so the loop stays open into Sentence 4.
3. **Goldilocks Fluency:** Keep syntax clean and free of stacked nominalizations or defensive hedges (`Kidd`, `Freeling`)—surprise comes from *what happened*, not thesaurus-heavy diction.
4. **High-Speed Setup → Turn:** Sentence 2 must move conceptually beyond Sentence 1 (`Toubia` semantic speed), turning a concrete observation into an intellectual or narrative stake.
