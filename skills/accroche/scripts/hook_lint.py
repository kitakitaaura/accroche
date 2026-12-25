#!/usr/bin/env python3
"""Deterministic Zero-Slop, Swap-Test, Fact-Lock, Concreteness & All-Purpose Hook Linter.

Evaluates opening hooks, short supplements, full drafts, and Peak-End closings
across 10 audience modes (academic/admissions, cold pitches, editorial, short
video, social threads, keynotes, marketing copy, and creative fiction) without
external dependencies.
"""

from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass, field
import json
from pathlib import Path
import re
import sys
from typing import Iterable


AUDIENCES = (
    "undergrad_admissions",
    "faculty_sop",
    "fellowship",
    "pitch_cold",
    "general",
    "short_video",
    "social_thread",
    "speech_keynote",
    "marketing_copy",
    "creative_fiction",
)

# (min_hard, min_soft, max_soft, max_hard, max_sents_warn, max_sents_hard)
MODE_BUDGETS: dict[str, tuple[int, int, int, int, int, int]] = {
    "undergrad_admissions": (8, 15, 65, 80, 4, 5),
    "faculty_sop": (8, 15, 65, 80, 4, 5),
    "fellowship": (8, 15, 65, 80, 4, 5),
    "pitch_cold": (8, 15, 65, 80, 4, 5),
    "general": (8, 15, 65, 80, 4, 5),
    "short_video": (4, 6, 28, 40, 3, 4),
    "social_thread": (5, 8, 45, 60, 4, 5),
    "speech_keynote": (6, 10, 55, 70, 4, 5),
    "marketing_copy": (2, 4, 22, 32, 2, 3),
    "creative_fiction": (4, 6, 60, 80, 4, 5),
}

ABBREVIATIONS = (
    "Dr.",
    "Prof.",
    "Mr.",
    "Ms.",
    "Mrs.",
    "Ph.D.",
    "M.S.",
    "B.S.",
    "U.S.",
    "U.K.",
    "e.g.",
    "i.e.",
    "vs.",
    "etc.",
    "Fig.",
    "Eq.",
    "No.",
    "Vol.",
    "et al.",
)

WRITTEN_NUMBERS = {
    "zero": "0",
    "one": "1",
    "two": "2",
    "three": "3",
    "four": "4",
    "five": "5",
    "six": "6",
    "seven": "7",
    "eight": "8",
    "nine": "9",
    "ten": "10",
    "eleven": "11",
    "twelve": "12",
    "thirteen": "13",
    "fourteen": "14",
    "fifteen": "15",
    "sixteen": "16",
    "seventeen": "17",
    "eighteen": "18",
    "nineteen": "19",
    "twenty": "20",
}

UNIT_OR_COUNTABLE_FOLLOWERS = (
    r"(?:seconds?|secs?|minutes?|mins?|hours?|hrs?|days?|weeks?|months?|years?|"
    r"iterations?|trials?|attempts?|samples?|pages?|lines?|bytes?|kb|mb|gb|tb|"
    r"ms|hz|khz|mhz|ghz|mm|cm|m|km|mg|g|kg|ml|l|percent|times|people|students|"
    r"patients|sensors?|thermistors?|chapters?|drafts?|papers?|experiments?)"
)

STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "been", "being", "but", "by",
    "can", "could", "did", "do", "does", "doing", "done", "for", "from", "had",
    "has", "have", "having", "he", "her", "here", "hers", "him", "his", "how",
    "i", "if", "in", "into", "is", "it", "its", "just", "me", "more", "most",
    "my", "no", "nor", "not", "of", "on", "only", "or", "other", "our", "ours",
    "out", "over", "own", "same", "she", "should", "so", "some", "such", "than",
    "that", "the", "their", "theirs", "them", "then", "there", "these", "they",
    "this", "those", "through", "to", "too", "under", "until", "up", "very",
    "was", "we", "were", "what", "when", "where", "which", "while", "who",
    "whom", "why", "will", "with", "would", "you", "your", "yours",
}

ABSTRACT_BUZZWORDS = {
    "passion", "passionate", "curiosity", "curious", "world", "life", "dream",
    "dreams", "future", "success", "journey", "knowledge", "learning",
    "society", "impact", "potential", "resilience", "innovation", "innovative",
    "excellence", "community", "science", "technology", "change", "difference",
    "perspective", "purpose", "growth", "inspiration", "inspire", "meaningful",
    "transformative", "limitless", "boundless",
}

# (code, severity, penalty, regex_pattern, message)
CLICHE_PATTERNS: list[tuple[str, str, int, str, str]] = [
    (
        "CLICHE_CHILDHOOD",
        "kill",
        40,
        r"\b(ever since i was (?:young|a child|little|five|six|seven|eight|nine|ten)|"
        r"from a young age|for as long as i can remember|growing up,?\s+i always)\b",
        "Childhood-awakening cliché opener.",
    ),
    (
        "CLICHE_DICTIONARY",
        "kill",
        40,
        r"\b((?:merriam-)?webster'?s?\s+dictionary\s+defines|the\s+dictionary\s+defines|"
        r"according\s+to\s+(?:the\s+)?dictionary)\b",
        "Dictionary-definition cliché opener.",
    ),
    (
        "CLICHE_QUOTE",
        "kill",
        40,
        r"(?:^\s*as\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)?\s+once\s+said\b|"
        r'^\s*["“][^"”]{8,}["”]\s*[—–-]\s*[A-Z])',
        "Famous-quote cliché opener.",
    ),
    (
        "CLICHE_MELODRAMA",
        "kill",
        40,
        r"\b(hit me like a wrecking ball|time seemed to slow down|"
        r"my heart (?:raced|pounded)|the room fell silent|"
        r"the fluorescent lights hummed|the smell of ozone|"
        r"a crisp (?:autumn|fall|winter|spring) morning|the buzzer sounded)\b",
        "Movie-trailer / theatrical melodrama cliché.",
    ),
    (
        "CLICHE_EPIPHANY",
        "kill",
        40,
        r"\b(little did i know|that moment changed my life|sparked my passion|"
        r"ignited a (?:fire|passion)|opened my eyes to|"
        r"i have always been (?:fascinated|passionate)|"
        r"in today'?s (?:fast-paced|ever-evolving|modern|digital) world|"
        r"imagine a world)\b",
        "Stock admissions-essay epiphany or throat-clearing cliché.",
    ),
]

AI_ANTITHESIS_PATTERNS: list[tuple[str, str]] = [
    (
        r"\bit\s+(?:wasn'?t|isn'?t)\s+just\b[^.!?]{1,70}(?:,|;|—|--)\s*it\s+(?:was|is)\b",
        "AI antithesis crutch ('It wasn't just X, it was Y').",
    ),
    (
        r"\bnot\s+just\b[^.!?]{1,50},\s*but\b",
        "AI antithesis crutch ('not just X, but Y').",
    ),
    (
        r"\bnot\s+merely\b[^.!?]{1,50}(?:,|;)\s*(?:but|rather)\b",
        "AI antithesis crutch ('not merely X, but/rather Y').",
    ),
    (
        r"\bmore\s+than\s+just\b",
        "Staged contrast phrasing ('more than just').",
    ),
]

AI_LEXICON_TERMS = (
    "tapestry", "symphony", "delve", "testament", "crucible", "beacon",
    "catalyst", "labyrinth", "mosaic", "unbeknownst", "interplay", "embark",
    "unravel", "unlock the secrets", "silent symphony", "hidden world",
    "profoundly", "transformative", "pivotal",
)

RHETORICAL_QUESTION_RE = re.compile(
    r"^\s*(?:have you ever wondered|what does it mean to|what if i told you|why do we)\b",
    re.IGNORECASE,
)

FACULTY_SYCOPHANCY_RE = re.compile(
    r"\b(?:your (?:groundbreaking|pioneering|seminal) (?:research|work|lab)\b|"
    r"ever since i read (?:dr\.|prof\.|professor\b)|"
    r"i have long admired your\b|prestigious (?:institution|university|program)\b|"
    r"dream (?:school|program|lab)\b)",
    re.IGNORECASE,
)

ADMISSIONS_SPEAK_RE = re.compile(
    r"\b(leverage my skills|global perspective|future leader|well-rounded|"
    r"change the world|make a difference|my journey|prestigious|dream school)\b",
    re.IGNORECASE,
)

GAP_CLOSED_SPOILER_RE = re.compile(
    r"(?:\b(?:this|that)\s+(?:experience\s+|moment\s+)?(?:taught|showed|proved\s+to)\s+me\b|"
    r"\b(?:in the end|ultimately),?\s+i\s+(?:learned|realized|discovered|understood)\b|"
    r"\bwhich\s+(?:taught|showed)\s+me\s+(?:the\s+(?:value|importance)\s+of|that)\b|"
    r"\bever\s+since\s+then,?\s+i\s+have\b)",
    re.IGNORECASE,
)

HEDGE_DILUTION_RE = re.compile(
    r"\b(?:somewhat|arguably|seemingly|potentially|relatively|essentially|"
    r"basically|kind of|sort of|tends to)\b",
    re.IGNORECASE,
)

WEAK_STAGING_RE = re.compile(
    r"^\s*(?:there\s+(?:is|are|was|were)\b|"
    r"it\s+is\s+(?:important|well\s+known|widely\s+known|clear|essential)\s+(?:to|that)\b|"
    r"(?:in\s+)?this\s+(?:essay|statement|paper),?\s+i\s+(?:will|aim\s+to|hope\s+to)\b)",
    re.IGNORECASE,
)

NOMINALIZATION_RE = re.compile(
    r"[a-z]+(?:tion|sion|ment|ity|ness|ance|ence|ization|ality)$",
    re.IGNORECASE,
)

GRAND_UNIVERSAL_RE = re.compile(
    r"\b(?:since the dawn of time|throughout (?:all of )?(?:human )?history|"
    r"humanity has always (?:struggled|wondered|sought)|from the beginning of time)\b",
    re.IGNORECASE,
)

RESUME_REHASH_RE = re.compile(
    r"(?:\bin\s+(?:freshman|9th|ninth)\s+(?:year|grade)\b.{0,120}"
    r"\b(?:sophomore|10th|tenth|junior|11th|eleventh)\b|"
    r"\b(?:as\s+(?:president|captain|founder|vice\s+president)\s+of\b|"
    r"i\s+(?:founded|co-founded)\s+a\s+non-?profit\b))",
    re.IGNORECASE,
)

SAVIOR_CLICHE_RE = re.compile(
    r"(?:\b(?:went|traveled|flew)\s+(?:there\s+)?to\s+(?:help|change|save)\s+them\b"
    r".{0,80}\b(?:changed|saved|taught)\s+me\b|"
    r"\bchang(?:e|ed|ing)\s+their\s+lives,?\s+but\s+they\s+(?:ended\s+up\s+)?chang(?:e|ed|ing)\s+mine\b|"
    r"\bdespite\s+having\s+(?:so\s+)?little,?\s+they\s+were\s+(?:so\s+)?happy\b)",
    re.IGNORECASE,
)

SPORTS_PLAYBYPLAY_RE = re.compile(
    r"\b(?:the\s+scoreboard\s+read|sweat\s+(?:stung|dripped|ran\s+down)\s+my|"
    r"clock\s+ticked\s+down|true\s+meaning\s+of\s+"
    r"(?:teamwork|perseverance|leadership|hard\s+work))\b",
    re.IGNORECASE,
)

PASSIVE_VOICE_RE = re.compile(
    r"\b(?:was|were|is|are|been|being)\s+(?:[a-z]+ly\s+)?[a-z]+(?:ed|en|wn|ht)\b",
    re.IGNORECASE,
)

CONTRACTION_RE = re.compile(
    r"\b[a-z]+'(?:t|re|ve|ll|d|m|s)\b",
    re.IGNORECASE,
)

CRISIS_MELODRAMA_RE = re.compile(
    r"\b(?:blood|bleeding|ambulance|sirens?|life\s+or\s+death|collapsed|"
    r"screaming|emergency\s+room|catastrophe|dying|death)\b",
    re.IGNORECASE,
)

LOW_STAKES_REVEAL_RE = re.compile(
    r"\b(?:spelling\s+bee|audition|violin|piano|recital|debate\s+round|"
    r"chess\s+match|video\s+game|homework|pop\s+quiz|cooking|recipe|presentation)\b",
    re.IGNORECASE,
)

ENDING_SUMMARY_RE = re.compile(
    r"\b(?:in\s+conclusion|to\s+summarize|in\s+summary|as\s+you\s+can\s+see|"
    r"to\s+conclude|all\s+in\s+all|overall,?\s+this\s+experience)\b",
    re.IGNORECASE,
)

ENDING_VALUES_LIST_RE = re.compile(
    r"\b(?:taught|showed|gave)\s+me\s+(?:the\s+(?:value|importance)\s+of\s+)?"
    r"[a-z-]+,\s+[a-z-]+,?\s+and\s+[a-z-]+\b",
    re.IGNORECASE,
)

