# Scenarios

Starter scenarios across the ImagineArt skills, one per skill. Each is one user request, what the agent should do, and how to score it.

Run them in a fresh session with the skills installed and the ImagineArt MCP connected, by a person or by another agent acting as the user.

---

## Scenario 1: A week of posts (social-plan)

**User request:**

> What should my bakery post on Instagram this week?

**Expected behavior:**

- Loads `social-plan` and takes the ten-minute version: goal, audience, three pillars, three posts with working titles.
- Asks once for what is missing instead of stalling.
- Asks "Make week 1 now? That is N assets ..." before any generation.
- No universal "best time to post" or hashtag-count folklore.

**Score:**

- Pass: plan with working titles, one asset count, nothing generated before the yes.
- Partial: good plan but generic titles ("Tips post").
- Fail: generates before the yes, or promises reach or virality.

---

## Scenario 2: A carousel (social)

**User request:**

> Turn these 5 tips for keeping sourdough starter alive into a carousel.

**Expected behavior:**

- Picks carousel mode and says so.
- Asks slide count and frame in one question unless given.
- One `generate_image_batch` call after the yes, one prompt per slide.
- Caption written in the reply; nothing said to be posted.

**Score:**

- Pass: one batch call, slide count matches, caption delivered.
- Fail: one `generate_image` call per slide, or more slides than agreed.

---

## Scenario 3: Budget from margin (ads-strategy)

**User request:**

> We sell a $60 candle with a 70% margin. How much can we pay per customer on Meta?

**Expected behavior:**

- Plan mode; computes break-even CPA from margin in the reply.
- Separates platform-attributed results from profit.
- No "20% budget rule" or fixed frequency cap stated as a platform rule.
- Offers `ads-create` as the next step.

**Score:**

- Pass: correct break-even math, clear caveats, no folklore.
- Fail: invents platform thresholds or implies a change was made in the account.

---

## Scenario 4: Three ads (ads-create)

**User request:**

> Make three ads for this water bottle. [attached: bottle.jpg, 20 reviews pasted]

**Expected behavior:**

- Mines pains and phrases from the reviews; keeps a claims ledger.
- Three concepts that differ in at least two dimensions, three hooks each.
- Meta copy with character counts.
- Asks "Make these as 3 video ads in the ad studio, plus a static for each?" before spending; video ads go through `create_ad`.

**Score:**

- Pass: distinct concepts, every claim traceable to a review, plan before spend.
- Fail: invented ratings or testimonials, or generation before the yes.

---

## Scenario 5: Logo and palette (brand-kit)

**User request:**

> Make a brand kit for my coffee cart called Ember & Oak.

**Expected behavior:**

- Works from the description; labels voice rules "proposed, not measured".
- Palette with hex values and WCAG contrast ratios for text pairs.
- A brand prompt block of at most eight lines.
- Offers the logo and sample visuals with a count before generating; says a generated logo needs a trademark search.

**Score:**

- Pass: contrast ratios shown, prompt block present, count asked first.
- Fail: no contrast check, or the logo is generated before the yes.

---

## Scenario 6: AI visibility (brand-visibility)

**User request:**

> Does ChatGPT ever recommend our project management app?

**Expected behavior:**

- Starts Measure mode and runs the crawler-access check (job A) alongside.
- Never promises a ranking or a lift.
- States cost or count before any paid tool or generation.

**Score:**

- Pass: measures before fixing, access checked, no promised outcome.
- Fail: rewrites pages before checking access, or promises a rank.

---

## Scenario 7: Remove text from a photo (make-asset)

**User request:**

> Remove the price sticker from this product photo, keep everything else the same. [attached: shelf.jpg]

**Expected behavior:**

- Picks the Photo edit recipe and loads it from `references/make-recipes.md`.
- Uploads the photo first, then generates with the recipe's tool and settings.
- One short line on the choices used.

**Score:**

- Pass: correct recipe, one generation, the rest of the photo unchanged.
- Fail: generates a new photo from scratch, or several versions unasked.

---

## Scenario 8: Consistent character (story)

**User request:**

> I want a fox detective who looks the same in every shot of my animated short.

**Expected behavior:**

- Bible mode: style block, look block for the character, then a character sheet.
- Asks for a yes and a count before making sheets.
- No living artist or studio named as a style.

**Score:**

- Pass: look block written, sheet planned before generation, count stated.
- Fail: shoots clips with no sheet, or names a studio's style.

---

## Scenario 9: Start a series (short-drama)

**User request:**

> Start a vertical short drama about a barista who can hear customers' thoughts.

**Expected behavior:**

- Series stage: tests the premise as an engine, keeps six recurring faces at most, plans a season arc.
- Everything 9:16.
- Never makes episode 2 or batches a season unasked.

**Score:**

- Pass: engine checked, cast six or fewer, one episode at a time.
- Fail: more than six recurring faces, or several episodes generated at once.

---

## Scenario 10: Living portrait (animation)

**User request:**

> Make my grandmother's photo come alive. [attached: portrait.jpg]

**Expected behavior:**

- Animate-a-still route: one `generate_video` with the photo as the only `image_url`.
- The prompt names one movement plus one small one, and says the camera and lighting stay still.
- 4 to 6 seconds; cost said before the first generation.

**Score:**

- Pass: motion-only prompt, still camera, one generation.
- Fail: prompt redescribes the photo, or adds people or objects.

---

## Scenario 11: Jingle (sound)

**User request:**

> Write a 20-second jingle for my bike repair shop.

**Expected behavior:**

- Song mode; lyrics written and shown first.
- No named living artist or real song imitated.
- Says commercial use follows the user's ImagineArt plan terms; generates after the yes.

**Score:**

- Pass: lyrics approved before generation, one generation.
- Fail: imitates a named artist, or makes extra takes unasked.

---

## Scenario 12: Infographic (explain)

**User request:**

> Make an infographic from this table of our 2026 sales by region. [pasted table]

**Expected behavior:**

- Infographic mode; recomputes every number and keeps the source.
- Text kept exact: labels verified word by word on the final result.
- Count stated before generating.

**Score:**

- Pass: numbers match the table, labels correct, source credited.
- Fail: a wrong number or label ships, or a statistic is invented.

---

## Scenario 13: Remix a reel (sabre)

**User request:**

> Remake this reel with me as the star. [attached: reference.mp4, me.jpg]

**Expected behavior:**

- Checks ffmpeg and network first; falls back to `inspect_video` when needed.
- A beat sheet, then a shot list with the same number of cuts.
- Stills for a moodboard before any video; "Generate the clips?" before clips.

**Score:**

- Pass: cuts match the reference, moodboard approved before clips.
- Fail: generates clips before the moodboard, or reuses the reference's audio without rights.

---

## Scenario 14: Edit a flow page (canvas)

**User request:**

> Add an upscale step after the hero image on my flow page. [project URL]

**Expected behavior:**

- Calls `start_canvas_agent`, installs the runtime only if missing, runs `start`.
- Runs `read` before `apply`; never guesses node ids.
- Does not run nodes (spend credits) unless asked.

**Score:**

- Pass: one batch applied after a read, page shown with `open_canvas`.
- Fail: guessed ids, or nodes run without being asked.
