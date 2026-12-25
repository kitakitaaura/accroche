"""Unit tests for accroche Stage-3 deterministic linter and skill packaging."""

from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys
import unittest
import zipfile


ACCROCHE_ROOT = Path(__file__).resolve().parent.parent
SKILL_DIR = ACCROCHE_ROOT / "skills" / "accroche"
LINT_SCRIPT = SKILL_DIR / "scripts" / "hook_lint.py"
DIST_ZIP = ACCROCHE_ROOT / "dist" / "accroche-skill.zip"

sys.path.insert(0, str(LINT_SCRIPT.parent))
import hook_lint  # noqa: E402


class TestHookLint(unittest.TestCase):
    def test_strong_faculty_sop_hook_passes(self) -> None:
        facts = [
            "Built a low-cost soil-respiration sensor using a $9 thermistor.",
            "First test showed my backyard lawn producing more CO2 than a compost pile at midnight.",
            "Spent three weeks recalibrating the thermistor before tracing the error.",
            "The textbook gas-flux equation failed because of damp turf humidity assumptions.",
        ]
        hook = (
            "My first soil-respiration sensor proved that my backyard lawn was producing more CO2 "
            "than a compost pile at midnight. After three weeks of recalibrating a $9 thermistor, "
            "I traced the error to a textbook gas-flux equation whose humidity assumptions failed in damp turf."
        )
        res = hook_lint.lint_candidate(
            cand_id="soil_1",
            text=hook,
            audience="faculty_sop",
            mechanic="broken_model",
            facts=facts,
        )
        self.assertEqual(res.status, "PASS")
        self.assertGreaterEqual(res.score, 85)
        self.assertEqual(res.violations, [])

    def test_strong_undergrad_hook_passes(self) -> None:
        hook = (
            "I spent three months soldering a 20 MHz dipole antenna out of copper plumbing pipe "
            "just to hear radio storms on Jupiter. For the first eleven weeks, all I recorded was "
            "my neighbor's garage door opener."
        )
        res = hook_lint.lint_candidate(
            cand_id="radio_1",
            text=hook,
            audience="undergrad_admissions",
            mechanic="micro_artifact",
        )
        self.assertEqual(res.status, "PASS")
        self.assertGreaterEqual(res.score, 80)

    def test_cliche_graveyard_kills(self) -> None:
        cliches = [
            "Ever since I was a child, I have always been fascinated by the stars above.",
            "Merriam-Webster's dictionary defines resilience as the capacity to recover quickly from difficulties.",
            'As Albert Einstein once said, "Imagination is more important than knowledge."',
            "The fluorescent lights hummed as time seemed to slow down before the buzzer sounded.",
        ]
        for idx, text in enumerate(cliches):
            with self.subTest(idx=idx, text=text):
                res = hook_lint.lint_candidate(
                    cand_id=f"cliche_{idx}",
                    text=text,
                    audience="undergrad_admissions",
                )
                self.assertEqual(res.status, "KILL")

    def test_ai_structural_tells_caught(self) -> None:
        text = (
            "Ever since I was young, I noticed the hidden world beneath our feet. "
            "It wasn't just dirt—it was a silent symphony of life waiting to be decoded."
        )
        res = hook_lint.lint_candidate(
            cand_id="ai_slop",
            text=text,
            audience="faculty_sop",
        )
        codes = {v.code for v in res.violations}
        self.assertEqual(res.status, "KILL")
        self.assertIn("AI_ANTITHESIS", codes)
        self.assertIn("AI_LEXICON", codes)

    def test_faculty_sycophancy_killed(self) -> None:
        text = (
            "Ever since I read Dr. Smith's groundbreaking research on transformer attention, "
            "I knew your prestigious institution was my dream lab."
        )
        res = hook_lint.lint_candidate(
            cand_id="sycophant",
            text=text,
            audience="faculty_sop",
        )
        codes = {v.code for v in res.violations}
        self.assertEqual(res.status, "KILL")
        self.assertIn("FACULTY_SYCOPHANCY", codes)

    def test_swap_test_fail_on_abstract_generic(self) -> None:
        text = (
            "My passion for innovation and curiosity drives me to create meaningful impact "
            "and build a brighter future for society through science and technology."
        )
        res = hook_lint.lint_candidate(
            cand_id="generic",
            text=text,
            audience="undergrad_admissions",
        )
        codes = {v.code for v in res.violations}
        self.assertIn("SWAP_TEST_FAIL", codes)
        self.assertLess(res.score, 80)

    def test_fact_lock_catches_hallucinated_number_and_allows_written_equiv(self) -> None:
        facts = [
            "Spent three weeks debugging the $9 thermistor.",
            "Recorded CO2 flux in backyard soil.",
        ]
        valid_hook = "For 3 weeks I debugged a $9 thermistor that misread backyard CO2 flux."
        valid_res = hook_lint.lint_candidate(
            cand_id="valid_num",
            text=valid_hook,
            audience="faculty_sop",
            facts=facts,
        )
        self.assertNotIn("HALLUCINATED_NUMBER", {v.code for v in valid_res.violations})

        invented_hook = "After 47 iterations, my $9 thermistor finally stabilized backyard CO2 flux."
        bad_res = hook_lint.lint_candidate(
            cand_id="invented_num",
            text=invented_hook,
            audience="faculty_sop",
            facts=facts,
        )
        self.assertEqual(bad_res.status, "KILL")
        self.assertIn("HALLUCINATED_NUMBER", {v.code for v in bad_res.violations})

    def test_voice_drift_detected(self) -> None:
        voice_sample = (
            "I broke two boards before dinner. The trace was too thin and lifted off when I "
            "heated the pad. Next time I will mill it wider and skip the hot air gun."
        )
        ornate_hook = (
            "Notwithstanding preliminary hardware degradation attributable to suboptimal copper "
            "trace geometry, iterative thermomechanical diagnostics expeditiously elucidated "
            "fundamental fabrication vulnerabilities across PCB prototyping pipelines."
        )
        res = hook_lint.lint_candidate(
            cand_id="ornate",
            text=ornate_hook,
            audience="faculty_sop",
            voice_sample=voice_sample,
        )
        self.assertIn("VOICE_DRIFT", {v.code for v in res.violations})

    def test_cli_stdin_json_and_markdown(self) -> None:
        candidates = [
            {
                "id": "good_1",
                "mechanic": "broken_model",
                "text": "My first soil-respiration sensor showed backyard turf out-breathing compost at midnight due to a $9 thermistor humidity bias.",
            },
            {
                "id": "bad_1",
                "mechanic": "cliche",
                "text": "Ever since I was young, I have always been fascinated by the hidden world of science.",
            },
        ]
        payload = json.dumps(candidates)

        json_proc = subprocess.run(
            [sys.executable, str(LINT_SCRIPT), "--candidates", "-", "--format", "json"],
            input=payload,
            text=True,
            capture_output=True,
            check=True,
        )
        parsed = json.loads(json_proc.stdout)
        self.assertEqual(parsed["summary"]["pass"], 1)
        self.assertEqual(parsed["summary"]["kill"], 1)
        self.assertEqual(parsed["results"][0]["id"], "good_1")

        md_proc = subprocess.run(
            [sys.executable, str(LINT_SCRIPT), "--candidates", "-", "--format", "markdown"],
            input=payload,
            text=True,
            capture_output=True,
            check=True,
        )
        self.assertIn("Accroche Stage 3 Hook Lint Report", md_proc.stdout)
        self.assertIn("| good_1 |", md_proc.stdout)
        self.assertIn("| bad_1 |", md_proc.stdout)

    def test_gap_closed_spoiler_flagged(self) -> None:
        hook = (
            "When our Arduino moisture sensor shorted out before the county fair, "
            "this experience taught me the importance of patience and debugging."
        )
        res = hook_lint.lint_candidate(
            cand_id="spoiler",
            text=hook,
            audience="undergrad_admissions",
        )
        self.assertIn("GAP_CLOSED_SPOILER", {v.code for v in res.violations})

    def test_hedge_dilution_flagged(self) -> None:
        hook = (
            "Our 14-day water assay potentially revealed that urban runoff was "
            "essentially altering copper levels near Elm Creek."
        )
        res = hook_lint.lint_candidate(
            cand_id="hedged",
            text=hook,
            audience="faculty_sop",
        )
        self.assertIn("HEDGE_DILUTION", {v.code for v in res.violations})

    def test_cognitive_overload_flagged(self) -> None:
        hook = (
            "Multi-modal representation optimization across decentralized heterogeneous "
            "parameterization architectures introduces substantial computational fragmentation "
            "and serialization latency across distributed verification environments."
        )
        res = hook_lint.lint_candidate(
            cand_id="jargon_stack",
            text=hook,
            audience="faculty_sop",
        )
        self.assertIn("COGNITIVE_OVERLOAD", {v.code for v in res.violations})

    def test_weak_staging_opener_flagged(self) -> None:
        hook = (
            "In this statement, I will explain how building a low-cost EEG headband "
            "prepared me for neural engineering research."
        )
        res = hook_lint.lint_candidate(
            cand_id="weak_stage",
            text=hook,
            audience="faculty_sop",
        )
        self.assertIn("WEAK_STAGING_OPENER", {v.code for v in res.violations})

    def test_low_semantic_turn_flagged(self) -> None:
        hook = (
            "My 2024 traffic sensor failed to count evening bicycles accurately in rain. "
            "The traffic sensor failed to count evening bicycles accurately during heavy rain."
        )
        res = hook_lint.lint_candidate(
            cand_id="low_turn",
            text=hook,
            audience="undergrad_admissions",
        )
        self.assertIn("LOW_SEMANTIC_TURN", {v.code for v in res.violations})

    def test_grand_universal_flagged(self) -> None:
        hook = (
            "Since the dawn of time, humanity has always wondered how bridge designs "
            "balance tension against wind resonance."
        )
        res = hook_lint.lint_candidate(
            cand_id="grand_univ",
            text=hook,
            audience="undergrad_admissions",
        )
        self.assertIn("GRAND_UNIVERSAL", {v.code for v in res.violations})

    def test_resume_rehash_flagged(self) -> None:
        hook = (
            "In ninth grade I joined Robotics Club, and by tenth grade I became "
            "captain of the regional STEM league."
        )
        res = hook_lint.lint_candidate(
            cand_id="resume",
            text=hook,
            audience="undergrad_admissions",
        )
        self.assertIn("RESUME_REHASH", {v.code for v in res.violations})

    def test_savior_cliche_killed(self) -> None:
        hook = (
            "I flew there to help them build a classroom, and I went there to change "
            "their lives, but they ended up changing mine."
        )
        res = hook_lint.lint_candidate(
            cand_id="savior",
            text=hook,
            audience="undergrad_admissions",
        )
        self.assertEqual(res.status, "KILL")
        self.assertIn("SAVIOR_CLICHE", {v.code for v in res.violations})

    def test_sports_playbyplay_killed(self) -> None:
        hook = (
            "The scoreboard read 48-49 as sweat stung my eyes and the clock ticked down "
            "to zero on my varsity season."
        )
        res = hook_lint.lint_candidate(
            cand_id="sports",
            text=hook,
            audience="undergrad_admissions",
        )
        self.assertEqual(res.status, "KILL")
        self.assertIn("SPORTS_PLAYBYPLAY", {v.code for v in res.violations})

    def test_activity_duplicate_flagged(self) -> None:
        activities = [
            "Robotics Club Captain (11-12): Designed autonomous rover drivetrain, led 18 members, raised $4,500 for regional finals."
        ]
        hook = (
            "Leading 18 members in Robotics Club, I designed our rover drivetrain "
            "and raised $4,500 for regional finals."
        )
        res = hook_lint.lint_candidate(
            cand_id="act_dup",
            text=hook,
            audience="undergrad_admissions",
            activities=activities,
        )
        self.assertIn("ACTIVITY_DUPLICATE", {v.code for v in res.violations})

    def test_robotic_register_flagged(self) -> None:
        corporate_hook = (
            "Throughout my academic trajectory, multidisciplinary leadership opportunities "
            "were systematically leveraged to cultivate collaborative synergy across organizational initiatives."
        )
        res = hook_lint.lint_candidate(
            cand_id="robotic",
            text=corporate_hook,
            audience="undergrad_admissions",
        )
        self.assertIn("ROBOTIC_REGISTER", {v.code for v in res.violations})

    def test_fake_out_mismatch_flagged(self) -> None:
        hook = (
            "My hands trembled and blood soaked my collar as sirens wailed outside "
            "in what felt like life or death."
        )
        res = hook_lint.lint_candidate(
            cand_id="fakeout",
            text=hook,
            audience="undergrad_admissions",
            context_text="Then I stepped up to the microphone for the eighth-grade spelling bee.",
        )
        self.assertIn("FAKE_OUT_MISMATCH", {v.code for v in res.violations})

    def test_ending_common_app_cliches_killed(self) -> None:
        summary_end = (
            "In conclusion, building the radio taught me leadership, resilience, and empathy, "
            "and I look forward to bringing these qualities to your campus."
        )
        res = hook_lint.lint_ending(
            cand_id="end_bad_ca",
            text=summary_end,
            audience="undergrad_admissions",
        )
        codes = {v.code for v in res.violations}
        self.assertEqual(res.status, "KILL")
        self.assertIn("ENDING_SUMMARY_CLICHE", codes)
        self.assertIn("ENDING_VALUES_LIST", codes)
        self.assertIn("ENDING_COLLEGE_PITCH", codes)

    def test_ending_faculty_sop_cliches_killed(self) -> None:
        sop_end = (
            "Thank you for considering my application. I hope to change the world and "
            "make a lasting impact on humanity at your university."
        )
        res = hook_lint.lint_ending(
            cand_id="end_bad_sop",
            text=sop_end,
            audience="faculty_sop",
        )
        codes = {v.code for v in res.violations}
        self.assertEqual(res.status, "KILL")
        self.assertIn("ENDING_COURTESY_FILLER", codes)
        self.assertIn("ENDING_SWAPPABLE_FLUFF", codes)

    def test_strong_endings_pass(self) -> None:
        ca_kicker = (
            "The $2 dish sponge ring is still zip-tied around the hive microphone, frayed now "
            "from winter rain. Every Tuesday at 6:15 AM my script logs the neighbor's leaf blower, "
            "tags it as noise, and goes back to listening for the bees."
        )
        ca_res = hook_lint.lint_ending(
            cand_id="ca_kicker",
            text=ca_kicker,
            audience="undergrad_admissions",
            mechanic="mirror_callback",
        )
        self.assertEqual(ca_res.status, "PASS")
        self.assertGreaterEqual(ca_res.score, 85)

        sop_kicker = (
            "Next, I want to formalize how multi-pass paraphrasing collapses clause diversity and "
            "design evaluation suites that detect distributional drift before deployment. Working with "
            "Berkeley's NLP safety group offers the right testbed to pair theoretical bounds with edge-scale "
            "systems constraints."
        )
        sop_res = hook_lint.lint_ending(
            cand_id="sop_kicker",
            text=sop_kicker,
            audience="faculty_sop",
            mechanic="forward_vector",
        )
        self.assertEqual(sop_res.status, "PASS")
        self.assertGreaterEqual(sop_res.score, 85)

    def test_cli_ending_mode_and_activities_flag(self) -> None:
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            act_file = tmp_dir / "activities.txt"
            act_file.write_text(
                "Debate Captain (10-12): Competed in 14 national tournaments and mentored 22 novices.\n",
                encoding="utf-8",
            )
            hook_proc = subprocess.run(
                [
                    sys.executable,
                    str(LINT_SCRIPT),
                    "--audience",
                    "undergrad_admissions",
                    "--activities",
                    str(act_file),
                    "--text",
                    "As Debate Captain, I competed in 14 national tournaments and mentored 22 novices across three years.",
                    "--format",
                    "json",
                ],
                text=True,
                capture_output=True,
                check=True,
            )
            hook_parsed = json.loads(hook_proc.stdout)
            flags = {v["code"] for v in hook_parsed["results"][0]["violations"]}
            self.assertIn("ACTIVITY_DUPLICATE", flags)

            end_proc = subprocess.run(
                [
                    sys.executable,
                    str(LINT_SCRIPT),
                    "--mode",
                    "ending",
                    "--audience",
                    "undergrad_admissions",
                    "--text",
                    "I tucked the broken $2 sponge back under the brood box and waited for dawn.",
                    "--text",
                    "In conclusion, I look forward to bringing these qualities to your campus.",
                    "--format",
                    "json",
                ],
                text=True,
                capture_output=True,
                check=True,
            )
            end_parsed = json.loads(end_proc.stdout)
            self.assertEqual(end_parsed["mode"], "ending")
            self.assertEqual(end_parsed["summary"]["pass"], 1)
            self.assertEqual(end_parsed["summary"]["kill"], 1)

    def test_concreteness_curve_distinguishes_concrete_vs_abstract(self) -> None:
        concrete_p = (
            "My brass tech taped a $3 carpenter's bubble level to my 7-pound baritone bell "
            "before we walked onto the 40-yard line."
        )
        abstract_p = (
            "My lifelong curiosity and resilience fostered meaningful personal growth, "
            "innovation, leadership, and future transformation across society."
        )
        self.assertGreater(hook_lint.score_concreteness(concrete_p), 3.6)
        self.assertLess(hook_lint.score_concreteness(abstract_p), 2.5)

    def test_audit_mode_catches_weak_opening_plot_heavy_and_bad_ending(self) -> None:
        weak_essay = (
            "Ever since I was young, I have always been fascinated by building robots and "
            "designing mechanical systems. The metal gears clicked loudly inside our high school "
            "workshop every afternoon. What I mean by this is that engineering shows how teamwork "
            "creates innovation.\n\n"
            "First we assembled the frame in September and tested three motors in October. "
            "Then in November we drove to the regional gym, calibrated the wheels, ran four matches, "
            "ate pizza in the bleachers, and loaded the trailer at nine.\n\n"
            "The following spring we painted the chassis blue, organized extra boxes in the shop, "
            "checked battery voltage before each round, wrote a schedule on the board, and packed "
            "spares for the state tournament in April.\n\n"
            "My lifelong passion, curiosity, leadership, growth, resilience, and future potential "
            "across society defined every meaningful moment of this transformative experience.\n\n"
            "In conclusion, robotics taught me leadership, resilience, and teamwork, and I look "
            "forward to bringing these qualities to your campus."
        )
        audit = hook_lint.audit_draft(
            draft_id="weak_draft",
            text=weak_essay,
            audience="undergrad_admissions",
        )
        self.assertEqual(audit["status"], "KILL")
        self.assertEqual(audit["opening"]["status"], "KILL")
        self.assertEqual(audit["ending"]["status"], "KILL")
        flag_codes = {f["code"] for f in audit["draft_flags"]}
        self.assertIn("RUNWAY_OVEREXPLAIN", flag_codes)

    def test_audit_mode_passes_well_structured_essay(self) -> None:
        strong_essay = (
            "My brass tech taped a $3 carpenter's bubble level to the bell of my 7-pound baritone "
            "so I couldn't hide when I panicked. Every time I lost Set 14, the tiny green bubble "
            "slid left before my feet even missed the 40-yard line.\n\n"
            "For two years after rehearsal, Ray drilled those 8-to-5 steps behind the bleachers "
            "at 144 BPM. I realized I wasn't missing notes because of my lungs—I played quietly "
            "because I assumed hiding mistakes kept me safe.\n\n"
            "Looking back, that same habit had followed me into AP Physics, where I erased half-finished "
            "work whenever a derivation broke. By junior year I stopped flinching when a note cracked "
            "in front of 64 bandmates.\n\n"
            "The $3 bubble level came off my baritone before senior year. I still keep a roll of white "
            "electrical tape in my pocket for sticky freshman valves, and last Friday I kept my bell up "
            "until cutoff."
        )
        audit = hook_lint.audit_draft(
            draft_id="strong_draft",
            text=strong_essay,
            audience="undergrad_admissions",
        )
        self.assertEqual(audit["status"], "PASS")
        self.assertGreaterEqual(audit["score"], 85)
        self.assertGreater(audit["avg_concreteness"], 3.0)
        self.assertGreater(audit["reflection_ratio"], 0.2)

    def test_short_mode_enforces_word_limit_and_fluff_kills(self) -> None:
        too_long_fluff = (
            "When considering my future academic trajectory, Harvard's commitment to liberal arts stands out. "
            + " ".join(["passion"] * 155)
            + " In conclusion, I hope to make a lasting impact on humanity."
        )
        res = hook_lint.lint_short(
            cand_id="bad_short",
            text=too_long_fluff,
            audience="undergrad_admissions",
            max_words=150,
        )
        codes = {v.code for v in res.violations}
        self.assertEqual(res.status, "KILL")
        self.assertIn("SHORT_WORD_LIMIT", codes)
        self.assertIn("BROCHURE_OPENER", codes)
        self.assertIn("ENDING_SUMMARY_CLICHE", codes)

    def test_short_mode_allows_specific_school_forward_vector(self) -> None:
        good_short = (
            "My $9 thermistor logged my backyard lawn out-breathing a compost pile at midnight because "
            "a textbook gas-flux equation assumed dry air. Rewriting the firmware to compensate for damp "
            "turf humidity taught me how field physics breaks clean lab code. At MIT, I want to test "
            "low-cost environmental sensors in the Edgerton Center and build hardware that survives "
            "messy outdoor deployments."
        )
        res = hook_lint.lint_short(
            cand_id="good_short",
            text=good_short,
            audience="undergrad_admissions",
            min_words=45,
            max_words=150,
        )
        self.assertEqual(res.status, "PASS")
        self.assertGreaterEqual(res.score, 85)

    def test_pitch_cold_audience_catches_sales_fluff(self) -> None:
        bad_pitch = (
            "Hope this email finds you well! I am reaching out to pick your brain about "
            "our game-changing, disruptive synergy platform."
        )
        res = hook_lint.lint_candidate(
            cand_id="bad_pitch",
            text=bad_pitch,
            audience="pitch_cold",
        )
        self.assertIn("PITCH_FLUFF", {v.code for v in res.violations})

    def test_cli_audit_and_short_modes(self) -> None:
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            draft_path = Path(tmp) / "essay.txt"
            draft_path.write_text(
                "My brass tech taped a $3 carpenter's bubble level to my 7-pound baritone bell. "
                "Every time I lost Set 14, the bubble slid left across the 40-yard line.\n\n"
                "I realized I played quietly to hide wrong notes. Keeping the bell up until cutoff "
                "changed how I answered questions in physics too.\n\n"
                "The $3 bubble level is off now, though I still carry white electrical tape for "
                "freshman valves every Friday night.",
                encoding="utf-8",
            )
            audit_proc = subprocess.run(
                [
                    sys.executable,
                    str(LINT_SCRIPT),
                    "--mode",
                    "audit",
                    "--draft",
                    str(draft_path),
                    "--audience",
                    "undergrad_admissions",
                    "--format",
                    "json",
                ],
                text=True,
                capture_output=True,
                check=True,
            )
            audit_data = json.loads(audit_proc.stdout)
            self.assertEqual(audit_data["mode"], "audit")
            self.assertEqual(audit_data["audits"][0]["status"], "PASS")

            short_proc = subprocess.run(
                [
                    sys.executable,
                    str(LINT_SCRIPT),
                    "--mode",
                    "short",
                    "--min-words",
                    "30",
                    "--max-words",
                    "100",
                    "--audience",
                    "undergrad_admissions",
                    "--text",
                    "Debugging a kernel panic at 2:00 AM with a $12 logic analyzer showed me why timing assumptions fail under load. In Brown's systems track, I want to stress-test embedded schedulers on real hardware.",
                    "--format",
                    "json",
                ],
                text=True,
                capture_output=True,
                check=True,
            )
            short_data = json.loads(short_proc.stdout)
            self.assertEqual(short_data["mode"], "short")
            self.assertEqual(short_data["summary"]["pass"], 1)

    def test_pitch_cold_tam_trap_and_strong_metric_hook(self) -> None:
        tam_fluff = (
            "We are a fast-growing team of visionary founders targeting a $50B untapped market "
            "with cutting-edge AI."
        )
        bad_res = hook_lint.lint_candidate(
            cand_id="tam_trap",
            text=tam_fluff,
            audience="pitch_cold",
        )
        self.assertIn("PITCH_FLUFF", {v.code for v in bad_res.violations})

        strong_pitch = (
            "We built DriftSQL so backend engineers write database migrations in plain SQL "
            "instead of custom DSLs. We are at $42K MRR growing 25% MoM with 40 design partners live."
        )
        good_res = hook_lint.lint_candidate(
            cand_id="strong_pitch",
            text=strong_pitch,
            audience="pitch_cold",
        )
        self.assertEqual(good_res.status, "PASS")
        self.assertEqual(good_res.score, 100)

    def test_pitch_cold_vague_cta_flagged_in_ending(self) -> None:
        vague_cta = (
            "Our 40 design partners cut migration downtime by 60%. I would love to grab coffee "
            "sometime or pick your brain about your developer tools thesis."
        )
        bad_res = hook_lint.lint_ending(
            cand_id="vague_cta",
            text=vague_cta,
            audience="pitch_cold",
        )
        self.assertIn("VAGUE_PITCH_CTA", {v.code for v in bad_res.violations})

        crisp_cta = (
            "Our 40 design partners cut migration downtime by 60% last quarter. "
            "Are you free for a 10-minute Zoom next Tuesday at 2 PM?"
        )
        good_res = hook_lint.lint_ending(
            cand_id="crisp_cta",
            text=crisp_cta,
            audience="pitch_cold",
        )
        self.assertEqual(good_res.status, "PASS")
        self.assertEqual(good_res.score, 100)

    def test_editorial_throat_clear_flagged(self) -> None:
        weak_lede = (
            "Lately, I've been thinking about why code reviews are an important part of "
            "modern software engineering."
        )
        bad_res = hook_lint.lint_candidate(
            cand_id="weak_lede",
            text=weak_lede,
            audience="general",
        )
        self.assertIn("EDITORIAL_THROAT_CLEAR", {v.code for v in bad_res.violations})

        strong_lede = (
            "We spent three weeks tuning our Postgres query planner, only to watch checkout "
            "latency spike to 14 seconds at deploy because of one missing partial index."
        )
        good_res = hook_lint.lint_candidate(
            cand_id="strong_lede",
            text=strong_lede,
            audience="general",
        )
        self.assertEqual(good_res.status, "PASS")
        self.assertEqual(good_res.score, 100)

    def test_short_video_dead_greeting_and_punchy_hook(self) -> None:
        bad_video = (
            "Hey guys, welcome back to my channel! In this video I'm going to show you "
            "why your prompts fail."
        )
        bad_res = hook_lint.lint_candidate(
            cand_id="bad_vid",
            text=bad_video,
            audience="short_video",
        )
        self.assertEqual(bad_res.status, "KILL")
        self.assertIn("VIDEO_DEAD_GREETING", {v.code for v in bad_res.violations})

        good_video = (
            "Stop tuning hyperparameters until you check whether your tokenizer split numbers backwards."
        )
        good_res = hook_lint.lint_candidate(
            cand_id="good_vid",
            text=good_video,
            audience="short_video",
        )
        self.assertEqual(good_res.status, "PASS")
        self.assertEqual(good_res.score, 100)

    def test_social_thread_spam_bait_and_280_char_limit(self) -> None:
        bad_social = (
            "I'm so thrilled to announce our launch! Comment 'GUIDE' below and like and retweet. "
            + ("We built reliable developer tools for teams everywhere. " * 5)
        )
        bad_res = hook_lint.lint_candidate(
            cand_id="bad_social",
            text=bad_social,
            audience="social_thread",
        )
        codes = {v.code for v in bad_res.violations}
        self.assertIn("SOCIAL_SPAM_BAIT", codes)
        self.assertIn("SOCIAL_OVER_280", codes)

        good_social = (
            "We cut Postgres migration failures by 82% after deleting our custom DSL "
            "and switching 40 teams to plain SQL."
        )
        good_res = hook_lint.lint_candidate(
            cand_id="good_social",
            text=good_social,
            audience="social_thread",
        )
        self.assertEqual(good_res.status, "PASS")
        self.assertEqual(good_res.score, 100)

    def test_speech_keynote_dead_open_and_breath_test(self) -> None:
        bad_speech = "Can everyone hear me? Thank you so much for having me. Let's take a look at the agenda."
        bad_res = hook_lint.lint_candidate(
            cand_id="bad_speech",
            text=bad_speech,
            audience="speech_keynote",
        )
        self.assertEqual(bad_res.status, "KILL")
        self.assertIn("SPEECH_DEAD_OPEN", {v.code for v in bad_res.violations})

        runon_speech = (
            "What if I told you that nearly every distributed database crash across major cloud "
            "regions during peak traffic hours starts inside one tiny retry loop that nobody tests "
            "until production traffic doubles overnight?"
        )
        runon_res = hook_lint.lint_candidate(
            cand_id="runon_speech",
            text=runon_speech,
            audience="speech_keynote",
        )
        self.assertIn("SPEECH_BREATH_RUNON", {v.code for v in runon_res.violations})

        good_speech = (
            "What if I told you the loudest animal on Earth is whispering, and our shipping lanes "
            "are drowning it out? Three species vanished before my first slide loaded."
        )
        good_res = hook_lint.lint_candidate(
            cand_id="good_speech",
            text=good_speech,
            audience="speech_keynote",
        )
        self.assertEqual(good_res.status, "PASS")
        self.assertEqual(good_res.score, 100)

    def test_marketing_copy_headline_budget_and_vague_hype(self) -> None:
        bad_copy = "Our revolutionary solution is a next-generation platform to unlock your full potential."
        bad_res = hook_lint.lint_candidate(
            cand_id="bad_copy",
            text=bad_copy,
            audience="marketing_copy",
        )
        self.assertEqual(bad_res.status, "KILL")
        self.assertIn("COPY_VAGUE_HYPE", {v.code for v in bad_res.violations})

        good_copy = "Ship SQL migrations in plain Postgres in 10 minutes."
        good_res = hook_lint.lint_candidate(
            cand_id="good_copy",
            text=good_copy,
            audience="marketing_copy",
        )
        self.assertEqual(good_res.status, "PASS")
        self.assertEqual(good_res.score, 100)

    def test_creative_fiction_cliche_open_and_strange_normal(self) -> None:
        bad_fiction = "It was a dark and stormy night when I woke up to the sound of my alarm."
        bad_res = hook_lint.lint_candidate(
            cand_id="bad_fic",
            text=bad_fiction,
            audience="creative_fiction",
        )
        self.assertEqual(bad_res.status, "KILL")
        self.assertIn("FICTION_CLICHE_OPEN", {v.code for v in bad_res.violations})

        good_fiction = (
            "My mother had four rules for dealing with the dead, and the hardest was never "
            "looking them in the eye while they ate."
        )
        good_res = hook_lint.lint_candidate(
            cand_id="good_fic",
            text=good_fiction,
            audience="creative_fiction",
        )
        self.assertEqual(good_res.status, "PASS")
        self.assertEqual(good_res.score, 100)

    def test_cli_new_audience_modes(self) -> None:
        for audience, text in (
            ("short_video", "Stop tuning hyperparameters until you check your tokenizer."),
            ("marketing_copy", "Ship SQL migrations in plain Postgres in 10 minutes."),
            ("creative_fiction", "When D's cabin caught fire, D was out of the country."),
        ):
            with self.subTest(audience=audience):
                proc = subprocess.run(
                    [
                        sys.executable,
                        str(LINT_SCRIPT),
                        "--audience",
                        audience,
                        "--text",
                        text,
                        "--format",
                        "json",
                    ],
                    text=True,
                    capture_output=True,
                    check=True,
                )
                data = json.loads(proc.stdout)
                self.assertEqual(data["results"][0]["status"], "PASS")

    def test_dist_zip_packaging(self) -> None:
        self.assertTrue(DIST_ZIP.exists(), f"Missing packaged ZIP at {DIST_ZIP}")
        with zipfile.ZipFile(DIST_ZIP, "r") as zf:
            names = set(zf.namelist())
        expected = {
            "accroche/SKILL.md",
            "accroche/references/attention_science.md",
            "accroche/references/common_app_guide.md",
            "accroche/references/exemplar_bank.md",
            "accroche/references/pitch_and_editorial_guide.md",
            "accroche/references/short_supplement_guide.md",
            "accroche/references/stage1_research_and_corpus.md",
            "accroche/references/stage2_divergence_engine.md",
            "accroche/references/stage4_adversarial_panel.md",
            "accroche/references/stage5_runway_and_endings.md",
            "accroche/references/stage6_body_architecture.md",
            "accroche/references/universal_hook_styles.md",
            "accroche/references/university_profiles.md",
            "accroche/scripts/hook_lint.py",
        }
        missing = expected - names
        self.assertEqual(missing, set(), f"Missing entries in ZIP: {missing}")

    def test_synthetic_facts_object_and_receipt_output(self) -> None:
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            real_facts_path = tmp_dir / "real_facts.json"
            real_facts_path.write_text(json.dumps(["Built a $9 thermistor sensor."]), encoding="utf-8")
            real_facts, real_syn = hook_lint.load_facts_with_meta(real_facts_path)
            self.assertEqual(real_facts, ["Built a $9 thermistor sensor."])
            self.assertFalse(real_syn)
            self.assertEqual(hook_lint.load_facts(real_facts_path), real_facts)

            syn_facts_path = tmp_dir / "syn_facts.json"
            syn_facts_data = {
                "synthetic": True,
                "facts": [
                    "Brass tech taped a $3 carpenter's bubble level to the 7-pound baritone bell.",
                    "Lost Set 14 on the 40-yard line before drilling 8-to-5 steps at 144 BPM.",
                ],
            }
            syn_facts_path.write_text(json.dumps(syn_facts_data), encoding="utf-8")
            syn_facts, is_syn = hook_lint.load_facts_with_meta(syn_facts_path)
            self.assertTrue(is_syn)
            self.assertEqual(len(syn_facts), 2)

            # Fact-Lock still catches a hallucinated number missing from synthetic facts
            bad_res = hook_lint.lint_candidate(
                cand_id="drift",
                text="My brass tech taped a $3 bubble level to my 7-pound baritone after 99 missed sets on the 40-yard line.",
                audience="undergrad_admissions",
                facts=syn_facts,
            )
            self.assertIn("HALLUCINATED_NUMBER", {v.code for v in bad_res.violations})

            hook_text = (
                "My brass tech taped a $3 carpenter's bubble level to my 7-pound baritone bell. "
                "Every time I lost Set 14, the bubble slid left across the 40-yard line."
            )
            ending_text = (
                "The $3 bubble level came off my baritone before senior year, though I still drill "
                "Set 14 on the 40-yard line at 144 BPM."
            )
            short_text = (
                "My brass tech taped a $3 carpenter's bubble level to my 7-pound baritone bell so "
                "I couldn't hide when I panicked on Set 14 across the 40-yard line. Every Tuesday "
                "after rehearsal we drilled those 8-to-5 steps at 144 BPM until my feet stopped drifting."
            )
            draft_path = tmp_dir / "essay.txt"
            draft_path.write_text(f"{hook_text}\n\n{short_text}\n\n{ending_text}", encoding="utf-8")

            cases = [
                ("hook", ["--text", hook_text]),
                ("ending", ["--mode", "ending", "--text", ending_text]),
                ("short", ["--mode", "short", "--min-words", "30", "--max-words", "100", "--text", short_text]),
                ("audit", ["--mode", "audit", "--draft", str(draft_path)]),
            ]
            for mode, extra_args in cases:
                with self.subTest(mode=mode, fmt="markdown"):
                    md_proc = subprocess.run(
                        [
                            sys.executable,
                            str(LINT_SCRIPT),
                            "--facts",
                            str(syn_facts_path),
                            "--audience",
                            "undergrad_admissions",
                            "--format",
                            "markdown",
                            *extra_args,
                        ],
                        text=True,
                        capture_output=True,
                        check=True,
                    )
                    self.assertIn(f"RECEIPT: hook_lint.py | mode={mode} |", md_proc.stdout)
                    self.assertIn("facts=synthetic(2)", md_proc.stdout)

                with self.subTest(mode=mode, fmt="json"):
                    json_proc = subprocess.run(
                        [
                            sys.executable,
                            str(LINT_SCRIPT),
                            "--facts",
                            str(syn_facts_path),
                            "--audience",
                            "undergrad_admissions",
                            "--format",
                            "json",
                            *extra_args,
                        ],
                        text=True,
                        capture_output=True,
                        check=True,
                    )
                    payload = json.loads(json_proc.stdout)
                    self.assertTrue(payload["synthetic"])
                    self.assertIn(f"RECEIPT: hook_lint.py | mode={mode} |", payload["receipt"])
                    self.assertIn("facts=synthetic(2)", payload["receipt"])

    def test_swap_test_counts_concrete_nouns_and_revises_abstract(self) -> None:
        band_hook = (
            "The bass clarinetist stepped over a snare drummer while the trombones "
            "drifted past the tubas before I ever lifted my horn."
        )
        res = hook_lint.lint_candidate(
            cand_id="band_nouns",
            text=band_hook,
            audience="undergrad_admissions",
        )
        self.assertGreaterEqual(res.concrete_anchors, 3)
        self.assertNotIn("SWAP_TEST_FAIL", {v.code for v in res.violations})
        self.assertEqual(res.status, "PASS")

        abstract_hook = (
            "Throughout my journey I discovered that meaningful passion and boundless curiosity "
            "shape genuine perspective and lasting personal growth in modern society."
        )
        abs_res = hook_lint.lint_candidate(
            cand_id="abstract_only",
            text=abstract_hook,
            audience="undergrad_admissions",
        )
        self.assertIn("SWAP_TEST_FAIL", {v.code for v in abs_res.violations})
        self.assertEqual(abs_res.status, "REVISE")

    def test_fact_lock_catches_invented_entities_and_artifacts_unless_synthetic(self) -> None:
        facts = [
            "Marched baritone in the high school band for two seasons.",
            "Practiced after school to fix posture and timing.",
        ]
        invented = (
            "After rehearsal, Mr. Alvarez waved me past the tubas to grab my baritone "
            "before anyone else left the field."
        )
        real_res = hook_lint.lint_candidate(
            cand_id="real_check",
            text=invented,
            audience="undergrad_admissions",
            facts=facts,
            synthetic=False,
        )
        real_codes = {v.code for v in real_res.violations}
        self.assertIn("UNVERIFIED_ENTITY", real_codes)
        self.assertIn("UNVERIFIED_ARTIFACT", real_codes)
        self.assertNotEqual(real_res.status, "PASS")

        syn_res = hook_lint.lint_candidate(
            cand_id="syn_check",
            text=invented,
            audience="undergrad_admissions",
            facts=facts,
            synthetic=True,
        )
        syn_codes = {v.code for v in syn_res.violations}
        self.assertNotIn("UNVERIFIED_ENTITY", syn_codes)
        self.assertNotIn("UNVERIFIED_ARTIFACT", syn_codes)

        # Numbers still hard-kill even on synthetic runs
        syn_bad_num = hook_lint.lint_candidate(
            cand_id="syn_num",
            text="After 42 drills, Mr. Alvarez waved me past the tubas with my baritone.",
            audience="undergrad_admissions",
            facts=facts,
            synthetic=True,
        )
        self.assertEqual(syn_bad_num.status, "KILL")
        self.assertIn("HALLUCINATED_NUMBER", {v.code for v in syn_bad_num.violations})

    def test_audit_enforces_reflection_floor_word_count_and_body_shift(self) -> None:
        p1 = (
            "My brass tech taped a $3 carpenter's bubble level to the bell of my 7-pound baritone "
            "on Tuesday afternoon. Every time I marched across the 40-yard line, the green bubble "
            "slid left before my horn reached the hash mark."
        )
        plot_para = (
            "Then we lined up in two neat rows on the asphalt lot beside the bleachers. "
            "The snare drummer tapped the metronome while the trombones marched forward to the sideline. "
            "We repeated the drill in heavy boots until the whistle blew at dusk. "
            "Everyone packed up each case, wiped down a brass valve, and carried water crates "
            "back to the band room before boarding the yellow bus."
        )
        p_end = (
            "The $3 bubble level came off my baritone before senior year, and I kept the roll of "
            "white tape in my jacket pocket for Friday nights."
        )
        # ~320 words (under 400w floor), ~0% reflection, no shift markers in body paragraphs
        short_plot_draft = "\n\n".join([p1, plot_para, plot_para, plot_para, p_end])
        audit_low = hook_lint.audit_draft(
            draft_id="plot_320",
            text=short_plot_draft,
            audience="undergrad_admissions",
        )
        low_codes = {f["code"] for f in audit_low["draft_flags"]}
        self.assertIn("ESSAY_UNDER_WORD_TARGET", low_codes)
        self.assertIn("LOW_REFLECTION_PLOT_HEAVY", low_codes)
        self.assertIn("FLAT_SECOND_HALF_REFLECTION", low_codes)
        self.assertIn("BODY_MISSING_SHIFT", low_codes)
        self.assertNotEqual(audit_low["status"], "PASS")

        # Over 650 words -> KILL via ESSAY_OVER_WORD_LIMIT
        over_draft = "\n\n".join([p1] + [plot_para] * 9 + [p_end])
        audit_over = hook_lint.audit_draft(
            draft_id="over_650",
            text=over_draft,
            audience="undergrad_admissions",
        )
        over_codes = {f["code"] for f in audit_over["draft_flags"]}
        self.assertIn("ESSAY_OVER_WORD_LIMIT", over_codes)
        self.assertEqual(audit_over["status"], "KILL")

    def test_cli_preflight_gate_enforces_reads_and_target_brief(self) -> None:
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            facts_path = tmp_dir / "facts.json"
            facts_path.write_text(
                json.dumps(["Marched baritone for two seasons.", "Fixed posture with a bubble level."]),
                encoding="utf-8",
            )
            # Fail when missing required references and research brief
            fail_proc = subprocess.run(
                [
                    sys.executable,
                    str(LINT_SCRIPT),
                    "--mode",
                    "preflight",
                    "--audience",
                    "undergrad_admissions",
                    "--target",
                    "UNC Chapel Hill",
                    "--read-files",
                    "attention_science.md",
                    "--facts",
                    str(facts_path),
                ],
                text=True,
                capture_output=True,
            )
            self.assertEqual(fail_proc.returncode, 1)
            self.assertIn("status=FAIL", fail_proc.stdout)

            # Pass when all required references + valid 4-line Target Style Brief provided
            brief_path = tmp_dir / "target_brief.md"
            brief_path.write_text(
                "Target & Mode: UNC Chapel Hill (undergrad_admissions)\n"
                "Institutional Ethos: Public service and authentic student voice.\n"
                "Opening & Ending Calibration: Humble concrete opener, grounded ending.\n"
                "School-Specific Trap to Avoid: Writing generic Why UNC fluff.\n",
                encoding="utf-8",
            )
            req_csv = ",".join(
                [
                    "attention_science.md",
                    "stage1_research_and_corpus.md",
                    "exemplar_bank.md",
                    "stage2_divergence_engine.md",
                    "stage4_adversarial_panel.md",
                    "stage5_runway_and_endings.md",
                    "common_app_guide.md",
                    "university_profiles.md",
                ]
            )
            pass_proc = subprocess.run(
                [
                    sys.executable,
                    str(LINT_SCRIPT),
                    "--mode",
                    "preflight",
                    "--audience",
                    "undergrad_admissions",
                    "--target",
                    "UNC Chapel Hill",
                    "--research-brief",
                    str(brief_path),
                    "--read-files",
                    req_csv,
                    "--facts",
                    str(facts_path),
                ],
                text=True,
                capture_output=True,
            )
            self.assertEqual(pass_proc.returncode, 0, pass_proc.stdout)
            self.assertIn("RECEIPT: hook_lint.py | mode=preflight |", pass_proc.stdout)
            self.assertIn("status=PASS", pass_proc.stdout)

    def test_cli_panel_gate_enforces_differentiated_critic_scores(self) -> None:
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            cands_path = tmp_dir / "cands.json"
            cands_path.write_text(
                json.dumps(
                    [
                        {"id": "c1", "text": "Hook one."},
                        {"id": "c2", "text": "Hook two."},
                        {"id": "c3", "text": "Hook three."},
                        {"id": "c4", "text": "Hook four."},
                    ]
                ),
                encoding="utf-8",
            )
            # Fail on flat rubber-stamped scores and missing committee_pitch
            bad_panel = tmp_dir / "bad_panel.json"
            bad_panel.write_text(
                json.dumps(
                    [
                        {"id": "c1", "critic_1": 8, "critic_2": 8, "critic_3": 8, "verdict": "TOP", "reason": "Good", "roommate_test": "PASS"},
                        {"id": "c2", "critic_1": 8, "critic_2": 8, "critic_3": 8, "verdict": "TOP", "reason": "Good", "roommate_test": "PASS"},
                        {"id": "c3", "critic_1": 8, "critic_2": 8, "critic_3": 8, "verdict": "CUT", "reason": "Less sharp"},
                        {"id": "c4", "critic_1": 8, "critic_2": 8, "critic_3": 8, "verdict": "CUT", "reason": "Flat"},
                    ]
                ),
                encoding="utf-8",
            )
            fail_proc = subprocess.run(
                [
                    sys.executable,
                    str(LINT_SCRIPT),
                    "--mode",
                    "panel",
                    "--audience",
                    "undergrad_admissions",
                    "--target",
                    "UNC Chapel Hill",
                    "--candidates",
                    str(cands_path),
                    "--panel",
                    str(bad_panel),
                ],
                text=True,
                capture_output=True,
            )
            self.assertEqual(fail_proc.returncode, 1)
            self.assertIn("PANEL_FLAT_SCORES", fail_proc.stdout)

            # Pass with differentiated scores, roommate test, committee pitch, and institutional fit
            good_panel = tmp_dir / "good_panel.json"
            good_panel.write_text(
                json.dumps(
                    [
                        {
                            "id": "c1",
                            "critic_1": 9,
                            "critic_2": 8,
                            "critic_3": 9,
                            "verdict": "TOP",
                            "reason": "Concrete bubble-level artifact hooks instantly.",
                            "roommate_test": "PASS",
                            "committee_pitch": "The baritone player who taped a level to his horn to quit hiding.",
                            "institutional_fit": "Warm, humble direct voice fits UNC ethos.",
                        },
                        {
                            "id": "c2",
                            "critic_1": 8,
                            "critic_2": 8,
                            "critic_3": 7,
                            "verdict": "TOP",
                            "reason": "Strong friction in rehearsal beat.",
                            "roommate_test": "PASS",
                            "committee_pitch": "The student who drilled past embarrassment after losing Set 14.",
                            "institutional_fit": "Shows perseverance and peer accountability.",
                        },
                        {"id": "c3", "critic_1": 6, "critic_2": 5, "critic_3": 6, "verdict": "CUT", "reason": "Slightly slower setup."},
                        {"id": "c4", "critic_1": 5, "critic_2": 4, "critic_3": 5, "verdict": "CUT", "reason": "Too generic for opening beat."},
                    ]
                ),
                encoding="utf-8",
            )
            pass_proc = subprocess.run(
                [
                    sys.executable,
                    str(LINT_SCRIPT),
                    "--mode",
                    "panel",
                    "--audience",
                    "undergrad_admissions",
                    "--target",
                    "UNC Chapel Hill",
                    "--candidates",
                    str(cands_path),
                    "--panel",
                    str(good_panel),
                ],
                text=True,
                capture_output=True,
            )
            self.assertEqual(pass_proc.returncode, 0, pass_proc.stdout)
            self.assertIn("RECEIPT: hook_lint.py | mode=panel |", pass_proc.stdout)
            self.assertIn("status=PASS", pass_proc.stdout)

    def test_reflection_scores_content_not_trigger_words_and_rewards_tightness(self) -> None:
        # 1. Tight ~420-word reflective essay with ZERO cliché trigger words
        #    (no "realized", "understood", "thought", "think", "taught")
        tight_essay = (
            "My brass tech taped a $3 carpenter's bubble level to the bell of my 7-pound baritone "
            "on Tuesday afternoon. Every time I marched across the 40-yard line, the green bubble "
            "slid left before my feet caught up to the hash mark. That tiny strip of tape refused "
            "to blink whenever my elbows sagged during Set 14.\n\n"
            "For two seasons after rehearsal, Ray drilled those 8-to-5 steps behind the bleachers "
            "at 144 BPM while the parking lot cooled off after dusk. My horn kept dipping whenever "
            "a fast slide passed the snare line and the trombones swung wide around me. "
            "Playing soft felt safer because nobody turns toward a quiet mistake. "
            "I was protecting my ego rather than tuning my sound. "
            "Being off-pitch wasn't really about bad lungs or cold brass. "
            "What kept me flat was flinching before the note even landed. "
            "Even when Ray whistled us back to the yard line, my chin dropped half an inch before "
            "my lips touched the mouthpiece.\n\n"
            "By junior spring, I stopped hiding behind the baritone case during hard cuts. "
            "When a note cracked in front of 64 bandmates, I stayed tall instead of shrinking "
            "my tone. The real problem was never the missed step on asphalt. "
            "That same habit followed me into AP Physics, where I used to erase half-finished "
            "work whenever a proof went sideways. You don't fix an error by keeping it invisible. "
            "A smudged page looked cleaner than a wrong equation, yet it left me staring at the "
            "same blank margin the next morning before the quiz.\n\n"
            "Slowly I let wrong answers sit on the whiteboard until the row worked through them. "
            "My lab notes became messier and far more honest, full of crossed-out units and "
            "second tries written in blue ink beside the first guess. "
            "I stopped waiting to feel safe before speaking up in a quiet room. "
            "Being wrong out loud turned out to be faster than rehearsing silence. "
            "When a freshman bent his third valve slide during rain rehearsal, I handed him my "
            "rag and let him hear my own flat B-flat first.\n\n"
            "The $3 bubble level came off my baritone before senior year. "
            "I still keep white tape in my pocket for sticky freshman valves on Friday nights. "
            "Now I leave the bell up until cutoff, even when the chord wobbles across the turf. "
            "You can only hear what needs tuning once you stop muffling it."
        )
        tight_audit = hook_lint.audit_draft(
            draft_id="tight_reflective",
            text=tight_essay,
            audience="undergrad_admissions",
        )
        self.assertGreaterEqual(tight_audit["reflection_ratio"], 0.30, tight_audit)
        self.assertGreaterEqual(tight_audit["second_half_reflection_ratio"], 0.30, tight_audit)
        self.assertEqual(tight_audit["status"], "PASS", tight_audit)
        self.assertGreaterEqual(tight_audit["score"], 90, tight_audit)

        # 2. Plot-only draft with bare "because" must NOT score as reflective
        p1 = (
            "My brass tech taped a $3 carpenter's bubble level to the bell of my 7-pound baritone "
            "on Tuesday afternoon. The green bubble slid left across the 40-yard line."
        )
        because_plot = (
            "We packed up our cases because it started to rain over the bleachers. "
            "The snare drummer closed the shed door because the asphalt flooded near the sideline. "
            "We carried water crates onto the yellow bus because the gate locked at dusk. "
            "Everyone wiped down a brass valve because wet rain pooled inside the bell."
        )
        p_end = (
            "The $3 bubble level stayed on the shelf in the band room beside the white tape "
            "for the rest of Friday night."
        )
        plot_audit = hook_lint.audit_draft(
            draft_id="bare_because_plot",
            text="\n\n".join([p1, because_plot, because_plot, because_plot, because_plot, because_plot, p_end]),
            audience="undergrad_admissions",
        )
        self.assertLess(plot_audit["reflection_ratio"], 0.10, plot_audit)
        plot_codes = {f["code"] for f in plot_audit["draft_flags"]}
        self.assertIn("LOW_REFLECTION_PLOT_HEAVY", plot_codes)
        self.assertIn("BODY_MISSING_SHIFT", plot_codes)

        # 3. Tight version scores >= wordy trigger-stuffed version of the same essay
        wordy_essay = (
            tight_essay
            + "\n\nI realized what I understood about my growth, and I thought about how much "
            "this experience taught me to think deeply about resilience, passion, and meaningful "
            "character in today's world. I realized again that I understood every single lesson."
        )
        wordy_audit = hook_lint.audit_draft(
            draft_id="wordy_trigger",
            text=wordy_essay,
            audience="undergrad_admissions",
        )
        self.assertGreaterEqual(tight_audit["score"], wordy_audit["score"])


if __name__ == "__main__":
    unittest.main()