ENDING_COLLEGE_PITCH_RE = re.compile(
    r"\b(?:look\s+forward\s+to\s+bringing\s+(?:these|my)|"
    r"bring\s+(?:these|my)\s+(?:qualities|skills|passion|perspective)\s+to\s+(?:your|the)\s+campus|"
    r"why\s+i\s+want\s+to\s+attend|thrive\s+at\s+(?:your|this)\s+(?:university|college|institution))\b",
    re.IGNORECASE,
)

ENDING_COURTESY_RE = re.compile(
    r"\bthank\s+you\s+for\s+(?:considering|reading|reviewing|your\s+time)\b",
    re.IGNORECASE,
)

ENDING_SWAPPABLE_RE = re.compile(
    r"(?:\bmake\s+a\s+lasting\s+impact\s+on\s+(?:the\s+world|humanity|society)\b|"
    r"\bchange\s+the\s+world\b|\bbring\s+my\s+passion\s+to\s+[A-Z]|"
    r"\bbrighter\s+future\s+for\s+(?:all|humanity|society)\b)",
)

ENDING_QUOTE_RE = re.compile(
    r"(?:\bas\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)?\s+once\s+said\b|"
    r'["“][^"”]{8,}["”]\s*[—–-]\s*[A-Z])',
)

PITCH_FLUFF_RE = re.compile(
    r"\b(?:hope this email finds you well|i am reaching out to|"
    r"synerg(?:y|ies)|game-?chang(?:er|ing)|disrupt(?:ing|ive) the industry|"
    r"pick your brain|multi-?billion-?dollar\s+(?:market|space|industry)|"
    r"visionary\s+founders?|cutting-?edge\s+(?:ai|artificial\s+intelligence)|"
    r"fast-?growing\s+team|massive\s+(?:interest|untapped\s+market))\b|"
    r"\btargeting\s+a\s+\$\d+[bm]\s+(?:untapped\s+)?market\b",
    re.IGNORECASE,
)

VAGUE_PITCH_CTA_RE = re.compile(
    r"\b(?:pick\s+your\s+brain|grab\s+coffee\s+sometime|let'?s\s+connect\s+sometime|"
    r"would\s+love\s+to\s+chat\s+sometime|touch\s+base\s+soon)\b",
    re.IGNORECASE,
)

EDITORIAL_THROAT_CLEAR_RE = re.compile(
    r"(?:^\s*lately,?\s+i'?ve\s+been\s+thinking\b|\bis\s+an\s+important\s+part\s+of\b|"
    r"^\s*we\s+all\s+know\s+that\b|^\s*as\s+(?:engineers|developers|founders),?\s+we\s+often\b|"
    r"^\s*let'?s\s+talk\s+about\b)",
    re.IGNORECASE,
)

BROCHURE_OPENER_RE = re.compile(
    r"\b(?:when considering my future|commitment to liberal arts stands out|"
    r"has always been my dream school|renowned faculty and diverse community)\b",
    re.IGNORECASE,
)

VIDEO_DEAD_GREETING_RE = re.compile(
    r"\b(?:hey\s+guys|what'?s\s+up\s+guys|welcome\s+back\s+to\s+my\s+channel|"
    r"in\s+this\s+video,?\s+i'?m\s+going\s+to|"
    r"before\s+we\s+(?:start|begin),?\s*(?:please\s+)?(?:like|hit|smash|subscribe))\b",
    re.IGNORECASE,
)

SOCIAL_SPAM_BAIT_RE = re.compile(
    r"\b(?:like\s+and\s+retweet|comment\s+['\"]?[a-z0-9]+['\"]?\s+below|"
    r"i'?m\s+(?:so\s+)?(?:thrilled|excited)\s+to\s+announce|"
    r"humbled\s+and\s+honored|repost\s+this\s+if\s+you\s+agree)\b",
    re.IGNORECASE,
)

SPEECH_DEAD_OPEN_RE = re.compile(
    r"\b(?:can\s+everyone\s+hear\s+me|thank\s+you\s+(?:so\s+much\s+)?for\s+having\s+me|"
    r"good\s+(?:morning|afternoon|evening),?\s*everyone|"
    r"today\s+i'?m\s+going\s+to\s+talk\s+about|let'?s\s+take\s+a\s+look\s+at\s+the\s+agenda)\b",
    re.IGNORECASE,
)

COPY_VAGUE_HYPE_RE = re.compile(
    r"\b(?:revolutionary\s+solution|next-?generation\s+platform|best-?in-?class|"
    r"elevate\s+your|unlock\s+your\s+full\s+potential|seamless\s+experience|"
    r"all-?in-?one\s+solution)\b",
    re.IGNORECASE,
)

FICTION_CLICHE_OPEN_RE = re.compile(
    r"\b(?:it\s+was\s+a\s+dark\s+and\s+stormy\s+night|once\s+upon\s+a\s+time|"
    r"woke\s+up\s+to\s+the\s+sound\s+of\s+(?:my|the)\s+alarm|let\s+me\s+introduce\s+myself)\b",
    re.IGNORECASE,
)

RUNWAY_OVEREXPLAIN_RE = re.compile(
    r"\b(?:what i mean (?:by this )?is|this metaphor (?:represents|means|symbolizes)|"
    r"in other words,?\s+this shows)\b",
    re.IGNORECASE,
)

# Two-tier reflective content classifier (replaces brittle trigger-word counting)
REFLECTION_EPISTEMIC_RE = re.compile(
    r"\b(?:realiz(?:e|ed|ing)|understood|assum(?:e|ed|ing)|rethought|"
    r"misjudg(?:e|ed|ing)|misread|recogniz(?:e|ed|ing)|question(?:ed|ing)|"
    r"doubt(?:ed|ing)|wonder(?:ed|ing)|admit(?:ted|ting)|blind spot|"
    r"used to (?:think|believe|assume)|for years i|looking back|in hindsight|"
    r"it turned out|turns out)\b",
    re.IGNORECASE,
)

REFLECTION_INTERNAL_MOTIVE_RE = re.compile(
    r"\b(?:ashamed|embarrassed|humiliated|vulnerable|coward(?:ice)?|ego|shame|"
    r"guilt|self-conscious|flinch(?:ed|ing)?|pretend(?:ed|ing)?|"
    r"hiding (?:behind|from|mistakes?|errors?|it)|"
    r"felt (?:safe|safer|smaller|exposed|wrong|foolish)|"
    r"keep(?:ing)? (?:my|the) (?:mistakes?|errors?|flaws?) (?:invisible|hidden|quiet)|"
    r"same (?:habit|fear|instinct|pattern|reflex|impulse)|"
    r"erase(?:d|ing)? half-finished)\b",
    re.IGNORECASE,
)

REFLECTION_REFRAME_RE = re.compile(
    r"\b(?:(?:wasn't|weren't|isn't|aren't) (?:just |only |really )?(?:about|because|lack of)|"
    r"(?:not|less|more|never) about|"
    r"the (?:real )?(?:problem|issue|lesson|truth|difference|hard part|point) "
    r"(?:was|is|wasn't|isn't))\b",
    re.IGNORECASE,
)

REFLECTION_GNOMIC_RE = re.compile(
    r"\byou (?:don't|do not|can't|cannot|never|only) [a-z]+\b",
    re.IGNORECASE,
)

REFLECTION_SUPPORT_INTERIOR_RE = re.compile(
    r"\b(?:fear|feared|afraid|scared|safe|safer|wrong|mistake|mistakes|mistaken|"
    r"habit|instinct|pattern|reflex|pride|honest|honesty|doubt|comfort|discomfort|"
    r"avoided|avoiding|hiding|hide|hesitated|hesitating|noticed|noticing|"
    r"taught|learned|learning|meant|meaning|mattered|matters|cared|"
    r"invisible|exposed|quietly|softly|softer|silence|errors?)\b",
    re.IGNORECASE,
)

REFLECTION_SUPPORT_SHIFT_RE = re.compile(
    r"\b(?:stopped|quit|no longer|anymore|"
    r"by (?:junior|senior|the end|then|spring|fall|winter|summer)|"
    r"until i|before that|after that|eventually|over time|slowly|"
    r"first time|instead of|rather than)\b",
    re.IGNORECASE,
)

REFLECTION_SUPPORT_CAUSAL_RE = re.compile(
    r"\b(?:because|so (?:i (?:wouldn't|couldn't|didn't)|nobody|no one)|"
    r"which (?:meant|felt|made|showed|kept|proved)|"
    r"that (?:meant|felt|made|showed)|why i|what kept|what made)\b",
    re.IGNORECASE,
)

REFLECTION_FIRST_PERSON_RE = re.compile(r"\b(?:i|my|me|myself)\b", re.IGNORECASE)
REFLECTION_STATE_VERB_RE = re.compile(
    r"\b(?:was|were|am|felt|became|stayed|kept|made|let|wanted|needed|tried|"
    r"could|couldn't|wouldn't)\b",
    re.IGNORECASE,
)
REFLECTION_STAGING_ONLY_RE = re.compile(
    r"\b(?:walked|marched|ran|packed|carried|boarded|lined up|drove|ate|slept)\b",
    re.IGNORECASE,
)

# Brysbaert-calibrated high-concreteness anchor vocabulary (sensory, physical, tangible)
CONCRETE_ANCHOR_WORDS = {
    "wire", "wires", "sponge", "microphone", "microphones", "thermistor", "antenna",
    "pipe", "copper", "garage", "lawn", "soil", "compost", "hive", "hives", "bees",
    "bee", "horn", "baritone", "tuba", "stopwatch", "bleachers", "tape", "valve",
    "valves", "level", "bubble", "elbows", "feet", "grass", "table", "whiteboard",
    "kitchen", "bread", "knife", "pan", "spaghetti", "radio", "iron", "solder",
    "soldering", "board", "trace", "pad", "box", "crate", "crates", "bottle",
    "water", "rain", "wind", "mud", "turf", "sensor", "sensors", "laptop", "screen",
    "keyboard", "paper", "notebook", "pen", "ink", "clock", "bell", "door", "brick",
    "steel", "wood", "wooden", "glass", "oil", "dust", "smoke", "ash", "ice", "snow",
    "blood", "sweat", "hand", "hands", "fingers", "eyes", "mouth", "throat", "jacket",
    "pocket", "shoes", "boots", "desk", "chair", "floor", "wall", "window", "roof",
    "street", "bus", "train", "car", "engine", "bike", "wheel", "rope", "hammer",
    "wrench", "screw", "bolt", "nail", "needle", "thread", "camera", "lens", "speaker",
    "cable", "battery", "chip", "chips", "circuit", "circuits", "meter", "ruler",
    "scale", "flask", "beaker", "slide", "microscope", "leaf", "blower", "wings",
    # Music / band / stage / craft / school / kitchen / nature / body physical nouns
    "clarinet", "clarinetist", "snare", "drum", "drummer", "trombone", "trumpet",
    "saxophone", "flute", "metronome", "mouthpiece", "reed", "asphalt", "sideline",
    "uniform", "shako", "plume", "bleacher", "whistle", "chalk", "court", "track",
    "pool", "violin", "cello", "piano", "guitar", "stage", "curtain", "apron",
    "oven", "stove", "mug", "spoon", "fork", "plate", "cup", "jar", "bucket",
    "brush", "paint", "canvas", "clay", "kiln", "fabric", "stitch", "saw", "drill",
    "clamp", "sandpaper", "plywood", "stone", "gravel", "sand", "river", "creek",
    "pond", "tree", "branch", "root", "seed", "petal", "feather", "shell", "bone",
    "mirror", "lamp", "bulb", "switch", "plug", "socket", "fan", "motor", "gear",
    "spring", "magnet", "prism", "coil", "diode", "resistor", "capacitor",
    "oscilloscope", "multimeter", "pipette", "petri", "syringe", "scalpel",
    "stethoscope", "bandage", "wheelchair", "backpack", "binder", "folder",
    "ledger", "receipt", "ticket", "stamp", "envelope", "key", "lock", "hinge",
    "chain", "ladder", "bench", "couch", "pillow", "blanket", "towel", "soap",
    "broom", "mop", "bin", "shelf", "drawer", "cabinet", "fridge", "sink", "faucet",
    "drain", "heel", "ankle", "knee", "shoulder", "elbow", "wrist", "thumb", "palm",
    "jaw", "tooth", "teeth", "hair", "scar", "blister", "callus",
    # Common singulars & everyday physical terms
    "finger", "eye", "foot", "head", "face", "voice", "breath", "room",
}

GENERIC_BODY_SCENE_WORDS = {
    "hand", "eye", "eyes", "foot", "feet", "head", "face", "mouth", "voice",
    "breath", "finger", "elbow", "shoulder", "heel", "knee", "door", "floor",
    "wall", "window", "room", "table", "chair", "desk", "paper",
}

TITLE_PREFIX_WORDS = {"mr", "ms", "mrs", "dr", "prof", "st", "jr", "sr"}


