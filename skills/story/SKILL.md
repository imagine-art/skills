---
version: 0.3.0
name: story
description: |
  Plan and make stories with ImagineArt where characters, places and look stay the same: a story bible and character sheets, a storyboard shot as clips, or a picture book or comic. Use when: "keep this character consistent", "character sheet", "turnaround", "storyboard", "rehearse a camera move", "animated short", "music video", "picture book", "comic", "next episode". NOT for: a vertical short drama series (use short-drama), a reel (use social), an ad (use ads-create), or an explainer (use explain).
---

# Story: bible, shoot or book

Plan and make a story whose characters, places and look stay the same from the first image to the last: a
story bible with character sheets, a storyboard shot as clips, or an illustrated book. Pick the mode from the
request, load its file with `get_skill_file`, and follow its steps.

## Pick the mode from the request

| The user wants | Mode | Load |
|---|---|---|
| A story or series developed: logline, characters, world, one visual style; "keep this character consistent" | Bible | `references/story-bible.md` |
| A character sheet, turnaround or pose sheet | Bible, Steps 3 and 5 to 7 (the look block, then the sheet) | `references/story-bible.md` |
| Rehearse camera placement or actor blocking before a shoot, including a board already approved | Local blocking only. Use the camera rehearsal below and stop for review | Local `scripts/blocking.cpp` when available |
| A film, animated short, one drama or sitcom scene, trailer or music video: a storyboard, shot list, keyframes, then every shot as a clip with dialogue, sound and a cut | Shoot | `references/story-shoot.md` |
| The next episode or scene of a series with the same characters | Shoot, reusing the bible and sheets already made (find them with `show_assets`); never redesign a character between episodes | `references/story-shoot.md` |
| "Finalize the approved draft": approved keyframes, a board or a draft clip to finish | Shoot from Step 7: the approved frames become each clip's first image, at the final model and resolution | `references/story-shoot.md` |
| A picture book, board book, early reader, comic, graphic novel pages or a personalised story | Book | `references/story-book.md` |

The bible feeds the others. When a film or book is asked for and no bible exists, do not send the user
away: Shoot builds a short bible first (style block, a look block per character, a block per place), and Book
runs the bible's Steps 1 to 5 in short form. A user who arrives with their own keyframes and shot list starts
Shoot at its Step 7.

A single cinematic shot of a character already in a bible or sheet still passes that sheet as `image_url`.

Not this skill: a vertical short drama series of 60 to 90 second episodes (`short-drama`), a single clip with
no recurring characters (`generate_video`), a reel or TikTok (`social`), an ad (`ads-create`), an explainer or
lesson (`explain`), music or narration on its own (`sound`).

## Camera rehearsal on request

Use this local path only when the user asks for blocking, a camera test or a 3D previs. It takes
priority over shooting an approved board. No account, uploads, image calls or paid clips are needed.

1. Reuse the existing shot IDs and timing. For each shot, record aspect, camera start and end,
   a point to look at at each end, vertical field of view and each actor's start and end floor marks.
   Use metres with Y up. Keep actor order fixed across cuts. State any assumptions.
2. If the installed folder includes `scripts/blocking.cpp` and local compilation is available and
   permitted, compile it with a C++17 compiler in a private work directory. Feed it numbers only.
   The first row is aspect width, aspect height and vertical field of view in degrees (10 to 120).
   The next two rows are camera then target. Each row is start XYZ followed by end XYZ.
   Add one row per actor (1 to 12) in the same format. For example, a push in as actor 1 crosses
   in front of actor 2, viewed from positive Z:

   ```text
   16 9 42
   0 1 6  0 1 4
   0 1 0  0 1 0
   -1 0 1  1 0 1
   0 0 0  0 0 0
   ```

   Save as `shot.txt`. In a POSIX shell with STORY pointing to the installed story folder, run:

   ```sh
   c++ -std=c++17 "$STORY/scripts/blocking.cpp" -o blocking
   ./blocking < shot.txt > shot.svg
   ```

   Show the SVG only on success. On a host without the local source, compiler or execution
   permission, give the numeric plan and a framing table instead. Label this as unrendered.
3. Review start, midpoint and end at the requested aspect. The numbered upright markers are
   camera-facing 1.8 m stand-ins. A crop count includes markers behind the camera. Check overlap
   yourself. In the example the nearer actor hides the other at midpoint. If both must be readable,
   shift the rear mark and recheck. Compare outgoing and incoming screen direction across cuts.
   Three samples cannot rule out a collision between them.
4. Show the rehearsal in the user's language. Offer to revise, stop or continue to a shooting plan,
   then wait. Keep these local diagrams separate from approved character art and motion references.
   Continuing still requires the normal plan and cost approval before spending.

## What every mode shares

- Read `references/story-continuity.md` (the blocks, the sheets, reference order, first frames, drift) and follow
  `references/imagineart-tools.md` for every generation: plan and count first, generate after the yes, call
  tools with an empty `org_id`, let the cards update without polling.
- Keep everything in one organization: Seedance only takes references from it.

## Rules that protect the user (every mode)

- **Real people only with consent**: the user, or someone who agreed. Never a minor's likeness from a photo,
  including the user's own child; fictional child characters are fine.
- **Original characters and look.** No copyrighted characters, and no style imitated by naming a living
  artist, illustrator or studio. Describe the medium instead.
- **Spend only what was agreed.** No extra sheets, plates, keyframes, pages, alternates or retakes beyond the
  yes, and never add shots, lengthen clips, raise the resolution or upscale unasked.
- **Nothing is published.** Generated assets stay in the user's ImagineArt library (`show_assets`).
  Local blocking diagrams stay on the user's machine.

Each mode's file adds the rules specific to it.
