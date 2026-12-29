# Style presets

The preset menu, the locked block for each preset, how to pair a preset with a model and aspect ratio, and
how to build a block from a reference image. Load this file before writing a style block.

## Contents

- The preset menu
- Preset blocks
- Model and aspect-ratio pairing
- Reference style
- Keeping a batch consistent

## The preset menu

| Preset | Look | Good for |
|---|---|---|
| Photorealistic | A real photograph, natural light and texture | Portraits, lifestyle, places, editorial photos |
| Cinematic | A film still: dramatic light, graded colour, wide frame | Story scenes, posters without text, moody headers |
| Anime / illustration | Drawn line art and cel shading, or painted illustration | Characters, children's content, playful posts |
| 3D / clay | Soft 3D render with matte clay materials | Friendly explainers, app and mascot art, icons scenes |
| Minimalist editorial | Few elements, lots of calm space, restrained palette | Magazine-style layouts, backgrounds for headlines |
| Retro / analog film | 35mm film grain, faded warm colour, soft contrast | Nostalgic posts, music covers, throwback campaigns |
| Product studio | Clean studio product photo, controlled light | E-commerce, product launches, catalogues |

## Preset blocks

Start from the block, then adjust palette or mood to what the user asked. Keep 40 to 70 words.

**Photorealistic**

> Photorealistic photograph, natural skin and material texture, true-to-life colour, soft directional daylight with gentle shadows, 50mm lens, believable depth of field, true proportions, sharp focus on the subject, no illustration, no CGI look, no over-smoothing, no text, no logos, no watermark.

**Cinematic**

> Cinematic film still, wide composition, motivated key light with soft falloff and deep shadows, subtle teal and amber grade, fine film grain, shallow depth of field, atmospheric haze, filmic contrast, rich tonal depth, no flat lighting, no text, no logos, no watermark.

**Anime / illustration**

> Anime illustration, clean confident line art, flat cel shading with two shadow tones, expressive features, simplified background shapes, saturated but controlled palette, crisp edges, clean colour fills, no photoreal texture, no 3D render look, no text, no logos, no watermark.

**3D / clay**

> Soft 3D clay render, rounded simplified forms, matte clay material, gentle studio light from the upper left, subtle ambient occlusion, soft pastel palette, rounded highlights, miniature diorama feel, smooth surfaces, no photoreal skin, no harsh reflections, no text, no logos, no watermark.

**Minimalist editorial**

> Minimalist editorial image, generous negative space, one clear subject, restrained palette of two or three muted colours, even soft light, crisp geometry, calm magazine-layout feel, balanced composition, airy layout, no clutter, no busy background, no text, no logos, no watermark.

**Retro / analog film**

> Analog 35mm film photograph, visible film grain, warm faded colour, slight halation around highlights, soft contrast, gentle 1970s colour cast, natural light, slightly soft focus, gentle vignette, no digital sharpness, no modern HDR look, no text, no logos, no watermark.

**Product studio**

> Product studio photograph, seamless background, large softbox key light with a soft fill, crisp edges, accurate materials and colours, gentle contact shadow, centred composition, sharp focus on the product, clean catalogue look, no props unless asked, no text, no logos, no watermark.

## Model and aspect-ratio pairing

Leave `model` unset unless the user names one; the `generate_image` description is the authority on models
and their allowed values. The aspect ratio comes from where the image will be used:

| Preset | Model | Usual aspect ratios |
|---|---|---|
| Photorealistic | unset unless the user names one | 4:5 or 1:1 feed, 3:4 portrait, 16:9 wide |
| Cinematic | unset unless the user names one | 16:9 or 21:9 wide, 9:16 vertical story |
| Anime / illustration | unset unless the user names one | 1:1, 4:5, 9:16 |
| 3D / clay | unset unless the user names one | 1:1, 4:5 |
| Minimalist editorial | unset unless the user names one | 4:5, 3:4, 16:9 with room for a headline |
| Retro / analog film | unset unless the user names one | 1:1, 3:4, 4:5 |
| Product studio | unset unless the user names one | 1:1 catalogue, 4:5 shop listing, 16:9 banner |

- The destination sets the aspect ratio: 4:5 or 1:1 feed, 9:16 stories and reels, 16:9 YouTube and web
  banners. A ratio the user gives wins.
- Use one aspect ratio for a whole batch unless the user asks for several, so the set matches.
- On a free account only some models run; if the user names one the account cannot use, say so and offer
  one it can, before generating.

## Reference style

When the user provides an image whose look they want:

1. Look at it and describe only its style: medium, line or texture, lighting, palette (estimated hex values,
   marked as estimates), contrast, lens or finish. Do not describe its subject as part of the style.
2. Write that description as a 40 to 70 word style block and have the user approve it.
3. Name the file's exact path before uploading it, and upload only after a yes. Pass the uploaded link as
   `image_url` on a model that takes reference images.
4. In each prompt, say: "Use the reference image only for its visual style; do not copy its subject, people,
   logos or text."
5. If the reference is the work of a living artist or a recognisable brand look, describe the technique
   instead and do not name them as the style.

## Keeping a batch consistent

- The locked block is identical in every prompt, character for character; only the subject changes.
- Keep the same model, aspect ratio and resolution across the batch.
- For a recurring character or product, pass its approved image or photo as `image_url` in every prompt.
- After the batch, compare all results side by side against the block and name any image that drifted.
- When the job ends, repeat the locked block in the reply so the next request can reuse it.