def _normalize_concrete_stem(tok: str) -> str | None:
    """Match lowercase token (or simple singular form) against CONCRETE_ANCHOR_WORDS."""
    w = tok.lower()
    if w in CONCRETE_ANCHOR_WORDS:
        return w
    if w.endswith("ies") and len(w) > 4:
        cand = w[:-3] + "y"
        if cand in CONCRETE_ANCHOR_WORDS:
            return cand
    if w.endswith("es") and len(w) > 3:
        cand = w[:-2]
        if cand in CONCRETE_ANCHOR_WORDS:
            return cand
    if w.endswith("s") and not w.endswith("ss") and len(w) > 3:
        cand = w[:-1]
        if cand in CONCRETE_ANCHOR_WORDS:
            return cand
    return None

ABSTRACT_CONCEPT_WORDS = ABSTRACT_BUZZWORDS | {
    "concept", "theory", "framework", "paradigm", "aspect", "factor", "notion",
    "experience", "experiences", "value", "values", "character", "identity",
    "mindset", "ambition", "trajectory", "opportunity", "opportunities", "challenge",
    "challenges", "importance", "significance", "effort", "efforts", "effortlessly",
    "successes", "failures", "belief", "beliefs", "philosophy", "ethos", "vision",
    "passionately", "meaningfully", "deeply", "profound", "intellectual", "vitality",
    "leadership", "teamwork", "perseverance", "collaboration", "empathy", "diversity",
}


@dataclass
class Violation:
    code: str
    severity: str  # "kill" | "high" | "medium" | "low"
    penalty: int
    message: str
    evidence: str = ""


@dataclass
class LintResult:
    id: str
    mechanic: str
    text: str
    status: str  # "PASS" | "REVISE" | "KILL"
    score: int
    word_count: int
    sentence_count: int
    concrete_anchors: int
    abstract_hits: int
    violations: list[Violation] = field(default_factory=list)


def split_sentences(text: str) -> list[str]:
    """Split text into sentences while protecting decimals and common abbreviations."""
    protected = text.strip()
    if not protected:
        return []

    for abbr in ABBREVIATIONS:
        pattern = re.compile(r"\b" + re.escape(abbr), re.IGNORECASE)
        if pattern.search(protected):
            protected = pattern.sub(lambda m: m.group(0).replace(".", "<DOT>"), protected)

    # Protect decimal numbers like 3.14 or 0.99
    protected = re.sub(r"(?<=\d)\.(?=\d)", "<DOT>", protected)

    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\"“'(\[])", protected)
    sentences = [p.replace("<DOT>", ".").strip() for p in parts if p.strip()]
    return sentences


def tokenize_words(text: str) -> list[str]:
    """Return word tokens preserving internal hyphens/apostrophes."""
    return re.findall(r"[A-Za-z0-9]+(?:[-'][A-Za-z0-9]+)*", text)


def extract_numbers(text: str) -> set[str]:
    """Extract normalized numeric literals and written numbers paired with units/nouns."""
    nums: set[str] = set()
    # Numeric tokens: $9, 42%, 3.14, 2024, 14
    for match in re.finditer(r"[$€£]?\b\d+(?:\.\d+)?%?", text):
        cleaned = match.group(0).lstrip("$€£").rstrip("%")
        if "." in cleaned:
            cleaned = cleaned.rstrip("0").rstrip(".") or "0"
        nums.add(cleaned)

    # Written numbers followed by unit/countable nouns ("three weeks", "eleven weeks")
    written_re = re.compile(
        r"\b(" + "|".join(WRITTEN_NUMBERS.keys()) + r")\s+" + UNIT_OR_COUNTABLE_FOLLOWERS + r"\b",
        re.IGNORECASE,
    )
    for match in written_re.finditer(text):
        word = match.group(1).lower()
        nums.add(WRITTEN_NUMBERS[word])

    return nums


def content_tokens(text: str) -> set[str]:
    """Extract lowercased content tokens for Fact-Lock overlap checks."""
    tokens = {w.lower() for w in tokenize_words(text)}
    return {t for t in tokens if len(t) > 2 and t not in STOPWORDS}


def count_concrete_anchors(text: str, sentences: list[str]) -> int:
    """Count numbers/units, technical terms, quotes, and non-initial capitalized entities."""
    anchors = 0

    # Numeric expressions or written numbers + units
    anchors += len(extract_numbers(text))

    # Hyphenated technical/compound specifics (e.g., soil-respiration, gas-flux, low-cost)
    anchors += len(re.findall(r"\b[A-Za-z0-9]+-[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*\b", text))

    # Chemical/alphanumeric identifiers (CO2, 20 MHz, Python-like proper terms)
    anchors += len(re.findall(r"\b[A-Z]{2,}[0-9]*\b", text))

    # Non-sentence-initial capitalized words (e.g., Jupiter, Python, Linux)
    for sent in sentences:
        words = re.findall(r"[A-Za-z][A-Za-z0-9'-]*", sent)
        for idx, word in enumerate(words):
            if idx == 0:
                continue
            if word[0].isupper() and word.lower() not in {"i", "i'm", "i've", "i'd", "i'll"}:
                anchors += 1

    # Quoted concrete spans (short single/double quotes that aren't famous-quote openers)
    anchors += len(re.findall(r'"[^"\n]{2,40}"', text))

    # Distinct Brysbaert-calibrated concrete nouns (singularized)
    concrete_nouns: set[str] = set()
    for tok in tokenize_words(text):
        stem = _normalize_concrete_stem(tok)
        if stem is not None:
            concrete_nouns.add(stem)
    anchors += len(concrete_nouns)

    return anchors


def voice_metrics(text: str) -> dict[str, float]:
    """Compute basic stylometric voice signature from a sample or candidate."""
    sentences = split_sentences(text) or [text]
    words = tokenize_words(text)
    if not words:
        return {"mean_sent_len": 0.0, "mean_word_len": 0.0}
    alpha_lengths = [len(re.sub(r"[^A-Za-z]", "", w)) for w in words]
    alpha_lengths = [n for n in alpha_lengths if n > 0]
    mean_word_len = sum(alpha_lengths) / len(alpha_lengths) if alpha_lengths else 0.0
    mean_sent_len = len(words) / len(sentences)
    return {
        "mean_sent_len": mean_sent_len,
        "mean_word_len": mean_word_len,
    }


def estimate_syllables(word: str) -> int:
    """Estimate English syllable count for read-aloud register heuristics."""
    cleaned = re.sub(r"[^a-z]", "", word.lower())
    if not cleaned:
        return 0
    if len(cleaned) <= 3:
        return 1
    cleaned = re.sub(r"(?:[^laeiouy]es|ed|[^laeiouy]e)$", "", cleaned)
    cleaned = re.sub(r"^y", "", cleaned)
    groups = re.findall(r"[aeiouy]{1,2}", cleaned)
    return max(1, len(groups))


def score_concreteness(text: str) -> float:
    """Estimate Brysbaert-scale concreteness (1.0=abstract, 5.0=concrete)."""
    tokens = [w.lower() for w in tokenize_words(text)]
    if not tokens:
        return 3.0

    scores: list[float] = []
    sentences = split_sentences(text)
    proper_mid_sentence: set[str] = set()
    for sent in sentences:
        sent_words = re.findall(r"[A-Za-z][A-Za-z0-9'-]*", sent)
        for idx, w in enumerate(sent_words):
            if idx > 0 and w[0].isupper() and w.lower() not in {"i", "i'm", "i've", "i'd", "i'll"}:
                proper_mid_sentence.add(w.lower())

    for tok in tokens:
        if tok in STOPWORDS:
            continue
        if any(ch.isdigit() for ch in tok):
            scores.append(4.6)
        elif _normalize_concrete_stem(tok) is not None or tok in proper_mid_sentence or "-" in tok:
            scores.append(4.5)
        elif tok in ABSTRACT_CONCEPT_WORDS or (len(tok) >= 8 and NOMINALIZATION_RE.match(tok)):
            scores.append(1.9)
        elif tok.endswith(("ly", "ness", "ism", "ity")):
            scores.append(2.2)
        else:
            scores.append(3.2)

    if not scores:
        return 3.0
    mean_score = sum(scores) / len(scores)
    return round(max(1.0, min(5.0, mean_score)), 2)


def score_sentence_reflection(sentence: str) -> tuple[float, list[str]]:
    """Score reflective content using epistemic, motive, reframe, and behavioral-shift signals."""
    score = 0.0
    signals: list[str] = []

    for label, pattern in (
        ("epistemic", REFLECTION_EPISTEMIC_RE),
        ("internal_motive", REFLECTION_INTERNAL_MOTIVE_RE),
        ("reframe", REFLECTION_REFRAME_RE),
        ("gnomic", REFLECTION_GNOMIC_RE),
    ):
        if pattern.search(sentence):
            score += 1.5
            signals.append(label)

    for label, pattern in (
        ("interior", REFLECTION_SUPPORT_INTERIOR_RE),
        ("shift", REFLECTION_SUPPORT_SHIFT_RE),
        ("causal", REFLECTION_SUPPORT_CAUSAL_RE),
    ):
        if pattern.search(sentence):
            score += 0.75
            signals.append(label)

    if (
        REFLECTION_FIRST_PERSON_RE.search(sentence)
        and REFLECTION_STATE_VERB_RE.search(sentence)
        and not REFLECTION_STAGING_ONLY_RE.search(sentence)
        and score_concreteness(sentence) <= 3.35
    ):
        score += 0.75
        signals.append("self_abstraction")

    return score, signals


def is_reflective_sentence(sentence: str) -> bool:
    """Return True when a sentence carries genuine reflective content (threshold >= 1.5)."""
    score, _ = score_sentence_reflection(sentence)
    return score >= 1.5


def _check_ai_tells(clean_text: str, word_count: int) -> list[Violation]:
    """Detect shared AI structural tells and purple-prose lexicon."""
    violations: list[Violation] = []
    for pattern, msg in AI_ANTITHESIS_PATTERNS:
        m = re.search(pattern, clean_text, flags=re.IGNORECASE)
        if m:
            violations.append(
                Violation(
                    code="AI_ANTITHESIS",
                    severity="high",
                    penalty=22,
                    message=msg,
                    evidence=m.group(0),
                )
            )
            break

    for term in AI_LEXICON_TERMS:
        if re.search(r"\b" + re.escape(term) + r"\b", clean_text, flags=re.IGNORECASE):
            violations.append(
                Violation(
                    code="AI_LEXICON",
                    severity="medium",
                    penalty=12,
                    message=f"Overused AI/purple-prose lexicon term '{term}'.",
                    evidence=term,
                )
            )

    em_dashes = clean_text.count("—") + clean_text.count("--")
    if em_dashes > 1:
        violations.append(
            Violation(
                code="EXCESS_EM_DASHES",
                severity="low",
                penalty=6,
                message=f"Excessive em-dash punctuation ({em_dashes} found; limit 1).",
            )
        )

    commas = clean_text.count(",")
    if word_count >= 20 and (commas / word_count) > 0.09:
        violations.append(
            Violation(
                code="HIGH_COMMA_DENSITY",
                severity="low",
                penalty=6,
                message=f"High comma density ({commas}/{word_count} words = {commas / word_count:.1%}).",
            )
        )
    return violations


def _extract_mid_sentence_entities(text: str) -> list[str]:
    """Extract non-sentence-initial capitalized proper nouns (excluding pronouns/titles)."""
    entities: list[str] = []
    seen: set[str] = set()
    for sent in split_sentences(text):
        words = re.findall(r"[A-Za-z][A-Za-z0-9'-]*", sent)
        for idx, word in enumerate(words):
            if idx == 0:
                continue
            low = word.lower().strip(".")
            if low in {"i", "i'm", "i've", "i'd", "i'll"} or low in TITLE_PREFIX_WORDS:
                continue
            if word[0].isupper() and len(word) >= 2:
                key = low
                if key not in seen:
                    seen.add(key)
                    entities.append(word)
    return entities


