# meowfication

Custom **meow** emoji for **Slack**, drawn with code.

Each emoji starts from the classic meow blob face. A short Python script then draws a scene around it: a hard hat, a CI check, a clock, a tornado. The scripts render at 1024 px and save the 128 px PNG or GIF that Slack wants. Then you upload them as custom emoji in your workspace.

The repo also has a Claude Code skill, `.claude/skills/meowfication/`, that teaches Claude to make new ones the same way.

![a few of them](emojis/engineering/meow-ship-it.png) ![](emojis/insurance/meow-bound.png) ![](emojis/meetings/meow-running-late.png) ![](emojis/animated/meow-ci-green-animated.gif) ![](emojis/scenes/meow-tornado.gif)

## What's here

| Folder | What it holds |
|---|---|
| `emojis/` | The finished emoji, ready to upload, grouped by theme: `engineering`, `insurance`, `meetings`, `built`, `team`, `roles`, `tech`, `stack`, `people`, `animated`, `scenes`. |
| `src/` | The drawing scripts. `meowlib.py` places the face. `scenes.py` has the shared helpers (`Face`, `stamp`, `flame`, `clock`, `fit`) and the classic scenes. The other files are one theme each. |
| `tools/` | `preview.py` shows emoji on light and dark Slack. `serve.py`, `bridge.html` and `upload.js` do batch uploads. |
| `.claude/skills/meowfication/` | The skill: the rules and the workflow. |

The emoji files are only the ones drawn here. The base meow pack they build on isn't in the repo, and neither are emoji downloaded from other packs.

## Set up

You need Python 3.12+ and [uv](https://docs.astral.sh/uv/). You also need ffmpeg for GIFs.

1. Download the classic meow face (`meow-meow.png`) from the meow pack on [emoji.gg](https://emoji.gg).
2. Save it as `assets/meow-meow.png`. It stays out of git.

The people meows (`kalyan.py`, `nando.py`, `snib.py`) also read a source photo that isn't in the repo. Without that photo those scripts won't run.

## Draw

Run from `src/`:

```bash
uv run -q --with numpy --with scipy --with pillow python timing.py out-time
```

Most scripts take an output folder, and some also take emoji names. Each script writes `<name>.png` at 128 px for Slack and `<name>-1024.png` for checking.

To see the emoji the way Slack shows them, on light and dark at full size and at 32 px:

```bash
uv run -q --with pillow python ../tools/preview.py out-time late on-time
```

`anim_batch.py` and `tornado.py` make animated GIFs. Slack takes custom emoji up to 128 KB, so the GIF step merges repeated frames to stay small.

## Upload to Slack

**One or two emoji:** go to `https://<workspace>.slack.com/customize/emoji`, click **Add Emoji**, choose the file and type the name.

**A batch:**

1. Put the files and a `list.json` (`[{"name", "file", "bytes"}]`) in one folder.
2. Run `python3 tools/serve.py <folder>`.
3. Open `http://127.0.0.1:8765/bridge.html`. The batch moves into `window.name`.
4. In the same tab, go to the custom emoji page and paste `tools/upload.js` into the console.

The script skips names that already exist, and lists anything still missing at the end. Your workspace may limit who can add emoji.

## Rules of thumb

- Check a new name against the workspace first. A name can only be used once.
- Dark shapes get a white rim so they still show on dark Slack.
- Leave a small transparent gap between shapes. Flat colour and gaps read better at 32 px than outlines do.
- Draw your own characters. Don't recreate someone else's mascot or cartoon character.
