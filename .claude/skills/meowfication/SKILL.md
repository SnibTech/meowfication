---
name: meowfication
description: Draw meow emoji (static PNG or animated GIF) with the scripts in the meowfication repo, preview them on light and dark backgrounds, and optionally help upload them to Slack. Use when someone asks for a new :meow-something: emoji or meow sticker, an animated version of one, or a batch of themed meows.
---

# meowfication

Every emoji here is the classic meow blob face plus a scene drawn in code. Keep that style: flat colours, no outlines on the face, and small transparent gaps between shapes. Setup, script arguments and file layout are in `README.md`: read it first.

The scripts live in the meowfication repo. If the current folder isn't that repo, find it from this file's real path (`realpath` on the skill folder, then go up two levels from `.claude/skills`) and work there. Put new output in a folder the person names, or in `src/out-<name>/`.

## Before drawing

1. **Check the name.** Search for it in the search box on the workspace's custom emoji page (`https://<workspace>.slack.com/customize/emoji`), or ask the person to check. Never ask for, read or use a Slack token. If the name is taken, show the person the existing emoji and ask before replacing it, because replacing means deleting.
2. **Read the request literally.** `:meow-x:` means a meow about x, and "animated" means a GIF. If a request could mean two things, make the likelier one and say which reading you took.
3. **Never re-add an emoji someone deleted**, unless they ask for that one again.
4. **Draw original characters.** Don't recreate a real team's, company's or show's mascot, logo artwork or cartoon character. Offer an original take instead. For example, a fan meow in the team's colours with the team name in plain lettering.

## Drawing

Work from `src/`. Run scripts with `uv run -q --with numpy --with scipy --with pillow python <script> <out-dir> [names]` (README lists the scripts that work differently). Text needs macOS fonts. The face lives in `assets/meow-meow.png`.

- Draw on a 1024×1024 canvas. `meowlib.save` writes the 128 px file Slack wants. Keep a `-1024.png` too, for checking.
- Reuse the helpers and don't redraw them:
  - In `meowlib.py`:
    - `put(img, mask, colour, gap)` adds a shape and cuts a transparent gap around it.
    - `paint` adds a shape with no gap.
    - `blank_mask` gives an empty mask to draw on.
  - In `scenes.py`:
    - `Face(fw, fx, bottom)` places the face and gives you its landmarks: `.eyes`, `.cx`, `.top`, `.k`.
    - Shape helpers: `stamp`, `check`, `cross`, `flame`, `disc`, `text_mask`, `confetti`, `rot`, `grow`.
    - `fit(img)` shrinks art that touches the canvas edge.
  - In `timing.py`: `clock(img, c, r, hour, minute)`.
- Give dark shapes a white rim: `put` a grown copy in white first, so they still show on dark Slack.
- Keep props big. At 32 px, anything smaller than about 1/8 of the canvas disappears.
- Write output to a folder of its own, never into `emojis/` directly.

## Animated GIFs

- Write a `frame(t)` function for `t` in `[0, 1)`, so the loop closes on itself. Use 12–20 frames at 8–12 fps.
- Fit all frames with one shared crop box (`anim_batch.fit_all`). Fitting each frame on its own makes the loop jitter.
- Build the GIF with ffmpeg: `palettegen=reserve_transparent=1:stats_mode=full`, then `paletteuse=alpha_threshold=128:dither=none`.
- **Slack's limit is 128 KB.** Merge identical frames into one held frame, the way `anim_batch.gif` does. Check the file size before showing it.
- Animate one thing that tells the joke, such as a flame flickering, a stamp popping in or a phone ringing. Leave the rest still.

## Check before showing

Run `uv run -q --with pillow python ../tools/preview.py <out-dir> <names...>`. Look at the sheet it prints: on white, on Slack's dark background and at 32 px. Fix anything that's clipped, hard to see or crowded before showing the person.

When the person asks for options, put them side by side on one sheet, label them A/B/C, and upload nothing until they pick.

## Uploading (optional)

Many people only want the files. Offer the upload only when they mention Slack, and upload only after the person says yes to these exact files and names. The upload is done in the person's own signed-in Slack session:

- **One or two emoji:** the person uses **Add Emoji** on the custom emoji page.
- **A batch:** the person pastes `tools/upload.js` into the browser console on that page, clicks the **Upload meow emoji** button and picks the files. File names become emoji names. The script skips taken names and files over 128 KB, and never deletes anything.

Afterwards, have the person read out the report the script prints, and tell them what went up.

## Finishing

Copy the finished emoji into `emojis/<theme>/`, run `uv run -q --with pytest --with pillow pytest tests` from the repo root, and commit the emoji together with the script that drew them.