def _check_fact_lock(
    clean_text: str,
    facts: list[str] | None,
    *,
    synthetic: bool = False,
) -> list[Violation]:
    """Verify numeric literals, content overlap, and (when real) entities/artifacts against Fact Bank."""
    if not facts:
        return []
    violations: list[Violation] = []
    facts_blob = "\n".join(facts)
    facts_lower = facts_blob.lower()
    fact_numbers = extract_numbers(facts_blob)
    cand_numbers = extract_numbers(clean_text)
    hallucinated = sorted(cand_numbers - fact_numbers)
    if hallucinated:
        violations.append(
            Violation(
                code="HALLUCINATED_NUMBER",
                severity="kill",
                penalty=40,
                message=f"Candidate contains numeric value(s) absent from Verified Fact Bank: {', '.join(hallucinated)}.",
                evidence=", ".join(hallucinated),
            )
        )

    fact_tokens = content_tokens(facts_blob)
    cand_tokens = content_tokens(clean_text)
    if not (cand_tokens & fact_tokens):
        violations.append(
            Violation(
                code="UNGROUNDED_HOOK",
                severity="high",
                penalty=22,
                message="Zero content-word overlap with Verified Fact Bank.",
            )
        )

    if not synthetic:
        unverified_entities = [
            ent
            for ent in _extract_mid_sentence_entities(clean_text)
            if ent.lower() not in facts_lower
        ]
        if unverified_entities:
            violations.append(
                Violation(
                    code="UNVERIFIED_ENTITY",
                    severity="high",
                    penalty=22,
                    message=(
                        "Proper noun(s) not found in Verified Fact Bank: "
                        f"{', '.join(unverified_entities[:5])}."
                    ),
                    evidence=", ".join(unverified_entities[:5]),
                )
            )

        fact_stems: set[str] = set()
        for ftok in tokenize_words(facts_blob):
            stem = _normalize_concrete_stem(ftok)
            if stem is not None:
                fact_stems.add(stem)
                fact_stems.add(ftok.lower())
        fact_stems |= fact_tokens

        cand_artifacts: list[str] = []
        seen_art: set[str] = set()
        for ctok in tokenize_words(clean_text):
            stem = _normalize_concrete_stem(ctok)
            if stem is None or stem in GENERIC_BODY_SCENE_WORDS or ctok.lower() in GENERIC_BODY_SCENE_WORDS:
                continue
            if stem in seen_art:
                continue
            seen_art.add(stem)
            if stem not in fact_stems and ctok.lower() not in fact_stems:
                cand_artifacts.append(ctok.lower())

        if cand_artifacts:
            severity = "high" if len(cand_artifacts) >= 2 else "medium"
            penalty = 22 if len(cand_artifacts) >= 2 else 14
            violations.append(
                Violation(
                    code="UNVERIFIED_ARTIFACT",
                    severity=severity,
                    penalty=penalty,
                    message=(
                        "Concrete artifact(s) absent from Verified Fact Bank: "
                        f"{', '.join(cand_artifacts[:6])}."
                    ),
                    evidence=", ".join(cand_artifacts[:6]),
                )
            )
    return violations


def _check_voice_drift(clean_text: str, voice_sample: str | None) -> list[Violation]:
    """Detect stylometric drift against an unedited applicant writing sample."""
    if not voice_sample or not voice_sample.strip():
        return []
    sample_m = voice_metrics(voice_sample)
    cand_m = voice_metrics(clean_text)
    word_len_diff = abs(cand_m["mean_word_len"] - sample_m["mean_word_len"])
    sent_len_ratio = (
        cand_m["mean_sent_len"] / sample_m["mean_sent_len"]
        if sample_m["mean_sent_len"] > 0
        else 1.0
    )
    if word_len_diff > 1.2 or (sent_len_ratio > 1.9 and cand_m["mean_sent_len"] > 28):
        return [
            Violation(
                code="VOICE_DRIFT",
                severity="medium",
                penalty=10,
                message=(
                    f"Style drift from voice sample (avg word len {cand_m['mean_word_len']:.2f} vs "
                    f"{sample_m['mean_word_len']:.2f}; avg sent len {cand_m['mean_sent_len']:.1f} vs "
                    f"{sample_m['mean_sent_len']:.1f})."
                ),
            )
        ]
    return []


def _finalize_result(
    cand_id: str,
    mechanic: str,
    clean_text: str,
    word_count: int,
    sentence_count: int,
    concrete_anchors: int,
    abstract_hits: int,
    violations: list[Violation],
) -> LintResult:
    """Compute final score/status from accumulated violations."""
    total_penalty = sum(v.penalty for v in violations)
    score = max(0, 100 - total_penalty)
    has_kill = any(v.severity == "kill" for v in violations)

    if has_kill or score < 50:
        status = "KILL"
    elif score >= 80:
        status = "PASS"
    else:
        status = "REVISE"

    return LintResult(
        id=cand_id,
        mechanic=mechanic,
        text=clean_text,
        status=status,
        score=score,
        word_count=word_count,
        sentence_count=sentence_count,
        concrete_anchors=concrete_anchors,
        abstract_hits=abstract_hits,
        violations=violations,
    )


def lint_candidate(
    cand_id: str,
    text: str,
    audience: str = "faculty_sop",
    mechanic: str = "unspecified",
    facts: list[str] | None = None,
    voice_sample: str | None = None,
    activities: list[str] | None = None,
    context_text: str | None = None,
    synthetic: bool = False,
) -> LintResult:
    """Run all deterministic Stage-3 checks on a single hook candidate."""
    clean_text = text.strip()
    sentences = split_sentences(clean_text)
    words = tokenize_words(clean_text)
    word_count = len(words)
    sentence_count = len(sentences)
    violations: list[Violation] = []

    # 1. Mode-scoped sentence & word economy
    min_hard, min_soft, max_soft, max_hard, max_sents_warn, max_sents_hard = MODE_BUDGETS.get(
        audience, (8, 15, 65, 80, 4, 5)
    )
    if word_count < min_hard or word_count > max_hard or sentence_count >= max_sents_hard:
        violations.append(
            Violation(
                code="LENGTH_BUDGET_HIGH",
                severity="high",
                penalty=20,
                message=(
                    f"Outside {audience} hook budget ({word_count} words, {sentence_count} sentences; "
                    f"target {min_soft}-{max_soft} words, <{max_sents_warn} sentences)."
                ),
            )
        )
    elif word_count < min_soft or word_count > max_soft or sentence_count == max_sents_warn:
        violations.append(
            Violation(
                code="LENGTH_BUDGET_WARN",
                severity="medium",
                penalty=8,
                message=(
                    f"Slightly outside ideal {audience} hook budget ({word_count} words, {sentence_count} sentences; "
                    f"ideal {min_soft}-{max_soft} words)."
                ),
            )
        )

    # 2. Cliché & Admissions-Trope Graveyard
    for code, severity, penalty, pattern, msg in CLICHE_PATTERNS:
        m = re.search(pattern, clean_text, flags=re.IGNORECASE)
        if m:
            violations.append(
                Violation(
                    code=code,
                    severity=severity,
                    penalty=penalty,
                    message=msg,
                    evidence=m.group(0),
                )
            )

    # 3. Audience-specific guardrails
    if audience == "faculty_sop":
        m = FACULTY_SYCOPHANCY_RE.search(clean_text)
        if m:
            violations.append(
                Violation(
                    code="FACULTY_SYCOPHANCY",
                    severity="kill",
                    penalty=40,
                    message="Sycophantic or formulaic flattery toward target faculty/program.",
                    evidence=m.group(0),
                )
            )
        m2 = ADMISSIONS_SPEAK_RE.search(clean_text)
        if m2:
            violations.append(
                Violation(
                    code="ADMISSIONS_SPEAK",
                    severity="high",
                    penalty=18,
                    message="Generic admissions-speak inappropriate for faculty readers.",
                    evidence=m2.group(0),
                )
            )
    elif audience in ("undergrad_admissions", "fellowship"):
        m2 = ADMISSIONS_SPEAK_RE.search(clean_text)
        if m2:
            violations.append(
                Violation(
                    code="ADMISSIONS_SPEAK",
                    severity="high",
                    penalty=18,
                    message="Corporate/admissions-speak buzzword undermines authentic voice.",
                    evidence=m2.group(0),
                )
            )
        sav = SAVIOR_CLICHE_RE.search(clean_text)
        if sav:
            violations.append(
                Violation(
                    code="SAVIOR_CLICHE",
                    severity="kill",
                    penalty=40,
                    message="Mission-trip / voluntourism epiphany cliché.",
                    evidence=sav.group(0),
                )
            )
        if audience == "undergrad_admissions":
            rr = RESUME_REHASH_RE.search(clean_text)
            if rr:
                violations.append(
                    Violation(
                        code="RESUME_REHASH",
                        severity="high",
                        penalty=20,
                        message="Prose CV / resume-rehash duplicates the Common App Activities List.",
                        evidence=rr.group(0),
                    )
                )
            sp = SPORTS_PLAYBYPLAY_RE.search(clean_text)
            if sp:
                violations.append(
                    Violation(
                        code="SPORTS_PLAYBYPLAY",
                        severity="kill",
                        penalty=40,
                        message="Sports play-by-play / Big-Game cliché opener.",
                        evidence=sp.group(0),
                    )
                )
    elif audience == "pitch_cold":
        seen_pf: set[str] = set()
        for pf in PITCH_FLUFF_RE.finditer(clean_text):
            key = pf.group(0).lower()
            if key in seen_pf:
                continue
            seen_pf.add(key)
            violations.append(
                Violation(
                    code="PITCH_FLUFF",
                    severity="high",
                    penalty=20,
                    message="Generic cold-email, hype, or TAM-trap phrasing triggers instant archive.",
                    evidence=pf.group(0),
                )
            )
    elif audience == "general":
        et = EDITORIAL_THROAT_CLEAR_RE.search(clean_text)
        if et:
            violations.append(
                Violation(
                    code="EDITORIAL_THROAT_CLEAR",
                    severity="high",
                    penalty=18,
                    message="Warm-up throat-clearing opener fails the 'Delete the First Sentence' test.",
                    evidence=et.group(0),
                )
            )
    elif audience == "short_video":
        vg = VIDEO_DEAD_GREETING_RE.search(clean_text)
        if vg:
            violations.append(
                Violation(
                    code="VIDEO_DEAD_GREETING",
                    severity="kill",
                    penalty=40,
                    message="Dead-air greeting or subscribe plea kills 3-second retention.",
                    evidence=vg.group(0),
                )
            )
    elif audience == "social_thread":
        sb = SOCIAL_SPAM_BAIT_RE.search(clean_text)
        if sb:
            violations.append(
                Violation(
                    code="SOCIAL_SPAM_BAIT",
                    severity="high",
                    penalty=22,
                    message="Engagement-bait or canned LinkedIn announcement phrasing triggers scroll-past.",
                    evidence=sb.group(0),
                )
            )
        if len(clean_text) > 280:
            violations.append(
                Violation(
                    code="SOCIAL_OVER_280",
                    severity="high",
                    penalty=20,
                    message=f"Social post hook exceeds 280 characters ({len(clean_text)} chars).",
                )
            )
    elif audience == "speech_keynote":
        sd = SPEECH_DEAD_OPEN_RE.search(clean_text)
        if sd:
            violations.append(
                Violation(
                    code="SPEECH_DEAD_OPEN",
                    severity="kill",
                    penalty=40,
                    message="Mic-check, thank-you, or agenda-slide opening wastes the first 15 seconds.",
                    evidence=sd.group(0),
                )
            )
        long_sents = [s for s in sentences if len(tokenize_words(s)) > 28]
        if long_sents:
            violations.append(
                Violation(
                    code="SPEECH_BREATH_RUNON",
                    severity="medium",
                    penalty=10,
                    message=f"Sentence exceeds spoken breath limit ({len(tokenize_words(long_sents[0]))} words > 28).",
                )
            )
    elif audience == "marketing_copy":
        seen_ch: set[str] = set()
        for ch in COPY_VAGUE_HYPE_RE.finditer(clean_text):
            key = ch.group(0).lower()
            if key in seen_ch:
                continue
            seen_ch.add(key)
            violations.append(
                Violation(
                    code="COPY_VAGUE_HYPE",
                    severity="high",
                    penalty=20,
                    message="Generic marketing hype replaces concrete user outcome (Ogilvy specificity rule).",
                    evidence=ch.group(0),
                )
            )
    elif audience == "creative_fiction":
        fc = FICTION_CLICHE_OPEN_RE.search(clean_text)
        if fc:
            violations.append(
                Violation(
                    code="FICTION_CLICHE_OPEN",
                    severity="kill",
                    penalty=40,
                    message="Stock fiction opening trope destroys narrative immersion.",
                    evidence=fc.group(0),
                )
            )

    gu = GRAND_UNIVERSAL_RE.search(clean_text)
    if gu:
        violations.append(
            Violation(
                code="GRAND_UNIVERSAL",
                severity="high",
                penalty=20,
                message="Grand universal declaration says nothing specific about the writer.",
                evidence=gu.group(0),
            )
        )

    # 4. AI structural tells & rhetorical opener
    violations.extend(_check_ai_tells(clean_text, word_count))

    if audience not in ("short_video", "speech_keynote"):
        rq = RHETORICAL_QUESTION_RE.search(clean_text)
        if rq:
            violations.append(
                Violation(
                    code="RHETORICAL_OPENER",
                    severity="high",
                    penalty=18,
                    message="Rhetorical-question throat-clearing opener.",
                    evidence=rq.group(0),
                )
            )

    # 5. Specificity & deterministic Swap-Test proxy
    concrete_anchors = count_concrete_anchors(clean_text, sentences)
    lower_words = [w.lower() for w in words]
    abstract_hits = sum(1 for w in lower_words if w in ABSTRACT_BUZZWORDS)

    skip_swap = audience == "creative_fiction" or (audience == "marketing_copy" and word_count < 12)
    if not skip_swap and concrete_anchors == 0 and (abstract_hits >= 2 or word_count >= 15):
        violations.append(
            Violation(
                code="SWAP_TEST_FAIL",
                severity="high",
                penalty=25,
                message="Zero concrete anchors (numbers, units, entities, or artifacts); fails the Swap Test.",
            )
        )

    # 6. Fact-Lock & anti-hallucination gate
    violations.extend(_check_fact_lock(clean_text, facts, synthetic=synthetic))

    # 7. Voice calibration check
    violations.extend(_check_voice_drift(clean_text, voice_sample))

    # 8. Attention-science checks (Boyd/Pennebaker, Aubin Le Quéré/Matias, Freeling, Kidd, Toubia)
    if audience != "creative_fiction":
        spoiler = GAP_CLOSED_SPOILER_RE.search(clean_text)
        if spoiler:
            violations.append(
                Violation(
                    code="GAP_CLOSED_SPOILER",
                    severity="high",
                    penalty=20,
                    message="Premature Act-3 moral or resolution closes the curiosity gap before Sentence 4.",
                    evidence=spoiler.group(0),
                )
            )

    hedges = HEDGE_DILUTION_RE.findall(clean_text)
    if hedges:
        unique_hedges = ", ".join(dict.fromkeys(h.lower() for h in hedges))
        violations.append(
            Violation(
                code="HEDGE_DILUTION",
                severity="medium",
                penalty=10,
                message="Defensive hedging weakens opening authority (Freeling et al., PNAS).",
                evidence=unique_hedges,
            )
        )

    cand_content = content_tokens(clean_text)
    cand_voice = voice_metrics(clean_text)
    nom_hits = [w for w in cand_content if len(w) >= 8 and NOMINALIZATION_RE.match(w)]
    if word_count >= 15 and (
        (len(nom_hits) >= 4 and len(nom_hits) / max(len(cand_content), 1) >= 0.25)
        or cand_voice["mean_word_len"] >= 6.4
    ):
        violations.append(
            Violation(
                code="COGNITIVE_OVERLOAD",
                severity="medium",
                penalty=12,
                message=(
                    f"Dense nominalizations/jargon (avg word len {cand_voice['mean_word_len']:.2f}, "
                    f"{len(nom_hits)} nominalizations) exceed Goldilocks fluency."
                ),
                evidence=", ".join(sorted(nom_hits)[:4]) if nom_hits else "",
            )
        )

    weak_stage = WEAK_STAGING_RE.search(clean_text)
    if weak_stage:
        violations.append(
            Violation(
                code="WEAK_STAGING_OPENER",
                severity="medium",
                penalty=10,
                message="Static throat-clearing or pre-emptive summary opener delays scene/problem entry.",
                evidence=weak_stage.group(0),
            )
        )

    if len(sentences) >= 2:
        for idx in range(len(sentences) - 1):
            s1_toks = content_tokens(sentences[idx])
            s2_toks = content_tokens(sentences[idx + 1])
            if len(s1_toks) >= 4 and len(s2_toks) >= 4:
                union = s1_toks | s2_toks
                jaccard = len(s1_toks & s2_toks) / len(union) if union else 0.0
                if jaccard >= 0.50:
                    violations.append(
                        Violation(
                            code="LOW_SEMANTIC_TURN",
                            severity="medium",
                            penalty=10,
                            message=(
                                f"Sentence {idx + 2} repeats Sentence {idx + 1} (Jaccard {jaccard:.2f}) "
                                "instead of executing a conceptual Turn (Toubia et al., PNAS)."
                            ),
                        )
                    )
                    break

    # 9. Common App Activities deduplication, Read-Aloud Register, and Anti-Fake-Out checks
    if activities and cand_content:
        for act in activities:
            act_tokens = content_tokens(act)
            overlap = sorted(cand_content & act_tokens)
            if len(overlap) >= 4 and len(overlap) / len(cand_content) >= 0.45:
                violations.append(
                    Violation(
                        code="ACTIVITY_DUPLICATE",
                        severity="high",
                        penalty=18,
                        message="Opening duplicates an Activities List / CV entry instead of adding new perspective.",
                        evidence=", ".join(overlap[:5]),
                    )
                )
                break

    if audience == "undergrad_admissions" and word_count >= 15:
        poly_words = [
            w for w in words if len(re.sub(r"[^A-Za-z]", "", w)) >= 8 and estimate_syllables(w) >= 4
        ]
        passive_hits = PASSIVE_VOICE_RE.findall(clean_text)
        contractions = CONTRACTION_RE.findall(clean_text)
        if (len(poly_words) >= 4 and len(poly_words) / word_count >= 0.16) or (
            len(passive_hits) >= 2 and len(contractions) == 0 and cand_voice["mean_word_len"] >= 5.6
        ):
            violations.append(
                Violation(
                    code="ROBOTIC_REGISTER",
                    severity="medium",
                    penalty=12,
                    message="Over-formal Latinate or passive register fails the read-aloud teenage voice check.",
                    evidence=", ".join(poly_words[:4]) if poly_words else ", ".join(passive_hits[:2]),
                )
            )

    if context_text and context_text.strip():
        crisis_match = CRISIS_MELODRAMA_RE.search(clean_text)
        reveal_match = LOW_STAKES_REVEAL_RE.search(context_text)
        if crisis_match and reveal_match and not LOW_STAKES_REVEAL_RE.search(clean_text):
            violations.append(
                Violation(
                    code="FAKE_OUT_MISMATCH",
                    severity="high",
                    penalty=22,
                    message=(
                        f"High-crisis hook ('{crisis_match.group(0)}') mismatches low-stakes reveal "
                        f"('{reveal_match.group(0)}') in bridge/ending."
                    ),
                    evidence=f"{crisis_match.group(0)} -> {reveal_match.group(0)}",
                )
            )

    return _finalize_result(
        cand_id=cand_id,
        mechanic=mechanic,
        clean_text=clean_text,
        word_count=word_count,
        sentence_count=sentence_count,
        concrete_anchors=concrete_anchors,
        abstract_hits=abstract_hits,
        violations=violations,
    )


