# accroche

![accroche banner](assets/banner.gif)

most people stop reading after the first sentence.

if a piece opens with "ever since i was young" or "in today's fast-paced world", the reader is already gone. admissions readers skim past it, professors tune out, investors hit archive, and viewers swipe to the next video. good writing starts with something real and specific before the reader loses interest.

**what accroche does.** accroche is the french word for an opening hook. it is a hook tool, not an essay writer. it helps write and sharpen opening lines for essays, statements, cold emails, video intros, social posts, speeches, landing pages, and stories using attention research and real examples instead of fill-in-the-blank templates.

**no made-up details.** accroche works from real notes, tests six different opening angles, and checks every line with `hook_lint.py` to catch clichés, ai buzzwords, and invented facts or numbers. it runs on plain python with no extra packages. `--mode audit` can also check the hook, pacing, and ending of a draft already written.

**openings and endings together.** readers remember how a piece starts, the main turning point, and how it ends. accroche gives the opening hook, the bridge into the next paragraph, and a grounded closing line while leaving the body of the piece to the writer.

**works in any skill-compatible editor.** accroche uses the open `SKILL.md` format (`skills/accroche/SKILL.md`), so it works in cursor, codex, antigravity, claude code, windsurf, and other tools that load agent skills, with any model.

---

## before and after

same topics, same length, run through `hook_lint.py`:

### 1. radio astronomy (35 vs 36 words)

**before (`kill`, 0/100)**
> ever since i was young, i have been passionate about astronomy and space science. it wasn't just a hobby, it was a transformative journey that opened my eyes to the hidden world of radio waves.

caught by `hook_lint.py`: `CLICHE_CHILDHOOD`, `CLICHE_EPIPHANY`, `AI_ANTITHESIS`, `AI_LEXICON` (`transformative`, `hidden world`).

**after (`pass`, 100/100)**
> i spent three months soldering a 20 mhz dipole antenna out of copper plumbing pipe just to hear radio storms on jupiter. for the first eleven weeks, all i recorded was my neighbor's garage door opener.

zero flags, 10 concrete anchors.

### 2. marching band (34 vs 38 words)

**before (`kill`, 0/100)**
> from a young age, marching band taught me the true meaning of resilience and teamwork. my heart pounded as the whistle blew, and little did i know that moment would change my life forever.

caught by `hook_lint.py`: `CLICHE_CHILDHOOD`, `CLICHE_MELODRAMA`, `CLICHE_EPIPHANY`.

**after (`pass`, 100/100)**
> my brass tech taped a $3 carpenter's bubble level to the bell of my 7-pound baritone so i couldn't hide when i panicked. every time i missed set 14, the green bubble slid left across the 40-yard line.

zero flags, 10 concrete anchors.

## install

one command for cursor, codex, antigravity, claude code, and more:

```bash
npx skills add kitakitaaura/accroche
```

or install from source:

```bash
git clone https://github.com/kitakitaaura/accroche.git
cd accroche
chmod +x scripts/install_skill.sh
./scripts/install_skill.sh
```

the script installs to `~/.agents/skills/accroche`, auto-detects cursor, codex, antigravity, and claude code, and builds `dist/accroche-skill.zip`.

- **manual / repo-local:** copy `skills/accroche` into any repo's `.agents/skills/` (or `.cursor/skills/`).
- **desktop / web apps:** upload `dist/accroche-skill.zip` if your app supports zip skill imports.

## modes

ten audience modes so the rules fit who is actually reading:

- `undergrad_admissions` for common app and school supplements
- `faculty_sop` for phd and master's statements
- `fellowship` for grants and scholarship essays
- `pitch_cold` for founder and investor emails
- `general` for substack essays and op-eds
- `short_video` for tiktok, reels, and youtube intros
- `social_thread` for x and linkedin posts
- `speech_keynote` for talks and keynotes
- `marketing_copy` for landing pages and headlines
- `creative_fiction` for page one stories

cli modes in `hook_lint.py`:

- `hook` (default) checks opening lines
- `ending` checks closing lines
- `short` checks 100 to 250 word short answers
- `audit` checks the opening, pacing, and ending of an existing draft
- `preflight` and `panel` enforce the research and scoring gates in agent runs

## try it

check a college essay hook:

```bash
python3 skills/accroche/scripts/hook_lint.py \
  --audience undergrad_admissions \
  --text "i spent three months soldering a 20 mhz dipole antenna out of copper pipe just to hear radio storms on jupiter."
```

check a short video opener:

```bash
python3 skills/accroche/scripts/hook_lint.py \
  --audience short_video \
  --text "stop tuning hyperparameters until you check whether your tokenizer split your numbers backwards."
```

check an existing draft:

```bash
python3 skills/accroche/scripts/hook_lint.py \
  --mode audit \
  --draft essay.txt \
  --audience undergrad_admissions \
  --format markdown
```

check closing lines:

```bash
python3 skills/accroche/scripts/hook_lint.py \
  --mode ending \
  --candidates endings.json \
  --facts facts.json \
  --audience undergrad_admissions \
  --format markdown
```

## tests

```bash
python3 -m unittest discover -s tests -v
```

## license

mit.
