# meowfication 🐱

**Custom meow emoji for Slack, drawn in code.**

![](emojis/engineering/meow-ship-it.png) ![](emojis/insurance/meow-bound.png) ![](emojis/meetings/meow-running-late.png) ![](emojis/animated/meow-ci-green-animated.gif) ![](emojis/scenes/meow-tornado.gif)

meowfication turns the classic meow blob into a set of reactions for how your team actually works. There's one for shipping, one for a red build, one for a meeting that's running long. Every emoji is drawn by a short Python script, so the set stays consistent, is easy to extend, and fits Slack's limits.

## What you get

- **100+ ready-to-upload emoji** for engineering, meetings, team life, the built world, insurance and tech, plus animated GIFs.
- **A drawing kit** for new ones, with shared helpers for faces, props, stamps, clocks and animation.
- **One-click batch upload.** A script for Slack's emoji page uploads a whole folder and skips names that already exist.
- **A Claude Code skill.** Ask Claude for `:meow-anything:`. It draws the emoji, previews it on light and dark Slack, and helps you upload it.

## Quick start

You need macOS, [uv](https://docs.astral.sh/uv/) and ffmpeg. Then download the classic meow face, `meow-meow.png`, from [emoji.gg](https://emoji.gg) into `assets/`.

```bash
cd src
uv run -q --with numpy --with scipy --with pillow python timing.py out-time       # draw
uv run -q --with pillow python ../tools/preview.py out-time late on-time          # preview
```

Most scripts take `<out-dir> [names]`. Four work differently:

- `scenes.py` takes `<out-dir> <group> [names]`.
- `curitiba.py`, `dust2.py` and `rio.py` take an output `.png` path.
- `make.py` takes an output `.gif` path.

## Upload to Slack

1. Open `https://<workspace>.slack.com/customize/emoji`.
2. Paste `tools/upload.js` into the browser console.
3. Click **Upload meow emoji** and pick your files.

Each file name becomes the emoji name. Existing names and files over 128 KB are skipped, and nothing is ever deleted.

## Built to look right in Slack

- Flat colour with transparent gaps, so emoji read clearly at 32 px.
- White rims on dark shapes, so they hold up in dark mode.
- Every committed emoji is checked against Slack's 128 × 128 px and 128 KB limits (`pytest tests`).
- Original characters only. No one else's mascots.

## Inside

| Folder | Contents |
|---|---|
| `emojis/` | The finished set, grouped by theme |
| `src/` | The drawing scripts and shared helpers (`meowlib`, `scenes`, `blob`) |
| `tools/` | Preview and batch upload |
| `.claude/skills/meowfication/` | The Claude Code skill |

The base meow face and the photos behind the people meows stay out of git.