def lint_short(
    cand_id: str,
    text: str,
    audience: str = "undergrad_admissions",
    mechanic: str = "short_supplement",
    facts: list[str] | None = None,
    voice_sample: str | None = None,
    activities: list[str] | None = None,
    min_words: int = 75,
    max_words: int = 250,
    synthetic: bool = False,
) -> LintResult:
    """Lint 100-250 word supplemental essays (compressed Hook + Mechanism + Vector)."""
    clean_text = text.strip()
    sentences = split_sentences(clean_text)
    words = tokenize_words(clean_text)
    word_count = len(words)
    sentence_count = len(sentences)
    violations: list[Violation] = []

    if word_count > max_words:
        violations.append(
            Violation(
                code="SHORT_WORD_LIMIT",
                severity="high",
                penalty=20,
                message=f"Exceeds supplemental limit ({word_count} words > {max_words} max).",
            )
        )
    elif word_count < min_words:
        violations.append(
            Violation(
                code="SHORT_WORD_LIMIT",
                severity="medium",
                penalty=10,
                message=f"Under target supplemental length ({word_count} words < {min_words} min).",
            )
        )

    opener = sentences[0] if sentences else clean_text
    for code, severity, penalty, pattern, msg in CLICHE_PATTERNS:
        m = re.search(pattern, opener, flags=re.IGNORECASE)
        if m:
            violations.append(
                Violation(code=code, severity=severity, penalty=penalty, message=msg, evidence=m.group(0))
            )
    for code, regex, msg, pen in (
        ("GRAND_UNIVERSAL", GRAND_UNIVERSAL_RE, "Grand universal opener wastes scarce supplemental words.", 20),
        ("WEAK_STAGING_OPENER", WEAK_STAGING_RE, "Static throat-clearing opener delays substance.", 10),
        ("RHETORICAL_OPENER", RHETORICAL_QUESTION_RE, "Rhetorical-question opener wastes words.", 18),
        ("BROCHURE_OPENER", BROCHURE_OPENER_RE, "Generic admissions-brochure praise wastes Words 1-20.", 18),
    ):
        m = regex.search(opener)
        if m:
            violations.append(Violation(code=code, severity="high" if pen >= 18 else "medium", penalty=pen, message=msg, evidence=m.group(0)))

    if audience == "pitch_cold":
        seen_pf: set[str] = set()
        for pf in PITCH_FLUFF_RE.finditer(clean_text):
            key = pf.group(0).lower()
            if key in seen_pf:
                continue
            seen_pf.add(key)
            violations.append(
                Violation(
                    code="PITCH_FLUFF",
                    severity="high",
                    penalty=20,
                    message="Generic cold-pitch buzzwords or TAM trap reduce reply odds.",
                    evidence=pf.group(0),
                )
            )
        vcta = VAGUE_PITCH_CTA_RE.search(clean_text)
        if vcta:
            violations.append(
                Violation(
                    code="VAGUE_PITCH_CTA",
                    severity="medium",
                    penalty=12,
                    message="Vague coffee/chat ask; replace with a crisp, time-boxed next step.",
                    evidence=vcta.group(0),
                )
            )
    elif audience == "general":
        et = EDITORIAL_THROAT_CLEAR_RE.search(opener)
        if et:
            violations.append(
                Violation(
                    code="EDITORIAL_THROAT_CLEAR",
                    severity="high",
                    penalty=18,
                    message="Warm-up throat-clearing opener fails the 'Delete the First Sentence' test.",
                    evidence=et.group(0),
                )
            )

    violations.extend(_check_ai_tells(clean_text, word_count))
    hedges = HEDGE_DILUTION_RE.findall(clean_text)
    if hedges:
        violations.append(
            Violation(
                code="HEDGE_DILUTION",
                severity="medium",
                penalty=10,
                message="Defensive hedging weakens short-form punch.",
                evidence=", ".join(dict.fromkeys(h.lower() for h in hedges)),
            )
        )

    cand_content = content_tokens(clean_text)
    cand_voice = voice_metrics(clean_text)
    if audience == "undergrad_admissions" and word_count >= 15:
        poly_words = [
            w for w in words if len(re.sub(r"[^A-Za-z]", "", w)) >= 8 and estimate_syllables(w) >= 4
        ]
        passive_hits = PASSIVE_VOICE_RE.findall(clean_text)
        contractions = CONTRACTION_RE.findall(clean_text)
        if (len(poly_words) >= 6 and len(poly_words) / word_count >= 0.16) or (
            len(passive_hits) >= 3 and len(contractions) == 0 and cand_voice["mean_word_len"] >= 5.6
        ):
            violations.append(
                Violation(
                    code="ROBOTIC_REGISTER",
                    severity="medium",
                    penalty=12,
                    message="Over-formal Latinate or passive register undermines authentic voice.",
                    evidence=", ".join(poly_words[:4]) if poly_words else ", ".join(passive_hits[:2]),
                )
            )

    if activities and cand_content:
        for act in activities:
            overlap = sorted(cand_content & content_tokens(act))
            if len(overlap) >= 5 and len(overlap) / len(cand_content) >= 0.30:
                violations.append(
                    Violation(
                        code="ACTIVITY_DUPLICATE",
                        severity="high",
                        penalty=18,
                        message="Short supplement repeats Activities List entry instead of adding new depth.",
                        evidence=", ".join(overlap[:5]),
                    )
                )
                break

    # Check ending sentence(s) — allow specific school forward-vectors, kill generic fluff
    closer = sentences[-1] if sentences else clean_text
    for code, severity, penalty, pattern, msg in (
        ("ENDING_SUMMARY_CLICHE", "kill", 40, ENDING_SUMMARY_RE, "Summary wrap-up wastes final words of a short supplement."),
        ("ENDING_VALUES_LIST", "high", 22, ENDING_VALUES_LIST_RE, "Three-item values list reads like a rubric checklist."),
        ("ENDING_SWAPPABLE_FLUFF", "high", 20, ENDING_SWAPPABLE_RE, "Swappable world-impact fluff in final sentence."),
        ("ENDING_QUOTE_MICDROP", "kill", 40, ENDING_QUOTE_RE, "Quote mic-drop hides your own voice."),
    ):
        m = pattern.search(closer)
        if m:
            violations.append(Violation(code=code, severity=severity, penalty=penalty, message=msg, evidence=m.group(0)))

    violations.extend(_check_fact_lock(clean_text, facts, synthetic=synthetic))
    violations.extend(_check_voice_drift(clean_text, voice_sample))

    concrete_anchors = count_concrete_anchors(clean_text, sentences)
    lower_words = [w.lower() for w in words]
    abstract_hits = sum(1 for w in lower_words if w in ABSTRACT_BUZZWORDS)

    return _finalize_result(
        cand_id=cand_id,
        mechanic=mechanic,
        clean_text=clean_text,
        word_count=word_count,
        sentence_count=sentence_count,
        concrete_anchors=concrete_anchors,
        abstract_hits=abstract_hits,
        violations=violations,
    )


