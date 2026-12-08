# ImagineArt Skills: Cookbook

Selected workflows across the ImagineArt skills. Each recipe is what you say to the agent, what the agent does, and practical tips. Every recipe plans first and asks before it spends credits.

---

## Recipe 1: A brand and its first week of posts

**What it does:** A business description becomes a brand kit (voice, palette, logo, brand prompt block), then a content plan, then week 1 of posts made in the brand's look.

**Why this is powerful:** Every image in the week carries the same palette and style words, so the feed looks like one brand from the first post.

**What you say:**

```
I run a coffee cart called Ember & Oak. Make us a brand kit and logo,
then plan our Instagram for the next month and make the first week.
```

**What the agent does:**

1. **Brand kit** (`brand-kit`): voice rules marked "proposed" until real posts exist, a palette with WCAG contrast ratios, and a brand prompt block of at most eight lines. Asks "Make the logo now, and three sample visuals (4 assets)?" before generating with `generate_image`.
2. **Plan** (`social-plan`): pillars with target shares, a cadence the team can keep, and a calendar where every slot has a working title.
3. **Week 1**: one table of posts, then "Make week 1 now? That is N assets ..." Feed posts use `generate_image`, carousels one `generate_image_batch` call, reels one `generate_video` call per shot. Captions are written in the reply.

**Tips:**

- Give the agent 10 to 20 real past posts if you have them; the voice rules are then measured rather than proposed.
- Headlines and prices stay out of image prompts and come back as overlay text, so they stay exact.
- Nothing is posted: you download and publish.

---

## Recipe 2: Video and static ads for a product

**What it does:** A product photo and its reviews become three distinct ad concepts with hooks, scripts and copy, then video ads with a presenter in the ad studio and a static ad for each.

**Why this is powerful:** Every claim traces back to a real review or spec in a claims ledger, and the concepts differ in substance, not just wording.

**What you say:**

```
Make three ads for this water bottle [bottle.jpg]. Here are 20 reviews: ...
They run on Instagram Reels and TikTok.
```

**What the agent does:**

1. **Concepts** (`ads-create`): pains and phrases mined from the reviews, three concepts that differ in at least two dimensions, three hooks each (seen, said, written), Meta copy with character counts.
2. **Plan**: "Make these as 3 video ads in the ad studio, plus a static for each?"
3. **Video ads**: `create_ad` opens the ad studio with the format, hook and direction already set; `generate_ad` runs when you press Generate.
4. **Statics**: one `generate_image_batch` call with the product photo as the reference, overlay text delivered alongside.

**Tips:**

- With no reviews, the ads make product claims only; the skill never fills the gap with invented proof.
- For budgets, test sizes or an account audit, ask for `ads-strategy` instead.

---

## Recipe 3: A vertical short drama pilot

**What it does:** A premise becomes a series engine, a cast of six faces at most with character sheets, a season arc, and a first 60 to 90 second episode shot 9:16 and captioned.

**What you say:**

```
Start a vertical short drama about a barista who can hear customers' thoughts.
Make the pilot episode.
```

**What the agent does:**

1. **Series** (`short-drama`): checks the premise can produce many conflicts, fixes the cast and season arc, and builds the story bible and sheets with `story`'s method.
2. **Episode**: a six-beat sheet with a 3-second hook and a cliffhanger, keyframes, then clips with the character sheets as references.
3. Asks before each spend; makes one episode, never a season in one go.

**Tips:**

- Keep the whole series in one ImagineArt organization so the cast's references stay available.
- For the next episode, ask for "episode 2"; the agent reuses the same sheets.

---

## Recipe 4: A narrated explainer from a document

**What it does:** A document becomes a scripted, narrated explainer video with scenes, voiceover, music and captions, with every fact checked against the source.

**What you say:**

```
Turn this onboarding guide [guide.pdf] into a 90-second narrated explainer for new staff.
```

**What the agent does:**

1. **Script** (`explain`, video mode): facts and labels fixed first, every number with its source.
2. **Voiceover and music** (`sound`): the read sets the timings, then an instrumental score under it.
3. **Scenes**: one clip per scene, then captions on the finished video.

**Tips:**

- Diagrams and charts inside the video use the diagram and infographic modes, so labels stay exact.
- The agent flags any gap in the source rather than guessing.

---

## Recipe 5: Remix a trending reel with you as the star

**What it does:** A reference edit is measured cut by cut, restaged with your photo and theme, approved as a moodboard, generated as clips and cut on the reference's beat.

**What you say:**

```
Remake this reel [reference.mp4] with me [me.jpg] as the star, about my running club.
```

**What the agent does:**

1. **Read** (`sabre`): measures cuts, beats and text with `ffmpeg`, or with `inspect_video` when it cannot download the file.
2. **Plan**: a shot list with the same number of cuts, an energy map and the asset count.
3. **Moodboard**: stills first; "Generate the clips?" before any video.
4. **Cut**: the clips edited to the beat sheet, with the planned text and sound.

**Tips:**

- The reference's footage and audio are reused only if you own them or have permission.
- You appear in your own clothes in every shot unless you ask otherwise.

---

## Quick reference: which recipe for what

| Goal | Recipe | Skills |
|---|---|---|
| A brand and a month of posts | 1 | `brand-kit`, `social-plan`, `social` |
| Ads for a product | 2 | `ads-create` |
| A vertical drama series | 3 | `short-drama`, `story` |
| A training or product explainer | 4 | `explain`, `sound` |
| A trend remade with you in it | 5 | `sabre` |

## Patterns these recipes share

- **Plan, count, then spend.** Every skill shows the plan and the number of assets, and generates only after a yes.
- **One brand look.** The brand prompt block travels into every prompt of the session.
- **Text stays exact.** Headlines, prices and labels are overlay text unless the text is the point of the image.
- **Nothing is published.** The tools make files in your ImagineArt library; you post them.
