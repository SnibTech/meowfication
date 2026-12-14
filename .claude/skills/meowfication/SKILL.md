---
name: meowfication
description: Draw custom meow emoji for Slack (static PNG or animated GIF) with the scripts in this repo, preview them on light and dark Slack, and upload them to a workspace. Use when someone asks for a new :meow-something: emoji, an animated version of one, or a batch of themed meows.
---

# meowfication

Every emoji here is the classic meow blob face plus a scene drawn in code. Keep that style: flat colours, no outlines on the face, and small transparent gaps between shapes.

## Before drawing

1. **Check the name.** List the workspace's custom emoji (the custom emoji page, or `emoji.adminList` with `queries=meow-`). Search with `meow-` and not a longer prefix, because a longer one can miss names. If the name is taken, show the existing emoji and ask before replacing it, because replacing means deleting.
2. **Read the request literally.** `:meow-x:` means a meow about x. "animated" means a GIF. If a request could mean two things, make the likelier one and say which reading you took.
3. **Never re-add an emoji someone deleted**, unless they ask for that one again.
4. **Draw original characters.** Don't recreate a real team's, company's or show's mascot, logo artwork or cartoon character. Offer an original take instead. For example, a fan meow in the team's colours with the team name in plain lettering.

## Drawing

Work from `src/`. Run scripts with `uv run -q --with numpy --with scipy --with pillow python <script> <out-dir> [names]`. The face lives in `assets/meow-meow.png`.

- Draw on a 1024×1024 canvas, then `meowlib.save` writes the 128 px file Slack wants. Keep the `-1024.png` too, for checking.
- Use the helpers in `scenes.py` and don't redraw them:
  - `Face(fw, fx, bottom)` places the face and gives you its landmarks (`.eyes`, `.cx`, `.top`, `.k`).
  - `put(img, mask, colour, gap)` adds a shape and cuts a transparent gap around it. `paint` adds a shape with no gap.
  - Other helpers: `stamp`, `check`, `cross`, `flame`, `disc`, `text_mask`, `clock` (in `timing.py`), `confetti`, `rot`, `grow`.
  - `fit(img)` shrinks art that touches the canvas edge.
- Dark shapes get a white rim (`put` a grown copy in white first), so they still show on dark Slack.
- Props stay big. At 32 px, anything smaller than about 1/8 of the canvas disappears.

## Animated GIFs

- Write a `frame(t)` function for `t` in `[0, 1)`, so the loop closes on itself. Use 12–20 frames at 8–12 fps.
- Shrink each frame to 128 px, then build the GIF with ffmpeg: `palettegen=reserve_transparent=1:stats_mode=full`, then `paletteuse=alpha_threshold=128:dither=none`.
- **Slack's limit is 128 KB.** Merge identical frames into one held frame (the concat demuxer with `duration` lines, plus `-fps_mode vfr`). `anim_batch.py` already does this.
- Animate one thing that tells the joke, such as a flame flickering, a stamp popping in or a phone ringing. Leave the rest still.

## Check before showing

Run `tools/preview.py <out-dir> <names...>`. Look at the emoji on white, on Slack's dark background (`#1a1d21`) and at 32 px. Fix anything that's clipped, hard to see or crowded before showing the person.

When the person asks for options, put them side by side on one preview sheet, label them A/B/C, and upload nothing until they pick.

## Uploading

- **One or two emoji:** use **Add Emoji** on `https://<workspace>.slack.com/customize/emoji`.
- **A batch:**
  1. Put the files and a `list.json` (`[{"name","file","bytes"}]`) in one folder.
  2. Run `python3 tools/serve.py <folder>`.
  3. Open `http://127.0.0.1:8765/bridge.html`. It puts the batch into `window.name`.
  4. Go to the custom emoji page in the same tab and run `tools/upload.js` there.
  5. Stop the server when you're done.
- Upload as the signed-in person, from their own browser session. Never ask for or store a token.
- Afterwards, check that every name now exists, and tell the person what went up.

Save finished emoji in `emojis/<theme>/` and commit them along with the script that drew them.
