---
version: 0.3.0
name: style-presets
description: |
  Choose and lock a visual style before generating images with ImagineArt: pick a preset (photorealistic, cinematic, anime or illustration, 3D or clay, minimalist editorial, retro or analog film, product studio) or build one from a reference image, then paste that locked style block unchanged into every prompt so one image or a whole batch matches. Use when: "pick a style first", "choose a style before generating", "lock a style", "style preset", "same style for all of these", "make it cinematic", "in anime style", "use this image as the style". NOT for: a brand's voice, palette and logo (use brand-kit), one finished asset on a proven recipe or restyling an existing photo (use make-asset), landing page images wired into a project (use hero-images), game sprites (use game-sprites).
---

# Style presets: choose the look before generating

Pick one visual style, lock it as a short style block, and carry that block unchanged into every image
prompt, so a single image comes out in the look the user chose and a batch looks like one set. The preset
recipes, model and aspect-ratio pairings and the reference-image rules are in
`references/style-presets.md`; how to hand off to the ImagineArt tools is in
`references/imagineart-tools.md`.

## Is this the right skill?

| The user wants | Use |
|---|---|
| To choose, compare or lock a look before images are made, or one look across several images | This skill |
| A brand's voice, palette, logo and brand prompt block | `brand-kit` |
| One finished asset on a recipe (thumbnail, poster, product photo), or an existing photo restyled | `make-asset` |
| Landing page images saved and wired into the code | `hero-images` (it writes its own style line; a locked block from here can be that line) |
| Game characters, sprite sheets or tiles | `game-sprites` |

When a request mixes them ("brand us, then make six images in one style"), do the other skill's job first
and use this skill only to choose and lock the look.

## Pick the mode from the request

| The user wants | Mode |
|---|---|
| A style named ("cinematic", "clay render"), or "let me pick a style" | **Choose**: map it to a preset, or offer the menu |
| To see a few looks on the same subject before deciding | **Compare**: one test image per candidate style |
| Images that look like a reference image they provide | **Reference style**: describe the reference's look as a block |
| More images in a style locked earlier in this chat | **Reuse**: paste the locked block unchanged |

## 1. Choose the style

- **A style is named:** map it to the closest preset in `references/style-presets.md` and start from that
  preset's block. A style that fits no preset becomes a custom block written the same way.
- **No style is named:** show the preset menu (name plus one line each) and ask which one. Offer at most
  the seven presets; do not generate anything to help them choose unless they ask to compare.
- **Compare:** ask which 2 to 4 styles to compare (default: the three that best fit the subject) and use one
  neutral test subject for all of them, so only the style differs.
- Ask once for anything else missing: the subject or list of subjects, where the images will be used (it
  sets the aspect ratio), and any brand kit or colours already in the chat.

## 2. Write and lock the style block

Write one style block of 40 to 70 words: medium and rendering, line or texture, lighting, palette by role
with hex values when known, lens or finish, and what must not appear ("no text, no logos, no watermark").
The block describes the look only, never the subject, so it fits every image of the job.

- A brand prompt block or palette already in the chat wins: keep its colours and avoid list, and let the
  preset supply only medium, light and finish.
- Show the block and ask the user to approve it. Once approved, it is the locked style: paste it unchanged
  into every prompt of the job, and never reword, shorten or "improve" it unless the user asks.

## 3. Show the plan and the cost, then wait

- The locked style block (or the candidate blocks, for Compare).
- One row per image: subject, aspect ratio (from where it is used), and the model.
- Compare: one test image per candidate style, same subject, same aspect ratio, same model.
- Reference style: the reference file to upload, named by its exact path.
- The cost: the number of images, and the balance from `get_balance` if the user asks about credits.

Ask: "Make these N images now?" Generate nothing before a yes.

## 4. Generate

- **One image:** `generate_image` with the subject first, then the locked style block.
- **Two or more images, Compare included:** one `generate_image_batch` call, one prompt per image, each
  ending with the same locked style block (in Compare, each with its own candidate block).
- **Reference style:** pass the uploaded reference as `image_url` on a model that takes reference images,
  and say in the prompt to take only the style from it, not its subject, people or logos.
- Leave `model` unset unless the user names one; a model the user names wins.
- Look at the results together and compare each with the locked block: medium, light, palette, finish. Say
  where an image drifted. A drifted image gets one retry with the same block, only after the user agrees to
  the retry and its cost.

## 5. Reply

- The images, and the locked style block word for word, so later images and other skills can reuse it.
- For Compare: which style the user picked, now locked, and the offer to make the real images in it.
- The model and aspect ratios used, and one line on any drift.

## Rules that protect the user

- Plan first, spend second: nothing generated before a yes, no extra variants or comparisons unasked.
- The locked style stays locked: change it only when the user asks, and say what changed.
- Describe styles by technique, never by a living artist's name or another brand's recognisable look.
- Reference images only if the user owns them or may use them; people only with permission, never a minor.
- Text stays exact: headlines and labels are overlay text unless the text is the point of the image.
- Nothing is published: the tools make files in the user's ImagineArt library.
