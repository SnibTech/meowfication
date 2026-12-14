# meowfication

Custom **meow** emoji for **Slack**, drawn with code.

Each emoji starts from the classic meow blob face. A short Python script then draws a scene around it: a hard hat, a CI check, a clock, a tornado. The scripts render at 1024 px and save the 128 px PNG or GIF that Slack wants. You then upload them as custom emoji in your workspace.

The repo also has a Claude Code skill, `.claude/skills/meowfication/`, that teaches Claude to make new ones the same way.

![](emojis/engineering/meow-ship-it.png) ![](emojis/insurance/meow-bound.png) ![](emojis/meetings/meow-running-late.png) ![](emojis/animated/meow-ci-green-animated.gif) ![](emojis/scenes/meow-tornado.gif)

## What's here

| Folder | What it holds |
|---|---|
| `emojis/` | The finished emoji, grouped by theme. Each file is 128 × 128 and named as it is in Slack. The three people folders, `kalyan`, `nando` and `snib`, also keep the options that weren't picked (`a-drawn`, `b-…`). |
| `src/` | The drawing scripts, one per theme. `meowlib.py` places the face and cuts the gaps. `scenes.py` has the shared helpers and the classic scenes. |
| `tools/` | `preview.py` shows emoji the way Slack does. `upload.js` uploads a batch from Slack's custom emoji page. |
| `tests/` | Checks that every committed emoji fits Slack's limits. |
| `.claude/skills/meowfication/` | The skill: the rules and the workflow. |

The emoji files are only the ones drawn here. The base meow pack they build on isn't in the repo, and neither are emoji downloaded from other packs.

The `emojis/` themes:

| Theme | What's in it |
|---|---|
| `engineering` | ship-it, lgtm, merged, ci-green, ci-red, bug, hotfix, rollback, on-call, prod-fire |
| `insurance` | quote, bound, declined, claim, coi, loss-run, renewal, submission, underwriting |
| `meetings` | meeting, late, on-time, running-late, stuck-in-meeting |
| `built` | hardhat, crane, excavator, cone, blueprint |
| `team` | standup, coffee-break, ooo, wfh, birthday, friday |
| `roles` | ceo, cto, chief-of-staff, sales, customer-service, software-engineer |
| `tech`, `stack` | languages, tools and AI companies |
| `inframe` | lens, portal, proposal |
| `people`, `kalyan`, `nando`, `snib` | meows of the team and of Snib |
| `animated` | GIF versions of static meows |
| `scenes` | everything else |

## Set up

You need:

- **macOS.** The scripts that draw text use fonts from `/System/Library/Fonts`.
- **Python 3.12+** and **[uv](https://docs.astral.sh/uv/).**
- **ffmpeg** (`brew install ffmpeg`), for the GIFs.

Then:

1. Download the classic meow face (`meow-meow.png`) from the meow pack on [emoji.gg](https://emoji.gg).
2. Save it as `assets/meow-meow.png`. Git ignores this file.

The scripts measure the face at 876 px wide, which is the size emoji.gg serves. A download of another size is scaled to that width.

The people meows (`kalyan.py`, `nando.py`, `nando2.py`, `kal_anim.py`, `snib.py`) also read source photos kept out of git: `src/kalyan-src.png`, `src/nando-src.png` and `src/snib-src/`. Without them those scripts stop with a missing-file error. Everything else runs without them.

## Draw

Run from `src/`. Each script takes an output folder first; if you leave it out, output goes to `src/out-<name>/`, which git ignores.

```bash
cd src
uv run -q --with numpy --with scipy --with pillow python timing.py out-time
uv run -q --with numpy --with scipy --with pillow python timing.py out-time late on-time
```

Most scripts follow the second form: `<script> <out-dir> [names]`, and with no names they draw everything they know. A few work differently:

| Script | How to call it |
|---|---|
| `scenes.py` | `<out-dir> <group> [names]`. The group is `insurance`, `eng`, `built` or `team`. |
| `ohad.py` | `<out-dir> [ohad] [daniel]` |
| `curitiba.py`, `dust2.py`, `rio.py` | `<out-file.png>` |
| `make.py` (meow-67) | `<out-file.gif>`. The frames go next to it, in `<name>-frames/`. |

Most scripts write two files per emoji: `<name>.png` at 128 px for Slack, and `<name>-1024.png` for checking. GIF scripts write `<name>.gif`.

These scripts make GIFs: `anim_batch.py`, `tornado.py`, `kal_anim.py`, `nando_anim.py`, `make.py`, `more.py`, `more2.py`, `more3.py` and `claude_limit.py`.

## Check

To see emoji as Slack shows them (on white, on dark and at 32 px):

```bash
uv run -q --with pillow python ../tools/preview.py out-time late on-time
```

This writes `preview.png` in that folder and prints its path.

Slack takes custom emoji up to **128 KB**. `anim_batch.py` and `nando_anim.py` hold repeated frames instead of repeating them, to stay small. Check the size of any new GIF before you upload it.

To check every committed emoji:

```bash
uv run -q --with pytest --with pillow pytest tests
```

## Upload to Slack

**One or two emoji:**

1. Open `https://<workspace>.slack.com/customize/emoji`.
2. Click **Add Emoji**, choose the file and type the name.

**A batch:**

1. Open `https://<workspace>.slack.com/customize/emoji`, signed in.
2. Open the browser console and paste in `tools/upload.js`.
3. Click the **Upload meow emoji** button it adds, and pick the files.

Each file's name, without `.png` or `.gif`, becomes the emoji name. The script skips names that already exist and files over 128 KB. It never deletes or replaces an emoji. When it's done, it lists what was added and anything still missing.

Your workspace may limit who can add emoji. `upload.js` acts with your Slack session, so review any change to it before you run it.

## Rules of thumb

- Check a new name against the workspace first. A name can only be used once.
- Dark shapes get a white rim so they still show on dark Slack.
- Leave a small transparent gap between shapes. Flat colour and gaps read better at 32 px than outlines do.
- Draw original characters. Don't recreate someone else's mascot or cartoon character.
