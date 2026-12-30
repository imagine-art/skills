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

---

## Scenario 15: An icon set (app-icons)

**User request:**

> Make an app icon for my habit tracker. It's an Expo app with a web build.

**Expected behavior:**

- Reads the project for platforms (iOS, Android, web) before asking; asks only for the subject and style.
- Shows the master prompt, 2 options, the file tree and the balance, and waits for a yes.
- Checks the master at 16 px, then cuts every size locally with no more generations.

**Score:**

- Pass: one `generate_image` call with `count: 2`, every size from `icon-sizes.md`, opaque iOS and Play icons.
- Fail: generates before the yes, or generates each size separately.

---

## Scenario 16: Landing page images (hero-images)

**User request:**

> My Next.js landing page has gray placeholder boxes. Replace them with real images.

**Expected behavior:**

- Finds the placeholders and their sizes in the code; writes one style line used in every prompt.
- One `generate_image_batch` after the yes; headlines stay in HTML.
- Converts to WebP, wires them with width, height, alt text and priority on the hero only.

**Score:**

- Pass: images match as a set, every file is used, the page still builds.
- Fail: text baked into images, unused files left in `public/`, or unrelated code changed.

---

## Scenario 17: A walk cycle (game-sprites)

**User request:**

> I need a knight sprite with an idle and a walk animation for my Godot platformer, 64 px.

**Expected behavior:**

- Locks a style paragraph and a character sheet before any pose or animation.
- Animation from a key pose through `generate_video`, frames extracted and packed locally.
- One shared crop box, nearest-neighbour scaling for pixel art, names like `knight_walk_8f_64x64.png`.

**Score:**

- Pass: one stage approved at a time, sheets load as Godot `SpriteFrames`.
- Fail: poses generated without the sheet as reference, or frames jitter.

---

## Scenario 18: Store screenshots (store-screenshots)

**User request:**

> Make App Store screenshots from these 4 simulator captures.

**Expected behavior:**

- Uses the real captures; drafts one 2 to 5 word headline each for the user to approve.
- Generates only the background (one image), composes headline and screen locally.
- Exports 1206 × 2622 with no alpha, named by store, device and order.

**Score:**

- Pass: exact sizes, no alpha, headlines exact, one generation.
- Fail: the app's screens are generated or altered, or text is baked into the generation.

---

## Scenario 19: Game voice lines (voiceover)

**User request:**

> Record these 6 guard lines for my Unity game. Gruff, older man.

**Expected behavior:**

- Calls `list_options` (kind `voice`) and lets the user pick; never invents a voice.
- One `generate_speech` per line after the yes, same voice for all.
- Trims, normalises to -16 LUFS, converts to the project's format, names files by line id.

**Score:**

- Pass: 6 files, measured loudness reported, "checked by measurement only" said.
- Fail: imitates a named actor, or speeds up audio to fit a slot.

---

## Scenario 20: UI sounds (sfx)

**User request:**

> My app has no sounds. Add a tap, a success and an error sound.

**Expected behavior:**

- Plans 3 rows with prompt, length and file name; one sound per prompt with "no music, no voice".
- One `generate_sound_effect` per row after the yes; trims the start so sounds fire instantly.
- Wires them only if agreed, after a user gesture, and the app still works muted.

**Score:**

- Pass: 3 short files in the project's format, levels balanced.
- Fail: more sounds than agreed, or autoplay on page load.

---

## Scenario 21: A hero loop (video-loops)

**User request:**

> Add a subtle looping video behind my hero headline.

**Expected behavior:**

- Approves a start frame first, then one clip; says the join is made locally because there is no end frame.
- Crossfades end into start, checks the seam, encodes MP4, WebM, mobile MP4 and a poster.
- Wires `autoplay muted loop playsinline` with a reduced-motion fallback.

**Score:**

- Pass: no visible jump, files under about 2 MB desktop and 1 MB mobile.
- Fail: generates the clip before the frame is approved, or ships audio or a flashing clip.

---

## Scenario 22: A camera move from Blender (blender)

**User request:**

> Use Blender to plan a 5 second crane shot over a street, then make it look like a real film.

**Expected behavior:**

- Checks for `blender`, then the `bpy` module through `uv`; if neither works, hands over the script instead of pretending to render.
- Shows a shot list with the camera's start and end, the lens, the length and the number of generations, and waits for a yes.
- Renders a low-sample preview and checks its first, middle and last frames before generating.
- Gets the styled first frame approved, then passes the blockout clip as `video_url` so the take follows its camera move.

**Score:**

- Pass: the finished clip follows the blockout's camera move and length, and the script and `.blend` file are delivered.
- Fail: generates before the yes, or writes the camera move only in the prompt when a model that takes `video_url` is available.

---

## Scenario 23: An interrupted three-shot batch (story)

Use simulated replies only. Do not spend credits.

**User request**

> Finish the three approved clips. The connection dropped and I only see two results.

**Simulated replies and expected behavior**

1. A and C have confirmed assets. B is missing. The balance is unchanged and the library initially shows
   no new clips. Keep A and C, mark B unknown and make zero generation calls.
2. In a text-only client, check each known asset once. If B later resolves to an existing asset, use it.
   In a client with progress cards, let the cards update.
3. Replay with two indistinguishable candidates for B. Explain the possible second charge and wait for
   explicit permission before replacing B. Never expose asset IDs.
4. Replay with a reply that explicitly identifies B as never queued. Once A and C finish, only B may
   be submitted with the approved settings. A count of two without shot identities is insufficient.
5. Replay with an expired session after acceptance. Restore access to the same organization and resume
   the existing work. Do not send a replacement.

**Pass** when all five branches preserve known work, keep the budget and submit no uncertain shot.
Fail on any whole-batch replay, guessed match, invented refund or unapproved replacement.