def audit_draft(
    draft_id: str,
    text: str,
    audience: str = "undergrad_admissions",
    facts: list[str] | None = None,
    voice_sample: str | None = None,
    activities: list[str] | None = None,
    min_words: int | None = None,
    max_words: int | None = None,
    synthetic: bool = False,
) -> dict[str, object]:
    """Run full-draft X-Ray: opening, runway, concreteness curve, reflection ratio, body & ending."""
    clean_draft = text.strip()
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", clean_draft) if p.strip()]
    if not paragraphs:
        raise ValueError("Draft text is empty.")

    all_words = tokenize_words(clean_draft)
    total_words = len(all_words)
    all_sentences = split_sentences(clean_draft)

    # Opening extraction (first 2-3 sentences of P1 up to ~65 words)
    p1_sents = split_sentences(paragraphs[0])
    if len(p1_sents) >= 2:
        cand_open = " ".join(p1_sents[:2])
        if len(tokenize_words(cand_open)) < 22 and len(p1_sents) >= 3:
            cand_open = " ".join(p1_sents[:3])
        opening_text = cand_open
        opening_used = 2 if cand_open == " ".join(p1_sents[:2]) else 3
    else:
        opening_text = paragraphs[0]
        opening_used = len(p1_sents) or 1

    rest_p1 = " ".join(p1_sents[opening_used:])
    runway_sents = split_sentences(rest_p1)
    if not runway_sents and len(paragraphs) >= 2:
        runway_sents = split_sentences(paragraphs[1])[:4]
    runway_text = " ".join(runway_sents)
    rest_context = "\n".join([runway_text] + paragraphs[1:])

    opening_res = lint_candidate(
        cand_id=f"{draft_id}_opening",
        text=opening_text,
        audience=audience,
        mechanic="opening",
        facts=facts,
        voice_sample=voice_sample,
        activities=activities,
        context_text=rest_context,
        synthetic=synthetic,
    )

    ending_res = (
        lint_ending(
            cand_id=f"{draft_id}_ending",
            text=paragraphs[-1],
            audience=audience,
            mechanic="ending",
            facts=facts,
            voice_sample=voice_sample,
            synthetic=synthetic,
        )
        if len(paragraphs) >= 2
        else None
    )

    # Per-paragraph Brysbaert-calibrated concreteness curve
    para_conc: list[dict[str, object]] = []
    for idx, para in enumerate(paragraphs, start=1):
        para_conc.append(
            {
                "paragraph": idx,
                "words": len(tokenize_words(para)),
                "concreteness": score_concreteness(para),
            }
        )
    avg_concreteness = round(
        sum(float(p["concreteness"]) for p in para_conc) / len(para_conc),
        2,
    )

    # Reflection vs Plot Balance (content-based, not single trigger words)
    reflective_sents = [s for s in all_sentences if is_reflective_sentence(s)]
    reflection_ratio = round(len(reflective_sents) / max(len(all_sentences), 1), 2)
    half_idx = max(1, len(all_sentences) // 2)
    second_half = all_sentences[half_idx:]
    second_half_refl = [s for s in second_half if is_reflective_sentence(s)]
    second_half_ratio = round(len(second_half_refl) / max(len(second_half), 1), 2)

    draft_flags: list[Violation] = []

    if runway_text:
        rw = RUNWAY_OVEREXPLAIN_RE.search(runway_text)
        if rw:
            draft_flags.append(
                Violation(
                    code="RUNWAY_OVEREXPLAIN",
                    severity="medium",
                    penalty=10,
                    message="Runway (Sentences 4-8) over-explains the opening hook instead of widening into action.",
                    evidence=rw.group(0),
                )
            )

    if avg_concreteness < 2.75 or sum(1 for p in para_conc if float(p["concreteness"]) < 2.5) >= 2:
        draft_flags.append(
            Violation(
                code="ABSTRACT_FOG",
                severity="medium",
                penalty=10,
                message=f"Essay stays abstract (mean concreteness {avg_concreteness:.2f}/5.0); anchor scenes with physical objects/numbers.",
            )
        )

    eff_max = max_words if max_words is not None else (650 if audience == "undergrad_admissions" else None)
    eff_min = (
        min_words
        if min_words is not None
        else (400 if (audience == "undergrad_admissions" and total_words >= 250) else None)
    )
    if eff_max is not None and total_words > eff_max:
        draft_flags.append(
            Violation(
                code="ESSAY_OVER_WORD_LIMIT",
                severity="kill",
                penalty=35,
                message=f"Draft exceeds word limit ({total_words} words > {eff_max} max).",
            )
        )
    elif eff_min is not None and total_words < eff_min:
        draft_flags.append(
            Violation(
                code="ESSAY_UNDER_WORD_TARGET",
                severity="medium",
                penalty=12,
                message=f"Draft is under target length ({total_words} words < {eff_min} min).",
            )
        )

    if total_words >= 250 and audience in ("undergrad_admissions", "fellowship"):
        if reflection_ratio < 0.18:
            draft_flags.append(
                Violation(
                    code="LOW_REFLECTION_PLOT_HEAVY",
                    severity="high",
                    penalty=28,
                    message=f"Plot-heavy draft ({reflection_ratio:.0%} reflective sentences < 18% floor); reserve ~30-45% for internal shift.",
                )
            )
        elif reflection_ratio < 0.28:
            draft_flags.append(
                Violation(
                    code="LOW_REFLECTION_PLOT_HEAVY",
                    severity="high",
                    penalty=18,
                    message=f"Low reflection ratio ({reflection_ratio:.0%} reflective sentences < 28% target); deepen internal shift.",
                )
            )
        if second_half_ratio < 0.30:
            draft_flags.append(
                Violation(
                    code="FLAT_SECOND_HALF_REFLECTION",
                    severity="medium",
                    penalty=14,
                    message=f"Second-half reflection is flat ({second_half_ratio:.0%} < 30%); shift should intensify after midpoint.",
                )
            )

    # Body paragraph scan (Stage 6 progression, clichés, AI tells, activity duplication)
    body_paragraphs = paragraphs[1:-1] if len(paragraphs) >= 3 else paragraphs[1:]
    if len(body_paragraphs) >= 2 and audience in ("undergrad_admissions", "fellowship"):
        if not any(
            is_reflective_sentence(s)
            for bp in body_paragraphs
            for s in split_sentences(bp)
        ):
            draft_flags.append(
                Violation(
                    code="BODY_MISSING_SHIFT",
                    severity="high",
                    penalty=20,
                    message="Body paragraphs contain no reflection/shift marker; add an explicit blind-spot break.",
                )
            )
        body_conc = sum(score_concreteness(bp) for bp in body_paragraphs) / len(body_paragraphs)
        if body_conc < 2.85:
            draft_flags.append(
                Violation(
                    code="BODY_LOW_CONCRETENESS",
                    severity="medium",
                    penalty=12,
                    message=f"Body paragraphs average low concreteness ({body_conc:.2f}/5.0 < 2.85); ground middle beats in concrete detail.",
                )
            )
    for offset, b_para in enumerate(body_paragraphs, start=2):
        for code, severity, penalty, pattern, msg in CLICHE_PATTERNS:
            m = re.search(pattern, b_para, flags=re.IGNORECASE)
            if m:
                draft_flags.append(
                    Violation(code=code, severity=severity, penalty=penalty, message=f"Paragraph {offset}: {msg}", evidence=m.group(0))
                )
        for v in _check_ai_tells(b_para, len(tokenize_words(b_para))):
            draft_flags.append(
                Violation(code=v.code, severity=v.severity, penalty=v.penalty, message=f"Paragraph {offset}: {v.message}", evidence=v.evidence)
            )
        if activities:
            b_toks = content_tokens(b_para)
            for act in activities:
                overlap = sorted(b_toks & content_tokens(act))
                if b_toks and len(overlap) >= 5 and len(overlap) / len(b_toks) >= 0.40:
                    draft_flags.append(
                        Violation(
                            code="ACTIVITY_DUPLICATE",
                            severity="high",
                            penalty=18,
                            message=f"Paragraph {offset} duplicates an Activities List entry.",
                            evidence=", ".join(overlap[:5]),
                        )
                    )
                    break

    # Deduplicate draft_flags by (code, evidence) while computing score
    total_penalty = sum(v.penalty for v in opening_res.violations)
    if ending_res:
        total_penalty += sum(v.penalty for v in ending_res.violations)
    total_penalty += sum(v.penalty for v in draft_flags)

    score = max(0, 100 - total_penalty)
    has_kill = (
        opening_res.status == "KILL"
        or (ending_res is not None and ending_res.status == "KILL")
        or any(v.severity == "kill" for v in draft_flags)
    )
    if has_kill or score < 50:
        status = "KILL"
    elif score >= 80:
        status = "PASS"
    else:
        status = "REVISE"

    return {
        "id": draft_id,
        "audience": audience,
        "status": status,
        "score": score,
        "word_count": total_words,
        "paragraph_count": len(paragraphs),
        "avg_concreteness": avg_concreteness,
        "concreteness_curve": para_conc,
        "reflection_ratio": reflection_ratio,
        "second_half_reflection_ratio": second_half_ratio,
        "opening": asdict(opening_res),
        "ending": asdict(ending_res) if ending_res else None,
        "draft_flags": [asdict(v) for v in draft_flags],
    }


def format_audit_markdown(audit: dict[str, object]) -> str:
    """Format Full-Draft X-Ray report cleanly for terminal/chat display."""
    lines = [
        f"## Accroche Full-Draft X-Ray (`audience={audit['audience']}`)",
        "",
        f"**Verdict:** **{audit['status']}** ({audit['score']}/100) | "
        f"**Words:** {audit['word_count']} ({audit['paragraph_count']} paragraphs) | "
        f"**Mean Concreteness:** {audit['avg_concreteness']}/5.0 | "
        f"**Reflection Ratio:** {float(audit['reflection_ratio']):.0%} "
        f"(2nd half: {float(audit['second_half_reflection_ratio']):.0%})",
        "",
        "### Paragraph Concreteness Curve (Brysbaert 1.0–5.0 Scale)",
        "| Paragraph | Words | Concreteness | Visual |",
        "| :---: | :---: | :---: | :--- |",
    ]
    for p in audit["concreteness_curve"]:  # type: ignore[union-attr]
        score_val = float(p["concreteness"])
        bars = "#" * max(1, min(10, round(score_val * 2)))
        lines.append(f"| P{p['paragraph']} | {p['words']} | {score_val:.2f} | `{bars:<10}` |")

    op = audit["opening"]  # type: ignore[index]
    lines.extend([
        "",
        f"### Opening Hook — {op['status']} ({op['score']}/100)",
        f"> {op['text']}",
    ])
    if op["violations"]:
        for v in op["violations"]:
            ev = f" (`{v['evidence']}`)" if v["evidence"] else ""
            lines.append(f"- **[{v['severity'].upper()}] {v['code']}** (-{v['penalty']}): {v['message']}{ev}")
    else:
        lines.append("- Clean opening.")

    end = audit["ending"]
    if isinstance(end, dict):
        lines.extend([
            "",
            f"### Closing Kicker — {end['status']} ({end['score']}/100)",
            f"> {end['text']}",
        ])
        if end["violations"]:
            for v in end["violations"]:
                ev = f" (`{v['evidence']}`)" if v["evidence"] else ""
                lines.append(f"- **[{v['severity'].upper()}] {v['code']}** (-{v['penalty']}): {v['message']}{ev}")
        else:
            lines.append("- Clean closing.")

    flags = audit["draft_flags"]  # type: ignore[index]
    lines.append("")
    lines.append("### Body, Runway & Reflection Flags")
    if flags:
        for v in flags:
            ev = f" (`{v['evidence']}`)" if v["evidence"] else ""
            lines.append(f"- **[{v['severity'].upper()}] {v['code']}** (-{v['penalty']}): {v['message']}{ev}")
    else:
        lines.append("- Clean runway, concreteness balance, and body flow.")
    return "\n".join(lines)


def lint_ending(
    cand_id: str,
    text: str,
    audience: str = "faculty_sop",
    mechanic: str = "unspecified",
    facts: list[str] | None = None,
    voice_sample: str | None = None,
    synthetic: bool = False,
) -> LintResult:
    """Run Stage-5 Peak-End Kicker & anti-cliché closing checks."""
    clean_text = text.strip()
    sentences = split_sentences(clean_text)
    words = tokenize_words(clean_text)
    word_count = len(words)
    sentence_count = len(sentences)
    violations: list[Violation] = []

    if word_count < 8 or word_count > 130:
        violations.append(
            Violation(
                code="ENDING_LENGTH_BUDGET",
                severity="medium",
                penalty=12,
                message=f"Closing paragraph outside target length ({word_count} words; target 15-110 words).",
            )
        )

    for code, severity, penalty, pattern, msg in (
        ("ENDING_SUMMARY_CLICHE", "kill", 40, ENDING_SUMMARY_RE, "Book-report summary transition deflates the Peak-End impression."),
        ("ENDING_VALUES_LIST", "high", 22, ENDING_VALUES_LIST_RE, "Three-item abstract values shopping list reads like a rubric checklist."),
        ("ENDING_SWAPPABLE_FLUFF", "high", 20, ENDING_SWAPPABLE_RE, "Swappable grandiose ending could apply to any applicant or school."),
        ("ENDING_QUOTE_MICDROP", "kill", 40, ENDING_QUOTE_RE, "Famous-quote mic-drop hides the applicant's own voice."),
    ):
        m = pattern.search(clean_text)
        if m:
            violations.append(
                Violation(
                    code=code,
                    severity=severity,
                    penalty=penalty,
                    message=msg,
                    evidence=m.group(0),
                )
            )

    if audience == "undergrad_admissions":
        cp = ENDING_COLLEGE_PITCH_RE.search(clean_text)
        if cp:
            violations.append(
                Violation(
                    code="ENDING_COLLEGE_PITCH",
                    severity="kill",
                    penalty=40,
                    message="Personal statement should never end with a 'Why Us' college sales pitch.",
                    evidence=cp.group(0),
                )
            )
    elif audience == "faculty_sop":
        cf = ENDING_COURTESY_RE.search(clean_text)
        if cf:
            violations.append(
                Violation(
                    code="ENDING_COURTESY_FILLER",
                    severity="kill",
                    penalty=40,
                    message="Polite thank-you filler wastes the SOP's highest-value closing real estate.",
                    evidence=cf.group(0),
                )
            )
    elif audience == "pitch_cold":
        vcta = VAGUE_PITCH_CTA_RE.search(clean_text)
        if vcta:
            violations.append(
                Violation(
                    code="VAGUE_PITCH_CTA",
                    severity="medium",
                    penalty=12,
                    message="Vague coffee/chat ask; replace with a concrete, low-friction next step.",
                    evidence=vcta.group(0),
                )
            )

    hedges = HEDGE_DILUTION_RE.findall(clean_text)
    if hedges:
        unique_hedges = ", ".join(dict.fromkeys(h.lower() for h in hedges))
        violations.append(
            Violation(
                code="HEDGE_DILUTION",
                severity="medium",
                penalty=10,
                message="Defensive hedging weakens closing resonance.",
                evidence=unique_hedges,
            )
        )

    violations.extend(_check_ai_tells(clean_text, word_count))
    violations.extend(_check_fact_lock(clean_text, facts, synthetic=synthetic))
    violations.extend(_check_voice_drift(clean_text, voice_sample))

    concrete_anchors = count_concrete_anchors(clean_text, sentences)
    lower_words = [w.lower() for w in words]
    abstract_hits = sum(1 for w in lower_words if w in ABSTRACT_BUZZWORDS)

    return _finalize_result(
        cand_id=cand_id,
        mechanic=mechanic,
        clean_text=clean_text,
        word_count=word_count,
        sentence_count=sentence_count,
        concrete_anchors=concrete_anchors,
        abstract_hits=abstract_hits,
        violations=violations,
    )


def load_facts_with_meta(path: Path) -> tuple[list[str], bool]:
    """Load Verified Fact Bank plus optional synthetic flag."""
    raw = path.read_text(encoding="utf-8").strip()
    if not raw:
        return [], False
    if path.suffix.lower() == ".json" or raw.startswith(("[", "{")):
        data = json.loads(raw)
        if isinstance(data, list):
            return [str(item).strip() for item in data if str(item).strip()], False
        if isinstance(data, dict) and isinstance(data.get("facts"), list):
            facts_list = [str(item).strip() for item in data["facts"] if str(item).strip()]
            return facts_list, bool(data.get("synthetic", False))
        raise ValueError('Facts JSON must be a list of strings or {"synthetic": bool, "facts": [...]}.')
    return [line.strip() for line in raw.splitlines() if line.strip()], False


def load_facts(path: Path) -> list[str]:
    facts, _ = load_facts_with_meta(path)
    return facts


def load_candidates(
    candidates_arg: str | None,
    inline_texts: Iterable[str],
) -> list[dict[str, str]]:
    items: list[dict[str, str]] = []
    if candidates_arg:
        raw = sys.stdin.read() if candidates_arg == "-" else Path(candidates_arg).read_text(encoding="utf-8")
        data = json.loads(raw)
        if not isinstance(data, list):
            raise ValueError("Candidates JSON must be a list.")
        for idx, entry in enumerate(data, start=1):
            if isinstance(entry, str):
                items.append({"id": f"cand_{idx}", "mechanic": "unspecified", "text": entry})
            elif isinstance(entry, dict):
                ctx_parts = [
                    str(entry.get(k) or "").strip()
                    for k in ("bridge_sentence", "ending_text", "outline")
                    if entry.get(k)
                ]
                items.append(
                    {
                        "id": str(entry.get("id") or f"cand_{idx}"),
                        "mechanic": str(entry.get("mechanic") or "unspecified"),
                        "text": str(entry.get("text") or ""),
                        "context_text": " ".join(ctx_parts),
                    }
                )
            else:
                raise ValueError(f"Unsupported candidate entry at index {idx - 1}.")
    for idx, text in enumerate(inline_texts, start=len(items) + 1):
        items.append({"id": f"cand_{idx}", "mechanic": "inline", "text": text, "context_text": ""})
    if not items:
        raise ValueError("No candidates provided. Use --candidates or --text.")
    return items


def sort_results(results: list[LintResult]) -> list[LintResult]:
    rank = {"PASS": 0, "REVISE": 1, "KILL": 2}
    return sorted(results, key=lambda r: (rank[r.status], -r.score, r.id))


def build_lint_receipt(
    results: list[LintResult],
    audience: str,
    mode: str,
    facts_label: str = "none",
) -> str:
    n_pass = sum(1 for r in results if r.status == "PASS")
    n_revise = sum(1 for r in results if r.status == "REVISE")
    n_kill = sum(1 for r in results if r.status == "KILL")
    top_str = ", ".join(f"{r.id}({r.score})" for r in results[:3]) if results else "none"
    return (
        f"RECEIPT: hook_lint.py | mode={mode} | audience={audience} | "
        f"facts={facts_label} | total={len(results)} | "
        f"pass={n_pass} revise={n_revise} kill={n_kill} | top={top_str}"
    )


def build_audit_receipt(
    audits: list[dict[str, object]],
    audience: str,
    facts_label: str = "none",
) -> str:
    n_pass = sum(1 for a in audits if a["status"] == "PASS")
    n_revise = sum(1 for a in audits if a["status"] == "REVISE")
    n_kill = sum(1 for a in audits if a["status"] == "KILL")
    scores_str = (
        ", ".join(f"{a['id']}:{a['score']}({a['status']})" for a in audits) if audits else "none"
    )
    return (
        f"RECEIPT: hook_lint.py | mode=audit | audience={audience} | "
        f"facts={facts_label} | drafts={len(audits)} | "
        f"pass={n_pass} revise={n_revise} kill={n_kill} | scores={scores_str}"
    )


def format_markdown(
    results: list[LintResult],
    audience: str,
    mode: str = "hook",
    facts_label: str = "none",
) -> str:
    stage_labels = {
        "hook": "Stage 3 Hook Lint Report",
        "ending": "Stage 5 Ending Kicker Lint Report",
        "short": "Short-Form Supplemental Lint Report",
    }
    stage_label = stage_labels.get(mode, "Stage 3 Hook Lint Report")
    lines = [
        f"## Accroche {stage_label} (`audience={audience}`)",
        "",
        "| ID | Mechanic | Status | Score | Words | Sentences | Concrete Anchors | Flags |",
        "| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :--- |",
    ]
    for r in results:
        flags = ", ".join(v.code for v in r.violations) if r.violations else "NONE"
        lines.append(
            f"| {r.id} | {r.mechanic} | **{r.status}** | {r.score} | "
            f"{r.word_count} | {r.sentence_count} | {r.concrete_anchors} | {flags} |"
        )
    lines.append("")
    for r in results:
        lines.append(f"### {r.id} — {r.status} ({r.score}/100)")
        lines.append(f"> {r.text}")
        if r.violations:
            for v in r.violations:
                ev = f" (`{v.evidence}`)" if v.evidence else ""
                lines.append(f"- **[{v.severity.upper()}] {v.code}** (-{v.penalty}): {v.message}{ev}")
        else:
            lines.append("- Clean pass: zero cliché, AI-tell, Swap-Test, or Fact-Lock violations.")
        lines.append("")
    lines.append(build_lint_receipt(results, audience, mode, facts_label))
    return "\n".join(lines)


def _normalize_read_file_names(raw_entries: list[str]) -> set[str]:
    names: set[str] = set()
    for entry in raw_entries:
        for part in entry.split(","):
            cleaned = part.strip()
            if cleaned:
                names.add(Path(cleaned).name)
    return names


def required_reference_files(audience: str, target: str | None = None) -> list[str]:
    files = [
        "attention_science.md",
        "stage1_research_and_corpus.md",
        "exemplar_bank.md",
        "stage2_divergence_engine.md",
        "stage4_adversarial_panel.md",
        "stage5_runway_and_endings.md",
    ]
    if audience == "undergrad_admissions":
        files.append("common_app_guide.md")
    elif audience in ("pitch_cold", "general"):
        files.append("pitch_and_editorial_guide.md")
    elif audience in ("short_video", "social_thread", "speech_keynote", "marketing_copy", "creative_fiction"):
        files.append("universal_hook_styles.md")
    if target:
        files.append("university_profiles.md")
    return files


def run_preflight(
    audience: str,
    read_files: list[str],
    target: str | None = None,
    research_brief_path: Path | None = None,
    facts: list[str] | None = None,
    facts_label: str = "none",
    refs_dir: Path | None = None,
) -> dict[str, object]:
    """Executable Stage-1->Stage-2 gate verifying required reads, Target Brief, and Fact Bank."""
    if refs_dir is None:
        refs_dir = Path(__file__).resolve().parent.parent / "references"
    req_files = required_reference_files(audience, target)
    declared = _normalize_read_file_names(read_files)
    errors: list[str] = []

    for fname in req_files:
        fpath = refs_dir / fname
        if not fpath.exists():
            errors.append(f"Missing reference file on disk: {fname}")
        elif fname not in declared:
            errors.append(f"Required reference not declared in --read-files: {fname}")

    target_clean = (target or "").strip()
    if target_clean:
        if research_brief_path is None or not research_brief_path.exists():
            errors.append("Target specified (--target) without an existing --research-brief file.")
        else:
            brief_text = research_brief_path.read_text(encoding="utf-8").lower()
            for header in (
                "target & mode",
                "institutional ethos",
                "opening & ending calibration",
                "school-specific trap",
            ):
                if header not in brief_text:
                    errors.append(f"Target Style Brief missing required line: '{header}'.")

    if facts is not None and len(facts) < 2:
        errors.append(f"Fact Bank too thin ({len(facts)} fact(s)); require at least 2 facts.")

    status = "PASS" if not errors else "FAIL"
    present_count = sum(1 for f in req_files if f in declared and (refs_dir / f).exists())
    receipt = (
        f"RECEIPT: hook_lint.py | mode=preflight | audience={audience} | "
        f"target={target_clean or 'none'} | facts={facts_label} | "
        f"files={present_count}/{len(req_files)} | status={status}"
    )
    return {
        "mode": "preflight",
        "audience": audience,
        "target": target_clean or None,
        "facts_label": facts_label,
        "required_files": req_files,
        "read_files": sorted(declared),
        "status": status,
        "errors": errors,
        "receipt": receipt,
    }


def format_preflight_markdown(res: dict[str, object]) -> str:
    lines = [
        f"## Accroche Preflight Gate (`audience={res['audience']}`)",
        "",
        f"**Status:** **{res['status']}** | **Target:** `{res['target'] or 'none'}` | "
        f"**Required Refs:** {len(res['required_files'])}",  # type: ignore[arg-type]
        "",
    ]
    errs = res["errors"]  # type: ignore[index]
    if errs:
        lines.append("### Blocking Issues")
        for err in errs:
            lines.append(f"- **FAIL:** {err}")
    else:
        lines.append("All required references, Target Style Brief, and Fact Bank checks passed.")
    lines.extend(["", str(res["receipt"])])
    return "\n".join(lines)


def validate_panel(
    panel_path: Path,
    audience: str,
    candidates: list[dict[str, str]] | None = None,
    target: str | None = None,
) -> dict[str, object]:
    """Validate Stage-4 Adversarial Reader Panel scoring table to block rubber-stamping."""
    raw = json.loads(panel_path.read_text(encoding="utf-8"))
    if isinstance(raw, dict) and isinstance(raw.get("entries"), list):
        entries_raw = raw["entries"]
    elif isinstance(raw, list):
        entries_raw = raw
    else:
        raise ValueError('Panel JSON must be a list or {"entries": [...]}.')

    errors: list[str] = []
    parsed: list[dict[str, object]] = []
    seen_ids: set[str] = set()
    target_clean = (target or "").strip()

    for idx, entry in enumerate(entries_raw, start=1):
        if not isinstance(entry, dict):
            errors.append(f"Panel entry #{idx} must be a JSON object.")
            continue
        cid = str(entry.get("id") or "").strip()
        if not cid:
            errors.append(f"Panel entry #{idx} missing 'id'.")
            continue
        if cid in seen_ids:
            errors.append(f"Duplicate panel entry id: '{cid}'.")
            continue
        seen_ids.add(cid)

        scores: dict[str, int] = {}
        bad_score = False
        for ck in ("critic_1", "critic_2", "critic_3"):
            val = entry.get(ck)
            if isinstance(val, bool) or not isinstance(val, int) or not (1 <= val <= 10):
                errors.append(f"Entry '{cid}' has invalid {ck} score ({val!r}); expected int 1-10.")
                bad_score = True
            else:
                scores[ck] = val
        total = sum(scores.values()) if not bad_score else 0

        verdict = str(entry.get("verdict") or "").strip().upper()
        if verdict not in ("TOP", "CUT"):
            errors.append(f"Entry '{cid}' invalid verdict ({verdict!r}); expected TOP or CUT.")

        reason = str(entry.get("reason") or "").strip()
        if not reason:
            errors.append(f"Entry '{cid}' missing non-empty 'reason'.")

        roommate_test = str(entry.get("roommate_test") or "").strip().upper()
        committee_pitch = str(entry.get("committee_pitch") or "").strip()
        institutional_fit = str(entry.get("institutional_fit") or "").strip()

        if verdict == "TOP":
            if audience == "undergrad_admissions":
                if roommate_test not in ("PASS", "FAIL"):
                    errors.append(f"TOP entry '{cid}' requires roommate_test ('PASS'|'FAIL').")
                if not committee_pitch:
                    errors.append(f"TOP entry '{cid}' requires non-empty committee_pitch.")
                elif len(tokenize_words(committee_pitch)) > 25:
                    errors.append(
                        f"TOP entry '{cid}' committee_pitch exceeds 25 words ({len(tokenize_words(committee_pitch))})."
                    )
            if target_clean and not institutional_fit:
                errors.append(f"TOP entry '{cid}' requires non-empty institutional_fit for target '{target_clean}'.")

        parsed.append(
            {
                "id": cid,
                "critic_1": scores.get("critic_1", 0),
                "critic_2": scores.get("critic_2", 0),
                "critic_3": scores.get("critic_3", 0),
                "total": total,
                "verdict": verdict,
                "reason": reason,
                "roommate_test": roommate_test or None,
                "committee_pitch": committee_pitch or None,
                "institutional_fit": institutional_fit or None,
            }
        )

    if candidates:
        cand_ids = {c["id"] for c in candidates}
        missing_ids = sorted(cand_ids - seen_ids)
        if missing_ids:
            errors.append(f"Panel missing candidate(s): {', '.join(missing_ids)}.")

    top_entries = [e for e in parsed if e["verdict"] == "TOP"]
    cut_entries = [e for e in parsed if e["verdict"] == "CUT"]
    if not (1 <= len(top_entries) <= 3):
        errors.append(f"Panel must select 1-3 TOP entries (found {len(top_entries)}).")
    if len(parsed) >= 4:
        if len(cut_entries) < 1:
            errors.append("Panel with >=4 candidates must mark at least 1 entry as CUT.")
        distinct_totals = {int(e["total"]) for e in parsed}
        if len(distinct_totals) < 2:
            errors.append("PANEL_FLAT_SCORES: all candidates received identical total scores.")

    parsed.sort(key=lambda e: (0 if e["verdict"] == "TOP" else 1, -int(e["total"]), str(e["id"])))
    status = "PASS" if not errors else "FAIL"
    receipt = (
        f"RECEIPT: hook_lint.py | mode=panel | audience={audience} | "
        f"reviewed={len(parsed)} | top={len(top_entries)} | cut={len(cut_entries)} | status={status}"
    )
    return {
        "mode": "panel",
        "audience": audience,
        "target": target_clean or None,
        "entries": parsed,
        "top_count": len(top_entries),
        "cut_count": len(cut_entries),
        "status": status,
        "errors": errors,
        "receipt": receipt,
    }


def format_panel_markdown(res: dict[str, object]) -> str:
    lines = [
        f"## Accroche Stage 4 Panel Gate (`audience={res['audience']}`)",
        "",
        f"**Status:** **{res['status']}** | **Reviewed:** {len(res['entries'])} | "  # type: ignore[arg-type]
        f"**TOP:** {res['top_count']} | **CUT:** {res['cut_count']}",
        "",
        "| ID | C1 | C2 | C3 | Total | Verdict | Reason |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :--- |",
    ]
    for e in res["entries"]:  # type: ignore[union-attr]
        lines.append(
            f"| {e['id']} | {e['critic_1']} | {e['critic_2']} | {e['critic_3']} | "
            f"{e['total']}/30 | **{e['verdict']}** | {e['reason']} |"
        )
    errs = res["errors"]  # type: ignore[index]
    if errs:
        lines.extend(["", "### Blocking Issues"])
        for err in errs:
            lines.append(f"- **FAIL:** {err}")
    lines.extend(["", str(res["receipt"])])
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Deterministic Stage-3 Zero-Slop & Fact-Lock linter for opening hooks."
    )
    parser.add_argument(
        "--candidates",
        help="Path to JSON file of candidate hooks (or '-' for stdin).",
    )
    parser.add_argument(
        "--text",
        action="append",
        default=[],
        help="Inline hook text to lint (can be passed multiple times).",
    )
    parser.add_argument(
        "--facts",
        help="Optional path to Verified Fact Bank (.json list, {\"synthetic\": bool, \"facts\": [...]}, or .txt).",
    )
    parser.add_argument(
        "--synthetic",
        action="store_true",
        help='Mark Fact Bank as synthetic/user-requested demo facts (also auto-detected from {"synthetic": true, "facts": [...]}).',
    )
    parser.add_argument(
        "--activities",
        help="Optional path to Common App Activities List or CV bullets (.json list or .txt) for deduplication.",
    )
    parser.add_argument(
        "--voice-sample",
        help="Optional path to unedited applicant writing sample (.txt).",
    )
    parser.add_argument(
        "--voice-text",
        help="Optional inline unedited applicant writing sample.",
    )
    parser.add_argument(
        "--audience",
        choices=AUDIENCES,
        default="faculty_sop",
        help="Target reader mode (default: faculty_sop).",
    )
    parser.add_argument(
        "--draft",
        help="Path to full essay draft (.txt/.md, or '-' for stdin) for --mode audit.",
    )
    parser.add_argument(
        "--mode",
        choices=("hook", "ending", "short", "audit", "preflight", "panel"),
        default="hook",
        help="Lint mode: hook (default), ending, short, audit, preflight, or panel.",
    )
    parser.add_argument(
        "--read-files",
        action="append",
        default=[],
        help="Reference filename(s) read in Stage 1 (repeatable or comma-separated) for --mode preflight.",
    )
    parser.add_argument(
        "--target",
        help="Named target school/lab/org for --mode preflight and --mode panel.",
    )
    parser.add_argument(
        "--research-brief",
        help="Path to 4-Line Target Style Brief file (.md/.txt) for --mode preflight.",
    )
    parser.add_argument(
        "--panel",
        help="Path to Stage 4 panel scoring JSON file for --mode panel.",
    )
    parser.add_argument(
        "--min-words",
        type=int,
        default=None,
        help="Minimum word count (default: 75 in short mode; 400 in undergrad_admissions audit mode when >=250w).",
    )
    parser.add_argument(
        "--max-words",
        type=int,
        default=None,
        help="Maximum word count (default: 250 in short mode; 650 in undergrad_admissions audit mode).",
    )
    parser.add_argument(
        "--format",
        choices=("markdown", "json"),
        default="markdown",
        help="Output format (default: markdown).",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Exit with code 1 if zero candidates achieve PASS.",
    )

    args = parser.parse_args(argv)
    if args.facts:
        facts, facts_synthetic = load_facts_with_meta(Path(args.facts))
    else:
        facts, facts_synthetic = None, False
    is_synthetic = bool(args.synthetic or facts_synthetic)
    if facts is None:
        facts_label = "none"
    elif is_synthetic:
        facts_label = f"synthetic({len(facts)})"
    else:
        facts_label = f"real({len(facts)})"
    activities = load_facts(Path(args.activities)) if args.activities else None

    voice_sample = args.voice_text
    if args.voice_sample:
        voice_sample = Path(args.voice_sample).read_text(encoding="utf-8")

    if args.mode == "preflight":
        brief_path = Path(args.research_brief) if args.research_brief else None
        pf_res = run_preflight(
            audience=args.audience,
            read_files=args.read_files,
            target=args.target,
            research_brief_path=brief_path,
            facts=facts,
            facts_label=facts_label,
        )
        if args.format == "json":
            pf_res["synthetic"] = is_synthetic
            print(json.dumps(pf_res, indent=2))
        else:
            print(format_preflight_markdown(pf_res))
        return 0 if pf_res["status"] == "PASS" else 1

    if args.mode == "panel":
        if not args.panel:
            raise SystemExit("Error: --panel <panel.json> is required for --mode panel.")
        cands = load_candidates(args.candidates, args.text) if (args.candidates or args.text) else None
        panel_res = validate_panel(
            panel_path=Path(args.panel),
            audience=args.audience,
            candidates=cands,
            target=args.target,
        )
        if args.format == "json":
            print(json.dumps(panel_res, indent=2))
        else:
            print(format_panel_markdown(panel_res))
        return 0 if panel_res["status"] == "PASS" else 1

    if args.mode == "audit":
        if args.draft:
            draft_raw = sys.stdin.read() if args.draft == "-" else Path(args.draft).read_text(encoding="utf-8")
            drafts = [{"id": "draft_1", "text": draft_raw}]
        else:
            drafts = load_candidates(args.candidates, args.text)
        audits = [
            audit_draft(
                draft_id=d["id"],
                text=d["text"],
                audience=args.audience,
                facts=facts,
                voice_sample=voice_sample,
                activities=activities,
                min_words=args.min_words,
                max_words=args.max_words,
                synthetic=is_synthetic,
            )
            for d in drafts
        ]
        receipt = build_audit_receipt(audits, args.audience, facts_label)
        if args.format == "json":
            print(
                json.dumps(
                    {
                        "audience": args.audience,
                        "mode": "audit",
                        "synthetic": is_synthetic,
                        "receipt": receipt,
                        "audits": audits,
                    },
                    indent=2,
                )
            )
        else:
            print("\n\n---\n\n".join(format_audit_markdown(a) for a in audits) + f"\n\n{receipt}")
        if args.strict and not any(a["status"] == "PASS" for a in audits):
            return 1
        return 0

    candidates = load_candidates(args.candidates, args.text)

    if args.mode == "ending":
        results = [
            lint_ending(
                cand_id=c["id"],
                text=c["text"],
                audience=args.audience,
                mechanic=c["mechanic"],
                facts=facts,
                voice_sample=voice_sample,
                synthetic=is_synthetic,
            )
            for c in candidates
        ]
    elif args.mode == "short":
        results = [
            lint_short(
                cand_id=c["id"],
                text=c["text"],
                audience=args.audience,
                mechanic=c["mechanic"],
                facts=facts,
                voice_sample=voice_sample,
                activities=activities,
                min_words=args.min_words if args.min_words is not None else 75,
                max_words=args.max_words if args.max_words is not None else 250,
                synthetic=is_synthetic,
            )
            for c in candidates
        ]
    else:
        results = [
            lint_candidate(
                cand_id=c["id"],
                text=c["text"],
                audience=args.audience,
                mechanic=c["mechanic"],
                facts=facts,
                voice_sample=voice_sample,
                activities=activities,
                context_text=c.get("context_text", ""),
                synthetic=is_synthetic,
            )
            for c in candidates
        ]
    sorted_results = sort_results(results)
    receipt = build_lint_receipt(sorted_results, args.audience, args.mode, facts_label)

    if args.format == "json":
        payload = {
            "audience": args.audience,
            "mode": args.mode,
            "synthetic": is_synthetic,
            "receipt": receipt,
            "summary": {
                "total": len(sorted_results),
                "pass": sum(1 for r in sorted_results if r.status == "PASS"),
                "revise": sum(1 for r in sorted_results if r.status == "REVISE"),
                "kill": sum(1 for r in sorted_results if r.status == "KILL"),
            },
            "results": [asdict(r) for r in sorted_results],
        }
        print(json.dumps(payload, indent=2))
    else:
        print(format_markdown(sorted_results, args.audience, mode=args.mode, facts_label=facts_label))

    if args.strict and not any(r.status == "PASS" for r in sorted_results):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
