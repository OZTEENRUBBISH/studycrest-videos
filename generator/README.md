# StudyCrest content generator

Makes the Problem → Fix reels, the simulations, the older "Spot the mistake" and tip-list reels, and the swipe posts for StudyCrest.
From 29 Nov 2026 every new reel and TikTok ad is a Problem → Fix reel (see that section) narrated by `voice.py` (see "Voice and sound").
From 9 Dec 2026 every new INSTAGRAM reel (@studycrestapp and @studycrestbusiness) is a Challenge reel (see "Challenge reels"); TikTok ads stay Problem → Fix.

## Make a new "Spot the mistake" reel (only when the owner asks; see Reel mix)
1. `sh setup.sh` (once per workspace).
2. Add an entry to `SPOTS` in `pilot.py`: a tag, an exam-style question, three lines of working with exactly one wrong line (`wrong` is its index), a hint, the corrected line (`fix`), the final answer (`final`) and `say_flag` (what the voice says when the mistake is flagged; keep it under 3.5 seconds). About half of all reels also get `intro=Q3(...)` and `intro_say=` (a pain question such as "Are you constantly losing marks to silly mistakes?").
3. Check the arithmetic by running it in Python. The wrong line must lead to the wrong third line, and the fix must lead to the final answer. The handwriting font has no √, π, σ or superscript minus, so avoid them.
4. `python3 pilot_audio.py wav puck <key>` (voice track and caption timings; it must print "all lines fit"). The voice name is
   ignored now: every script speaks through `voice.py`.
5. `python3 pilot.py render <key> silent/<key>.mp4`, then `python3 pilot_audio.py mux out <key>`.
6. Look at a few frames (`python3 pilot.py stills <key> 1 5 8 11 15`) before using it.
7. Make its cover: `python3 covers.py <key> ../queue/covers/<same file name as the reel>.jpg`. Every reel is published with its cover (`cover_url`).

Rules: StudyCrest name on screen from the first frame; the offer is "Try it free for 30 days. $0 for your first 30 days. Cancel before day 30 and you're never charged. Promo code in bio."; never invent statistics, testimonials or user numbers; subjects rotate through maths, physics, chemistry, nursing, engineering, law and business.

## Reel mix (owner's instruction, 12 Nov 2026)
Superseded for new reels on 29 Nov 2026: every new reel is a Problem → Fix reel (see "Problem → Fix reels"), and no
new tip-list reels are made. The rules below only describe the older reels still in the queue.

Fewer "Spot the mistake" reels, more tip lists in the style of the "5 ways to improve your study" post.
- `../queue/reel_kinds.json` gives the kind of every reel: `spot`, `feature` or `tips`.
- A `spot` reel may be published only if no `spot` reel was published on @studycrestapp today or on the previous
  3 days (look up each reel in `../posted.json` in `reel_kinds.json`). That works out at about two a week.
- Otherwise publish the lowest-numbered unposted `tips` or `feature` reel.
- When no unposted `tips` or `feature` reel is left, make a new tip-list reel (below). Do not make new spot reels
  unless the owner asks.

## Make a new tip-list reel
1. `sh setup.sh` (once per workspace).
2. Add an entry to `TIPS` in `tips.py`: `title` + `accent` (the cover line, e.g. "5 ways to stop" / "procrastinating"),
   `emo`, `sub`, `tag`, `intro_say`, `hook` (first line of the caption), `hashtags` (three topic hashtags) and 3 to 5
   tips made with `T(emoji, title, body, say, tag)`. `say` is the voice line; start it "One.", "Two." and so on, and
   write numbers as words. Use single emoji that the emoji font draws (check the frames).
3. Topic: a study, exam or student-life topic not used before (check the `TIPS` keys, `../posted.json` and the swipe
   posts in `posts2.py`); never repeat the tips of an earlier reel or post. Practical advice only: no statistics,
   research claims, testimonials or user numbers.
4. Exactly one tip is StudyCrest, with `tag=SC_TAG`, and it may only claim what the app does: checks every line of
   working as you write (tick, flag, hint), Test Predictor, Practice Questions. Vary which feature and which position.
5. `python3 tips.py make <key>` (narrated through `voice.py`). It must print "all lines fit"; it stops if a voice line is
   too long for the three caption rows or a tip does not fit its card, so shorten and run again.
6. `python3 tips.py stills <key>` and look at the sheet (`tips-<key>.jpg`): every card, the captions and the cover.
7. Copy `out/tips-<key>.mp4` to `../queue/reels/studycrest-<next number>-tips-<key>.mp4` and `out/tips-<key>.jpg` to
   `../queue/covers/` under the same name, add the caption printed by `python3 tips.py caption <key>` to
   `../queue/captions.json`, add the reel to `../queue/reel_kinds.json` as `tips`, commit and push.

## Make a new swipe post
Add a post to `POSTS` in `posts2.py` using `cover`, `point`, `salary`, `steps_slide`, `shot_slide`, `question` and `cta_slide`, then run `python3 posts2.py`. Slides are written to `posts2/<slug>/slide-N.jpg`. Any salary or other figure must come from an official source found by web search, with the source and date printed on the slide.

## Queue
Finished items wait in `../queue/reels` and `../queue/posts`. `../queue/captions.json` holds each caption. `../posted.json` records what has gone out.

## StudyCrest Business (@studycrestbusiness) swipe posts

Separate queue, separate log, separate look (editorial: photo cover, serif headlines, navy and paper).

- Posts are data: `generator/biz_posts.json` (slug -> slides + caption). Render with `python3 generator/biz.py [slug]`.
  Output goes to `queue/business/posts/<slug>/slide-N.jpg`. Captions: `queue/business/captions.json`. Log: `posted_business.json`.
- Slide types: `cover` (photo, kicker, title, sub), `role` (photo, title, 2 lines, stat, source), `concept`
  (formula, worked example, what it tells you), `mistake` (the slip / the fix), `working` (numbered working,
  optional reveal with `flag` and `fix`), `statement`, `app` (a real screen from `generator/app/`), `cta`.
  Words wrapped in *asterisks* in a title get the blue underline. `|` splits lines inside cards.
- Photos: only the files in `generator/biz_photos/` (free Unsplash-licence photos, listed in credits.json).
  New photos cannot be downloaded in a scheduled run, so reuse the library; do not use a photo with a
  recognisable face or a brand logo. Vary which photo goes on the cover.
- To make a new post: add an entry to biz_posts.json with the next number as the slug prefix, render it,
  LOOK at every slide (text must not overlap or run off the card), add the caption to
  queue/business/captions.json, commit and push.
- Content rules: business, finance, accounting, economics, marketing and management study topics only.
  Kinds to rotate: careers and pay, formulas/ratios explained, common exam slips, spot-the-mistake working,
  study method, a StudyCrest feature. Every number in a worked example must be checked by running the
  arithmetic. Every pay figure or statistic must come from an official source found by web search (for
  example the U.S. Bureau of Labor Statistics) with source and date on the slide. Never invent statistics,
  testimonials or user numbers. Only claim what StudyCrest does: checks every line of working as you
  write (tick, flag, hint), Test Predictor, Practice Questions. Every post ends with the `cta` slide and
  every caption keeps the offer wording (free for 30 days, promo code in the bio at @studycrestapp, $0
  for the first 30 days, never charged if cancelled before day 30). Do not copy another creator's post.

## TikTok (@studycrest)

Owner's instructions, 14 Nov 2026, changed 29 Nov 2026: present everything as solving a problem. Four videos a day, one every
6 hours, scheduled through Buffer (organization 6af52943363c789ae7ff8d6b, channel 6af80ae262b70b94b029534d).
Log: `../posted_tiktok.json`.

| Sydney slot | What goes out |
|---|---|
| 6:00am and 12:00pm | A **Problem → Fix ad** for StudyCrest (`fix` reels in `../queue/reels`; section "Problem → Fix reels"). |
| 12:00am and 6:00pm | A **simulation video** (below), told as a problem being solved. These exist to win views, likes and follows. |

- No tip-list ("5 ways to...") videos on TikTok at all, and never as a fallback for an ad slot.
- Never schedule a file already in `posted_tiktok.json`. A simulation slot with no finished simulation stays empty.
- When the unposted `fix` reels run out, make a new Problem → Fix reel with a problem and a subject different from the
  last two fix ads on TikTok. Never use anyone else's characters or brands and never imitate a named creator.
- Two runs a night share the work: claim before building (`"status": "making"` + `claimed_at` on the idea in
  `../queue/sims/ideas.json`, or an entry in the `making` list of `posted_tiktok.json`), push the claim at once, and
  never build something claimed less than 8 hours ago.
- The free Buffer plan allows 10 scheduled posts per channel, so keep at most 8 queued (the next two days).
- TikTok captions for simulations: the hook question, one line of what the viewer learns, "Follow for a new
  simulation every day", then 5 to 7 hashtags (#whatif #simulation #science #physics #studytok plus topic tags).
  No offer wording in the caption: the offer is already in the corner of the video.

## Covers (every TikTok video must have one)

Owner's instruction, 15 Nov 2026: no video may show as a blank or random tile on the profile, and covers must look
professional; they do not have to be a screenshot of the video. TikTok uses a frame of the video as the cover, so
the cover is baked in as the first 0.3 seconds and that is the file that gets scheduled.

- Simulations: `cd generator/sim && python3 cover.py make <page> <t> ../../queue/tiktok/covers/<file>.jpg "<KICKER>"
  "<title with *accent words* and | line breaks>"`. `<t>` is the most striking moment of the film (it is filmed
  clean, without captions or HUD). Kicker is "WHAT IF…" or the date and time of a real event. Title: the hook in 3 to
  4 short lines, the key words in `*yellow*`. LOOK at the cover: title readable at thumbnail size, nothing cut off,
  the middle of the frame (y 420 to 1400) holds everything because the profile grid crops top and bottom.
- Ads: use the reel's designed cover in `queue/covers/<file>.jpg` (make it first if missing).
- Bake: `python3 cover.py bake <video.mp4> <cover.jpg> ../../queue/tiktok/<file>.mp4`, check the first frames of the
  result show the cover, commit and push.
- Schedule `queue/tiktok/<file>.mp4` (never the file in `queue/sims` or `queue/reels`) and pass
  `metadata.thumbnailOffset: 100` on the video asset.

## Simulation videos (`sim/`)

Low-poly 3D "what if" and "second by second" simulations, 45 to 60 seconds, 1080x1920, 30 fps, narrated. Finished
examples: `sim/gravity.html` (What if gravity switched off for 5 seconds?) and `sim/chernobyl.html` (Chernobyl, second
by second). Each video is one HTML page that draws any moment of the film on request (`window.renderAt(t)`), filmed
frame by frame by headless Chrome.

Files: `sim/common.js` (the kit: people, palms, towers and whole city rows, clouds, sky, globe, arrows, the overlay
with the brand badge, HUD, captions, title and end card, and `makePost` for bloom and colour grade), `sim/render.py`
(stills and full render), `sim/vo.py` (the narrator, through `../voice.py`), `sim/audio_<name>.py` (narration + sound design),
`sim/cloud.html` shows a true-scale suburb drawn with instanced houses (thousands of buildings in three draw calls) and how to film the two halves of a video in parallel (`render.py video <name> 0 <mid>` and `<mid> <end>`, then `ffmpeg -f concat`, about halving the wait); a film with that much fine detail comes out over GitHub's 100 MB limit at crf 17, so re-encode the queue copy at crf 21. `sim/vendor` (three.js, with the `Reflector` add-on for a real mirror: see `sim/mirror.html`).

Make a new one:
1. Topic. A question or event with real science in it: gravity, electrons, radioactivity, pressure, light, the Sun,
   the Moon, the ocean, the body, famous disasters and experiments. Not used before (`../queue/sims/sims.json`).
2. Get the science right before anything else. Work the physics out from first principles and check every number
   by running the arithmetic; check every historical fact (times, names, figures) with a web search of primary or
   official sources, and keep the sources in `sims.json`. If a popular version of the story is wrong, say what
   really happens: that is the hook. Never state a figure you could not verify; say "around" when sources differ.
3. Script: told as a problem being solved (owner, 29 Nov 2026). The narration poses the problem to the viewer in the
   first second ("If gravity switched off for five seconds, how high would you float?"), works it out on screen step by
   step with the real numbers shown as they are spoken, gives the surprising answer, then one line that sums it up and
   "Follow for more." 100 to 140 spoken words in short lines of 4 to 10 words, second person, numbers as words
   (see "Voice and sound"). Tragedies are told plainly and respectfully: no jokes, no gore, no blame beyond the
   documented facts.
4. Time the lines (`voice.speak_lines`, as in `sim/audio_hammer.py`), lay out the timeline, then copy the closest example page and build the scenes from
   the kit. Rules for every frame: the StudyCrest badge with the offer stays in the top-left corner from the first
   frame to the end card; a HUD with a running clock or countdown; serif italic captions matching the narration;
   keep text out of the top 150 px, the bottom 380 px and the right 150 px (TikTok's own buttons). Fill the world:
   a real city, people, props, weather. Label anything exaggerated "not to scale".
5. `python3 render.py stills <name> t1 t2 ...` at 15 or more moments, including the busiest. LOOK at the sheet and
   fix overlaps, cut-off text, empty or ugly frames before any full render. `python3 audio_<name>.py` must print
   "all lines fit".
6. `python3 render.py video <name>` (about 3 to 4 seconds a frame, so over an hour: run it in the background and
   wait), then mux: `ffmpeg -i work/<name>-silent.mp4 -i work/<name>.wav -map 0:v -map 1:a -c:v copy -af
   loudnorm=I=-14.5:TP=-1.5:LRA=11 -ar 48000 -c:a aac -b:a 192k -shortest -movflags +faststart <out>.mp4`.
   Check with ffprobe (1080x1920, audio present, right length) and a frame sheet of the finished file.
7. Save as `../queue/sims/sim-<NN>-<name>.mp4`, add `{file, title, caption, sources}` to `../queue/sims/sims.json`,
   commit and push. `sim/work/` is scratch and is not committed.

## Voice and sound (`voice.py`, `soundlib.py`)

Owner's instruction, 9 Dec 2026: a more human, higher-quality voice, free (budget $0). The narrator is Google Gemini
TTS on the free Google AI Studio tier. Owner's instruction, 13 Dec 2026: make it more engaging, in the style of viral 3D
explainer shorts (Zack D Films style), then a more distinctive signature voice. The voice is `Algieba` (Max's pick, 13 Dec),
read with the style in `voice/gemini.json`: a calm, deadpan, matter-of-fact storyteller with a dry, slightly amused edge,
a tiny beat before the twist, then the twist said almost casually. That read is about 30% slower than the old voice, so
`voice.py` shortens long pauses inside a line and plays every Gemini line 1.15x faster (`speed` in gemini.json, pitch
kept); simulations still come out 45 to 60 s. It is an original Gemini voice: never clone or
imitate a real person's or creator's voice, and never use the "Zack D Films" voice copies on Fish Audio or similar sites
(fan-made copies of a real person, and their free plans forbid business use). Do not change voice or style unless Max asks.
The same narrator reads @studycrest, bedside.bay and startup.legacy (OZTEENRUBBISH/bedside-bay-videos kit/gvoice.py).
- The API key is NEVER stored in this public repo. Each scheduled run writes it to `~/.gemini_tts_key` (the scheduled
  task's prompt holds it); `voice.py` reads that file (or `~/.studycrest_gemini_key`, or GEMINI_API_KEY).
- Free tier: 10 requests a day per model (resets about 7pm Sydney), shared by every channel. A whole narration is ONE
  request; `voice.py` cuts it into lines (checking each cut with Whisper) and caches every answer in `voice/cache`, so
  re-rendering costs nothing. Order: gemini-3.8-flash-tts, then gemini-3.8-flash-lite-tts, then
  gemini-3.1-flash-tts-preview, then Kokoro. Say in every report which one read the video.
- `python3 voice.py sample <voice> ...` writes the challenge narration in each voice to `voice/sample-<voice>.wav`.
- The Kokoro notes below still apply whenever Gemini is not available.

Owner's instruction, 29 Nov 2026: the voice must be engaging, not dull. One narrator for every reel, ad and simulation.

- Write narration as short spoken lines of 4 to 10 words: questions and exclamations are fine, contractions, second
  person, numbers as words, symbols written the way they are said ("cos of x").
- `voice.speak_lines([(text, role), ...], out=..., at=[...])` returns a polished 48 kHz wav and each line's start and
  end time. Roles: `hook`, `explain`, `reveal` (one per video), `offer`. Each line is read on its own with Kokoro
  (blend am_puck 0.7 + am_fenrir 0.3; speed 1.18 to 1.22 for hook and offer, 1.12 to 1.16 for explain, 1.05 to 1.08 for
  the reveal), trimmed, spaced 0.12 to 0.35 s apart with the longest pause before the reveal, then the whole track goes
  through the ffmpeg polish chain in `voice.POLISH`.
- Upgraded voice: when `curl -sI --max-time 10 https://huggingface.co` succeeds, lines are read with Chatterbox
  (Resemble AI, MIT) prompted by `voice/ref.wav`. That clip is synthetic (the Kokoro blend), made once and reused so the
  voice never changes. Never clone a real person's voice. When huggingface.co cannot be reached, Kokoro is used.
- Every line is transcribed with sherpa-onnx Whisper base.en and compared with its text. `speak_lines` stops with
  "VOICE CHECK FAILED" for a Kokoro line that is not heard correctly: rewrite that line more simply and run again.
  Known trap: "StudyCrest" in the middle of a sentence before a verb is slurred; put the name at the end of the line
  or at the start of one ("Now every line gets checked by StudyCrest.").
  The check reads Whisper's short units as words ("8 km", "5 m", "28,000 km/h" match "eight kilometres", "five metres",
  "twenty-eight thousand kilometres an hour"), also "km/s", "m/s" and "cm", and "10 mg/kg" and "35mg" as "milligrams per kilogram" and "milligrams", reads "milliliters" as "millilitres" and "kg" as "kilograms", and accepts a one-word line that Whisper writes several times over ("Four."), "3360 mm" and "3.5 mm/month" as "millimetres" and "millimetres a month", and "sea water" for "seawater", "center" for "centre", and decimals before a short unit ("4.7 km"), a spoken sum written with "x" ("60 x 0.377"), and money with a size word ("$1.5 trillion" for "one point five trillion dollars"), and "$80 jacket" for "eighty dollar jacket"; "tons" for "tonnes" and "millimeter" for "millimetre", and "5.5 kWh" and "15 Wh" as "kilowatt-hours" and "watt-hours" (say "five point five", not "five and a half") (write "a centimetre", "one hundred" and "fifty droplets" so Whisper's "1 cm", "100" and "50" match); a failed line is cached in `voice/cache`, so delete its entry after fixing the check.
- `soundlib.py` holds the original sound: `music_bed` (a quiet bed), `whoosh` (each cut), `hit` (the mistake is
  flagged), `chime` (the fix), `pencil`, `tickfx`. Everything is synthesised here; never use copyrighted music.
  Bed and effects are ducked under the voice. Captions run word by word in time with the voice.

## Problem → Fix reels (`fix.py`)

Owner's instruction, 29 Nov 2026: every reel and every TikTok ad presents StudyCrest solving a real student problem.
The old tip-list reels and the old voice were dull and did not bring sign-ups.

Structure: 20 to 35 seconds, 1080x1920, 30 fps. Text stays out of the top 150 px, the bottom 380 px and the right
150 px (TikTok's own buttons).
1. 0-2 s, HOOK: the StudyCrest name and logo on screen from the very first frame, and the student's problem in one
   punchy line, said and shown. Never open with a greeting, the app name alone or a list title.
2. 2-7 s, THE PROBLEM made concrete: a real exam-style question and handwritten working with the slip in it, or the
   real situation (test on Friday and no practice paper; no idea what mark you need on the final).
3. 7-20 s, STUDYCREST SOLVES IT on screen: the line-by-line check flags the exact step, gives the hint and the fixed
   line; or "Still don't get it?" walks through a similar question; or Test Predictor writes and marks a practice test;
   or Practice Questions makes new questions from past papers; or the grade calculator shows the mark needed. The
   narration says in plain words what the app is doing while it happens.
4. 20-27 s, THE RESULT in one line.
5. Last seconds, OFFER: "Try StudyCrest free for 30 days. $0 for your first 30 days. Cancel before day 30 and you're
   never charged. Promo code in bio."

Make one (the line-by-line check kind):
1. Add an entry to `FIX` in `fix.py`: `tag`, `problem`, `subject`, the question `q`, three `lines` of working with one
   wrong line (`wrong`), `hint`, `fix`, `final`, the `hook` (three short lines), `cover` (the problem as the headline),
   the four `heads`, and the `script`: lines of `(spoken text, role, cue[, caption text])`. The cues `hook, q, w0, w2,
   doubt, scan, tick, flag, hint, fix, final, result` start each visual when its line is spoken; `+ OFFER` ends it.
2. Check every number by running the arithmetic. The handwriting font has no √, π, σ or superscript minus.
3. `python3 fix.py audio <key>` must print "all lines clear" and "all lines fit" (20 to 35 s, two caption rows).
4. `python3 fix.py stills <key>` and LOOK at `fix-<key>.jpg` (the pink guides mark TikTok's covered areas).
5. `python3 fix.py render <key>` and read the transcript of the finished audio that it prints.
6. Copy `out/fix-<key>.mp4` to `../queue/reels/studycrest-<next number>-fix-<key>.mp4`, make the cover with
   `python3 fix.py cover <key> ../queue/covers/<same name>.jpg`, add `python3 fix.py caption <key>` to
   `../queue/captions.json` and the reel to `../queue/reel_kinds.json` as `fix`, commit and push.

Rotate the problem (never the same one two ads running): silly slips losing marks; not knowing why an answer is wrong;
running out of practice questions; not knowing what will be on the test; not knowing the mark you need; leaving study
to the night before. Rotate subjects: maths, physics, chemistry, engineering, nursing dosage, law, accounting, finance,
economics. Only claim what StudyCrest really does. No statistics, testimonials, user numbers, "most students" claims
or guarantees.

The real-screen kind (`kind="screens"`, first one: `physics-test-predictor`, 30 Nov 2026) shows the situation on paper
(`notice`, with the `doubt` written across it) and then real screens from `app/` with the part being talked about ringed.
Its cues are `hook, q, doubt, scan, match, sections, timer, mark, result`, then `+ OFFER`; its caption body is the entry's
`body`. Say only what the screens show (Test Predictor: same number of questions and marks, new questions, a timer, sit it
with pen or keyboard, get it marked), and keep the "sample test" label on screen. The Practice Questions ad (`screen="pq"`,
`pq_frame`, 2 Dec 2026) uses the same cues with `app/pq.png` (your question, then the new one: same topic and skills, a new
situation, new numbers, a different thing to work out) and `app/check.png` on the `mark` cue; its paper is tagged with
`paper_tag`. A grade calculator ad still needs its own screens in `app/` and its own branch in `screens_frame`.

Made so far: `finance-interest` (silly slips), `physics-test-predictor` (what is on the test), `chemistry-molar-mass` (not knowing
why an answer is wrong: the answer key disagrees, the check flags the line and the hint says where to look; 1 Dec 2026),
`maths-pythagoras` (silly slips: the squares added when the hypotenuse was given; 1 Dec 2026),
`physics-practice-questions` (running out of practice questions: Practice Questions writes a new one from yours; 2 Dec 2026),
`nursing-tablets` (not knowing why an answer is wrong: milligrams divided by micrograms, the hint asks about the units; 2 Dec 2026),
`engineering-stress` (silly slips: the force left in kilonewtons, so the stress came out a thousand times too small; 3 Dec 2026),
`physics-night-before` (leaving study to the night before: Test Predictor's real screens again, told as one night left, sit one practice test tonight and get it marked; 3 Dec 2026),
`accounting-depreciation` (not knowing why an answer is wrong: the residual value left out of straight-line depreciation, the hint asks about it; 4 Dec 2026),
`economics-inflation` (silly slips: the rise in the price index divided by the new index instead of the old one, 4.8% where the answer is 5%; 5 Dec 2026),
`law-night-before` (leaving study to the night before: revising late with nobody to check the working, the line-by-line check flags 25% of the damages taken instead of 25% off; 5 Dec 2026),
`finance-compound` (not knowing why an answer is wrong: compound interest with the two years multiplied instead of used as the power, $4,200 where the answer is $2,205; 6 Dec 2026),
`maths-discriminant` (silly slips: the minus sign on c dropped in the discriminant, so 9 − 40 = −31 and "no solutions" where the answer is 9 + 40 = 49, two solutions; 6 Dec 2026),
`chemistry-night-before` (leaving study to the night before: only started tonight and racing through, the volume left in millilitres in n = c × V, 100 mol where the answer is 0.10 mol; 7 Dec 2026),
`physics-kinetic-energy` (not knowing why an answer is wrong: the speed left in km/h in the kinetic energy formula, 3,110,400 J where the answer is 240,000 J, the hint asks whether the speed is in m/s; 7 Dec 2026),
`nursing-drip-rate` (silly slips: the time left in hours in a drip rate, 1,500 drops a minute where the answer is 25; 8 Dec 2026),
`engineering-night-before` (leaving study to the night before: midnight, exam at nine, the current left in milliamps in V = I × R, 94,000 V where the answer is 94 V; 8 Dec 2026),
`economics-gdp-per-person` (not knowing why an answer is wrong: a trillion taken as a thousand million in GDP per person, $60 where the answer is $60,000, the hint asks how big a trillion is; 9 Dec 2026),
`accounting-markup` (silly slips: a 40% markup used as the whole number 40, $3,280 for an $80 jacket where the answer is $112, the hint asks what 40% is as a decimal; 9 Dec 2026),
`maths-night-before` (leaving study to the night before: exam in the morning and rushing, the depth of a tank left in centimetres, 240 m³ where the answer is 2.4 m³; 10 Dec 2026),
`chemistry-percent-yield` (not knowing why an answer is wrong: the two masses the wrong way round in a percentage yield, 125% where the answer is 80%, the hint asks which mass is the actual yield; 10 Dec 2026),
`physics-pressure` (silly slips: the area left in square centimetres in P = F ÷ A, 2 Pa where the answer is 20,000 Pa, the hint asks whether the area is in square metres; 11 Dec 2026),
`nursing-night-before` (leaving study to the night before: a dosage test tomorrow and rushing, the volume left in litres in a pump rate, 0.125 mL/h where the answer is 125 mL/h, the hint asks whether the volume is in mL; 11 Dec 2026),
`engineering-power` (not knowing why an answer is wrong: the time left in minutes in P = W ÷ t, 30,000 W where the answer key says 500 W, the hint asks whether the time is in seconds; 12 Dec 2026),
`finance-dividend-yield` (silly slips: a 50 cent dividend left in cents in a dividend yield, 250% where the answer is 2.5%, the hint asks whether the dividend is in dollars; 12 Dec 2026),
`accounting-night-before` (leaving study to the night before: exam tomorrow and only just started, the $50 selling price used as the contribution in a break-even, 240 units where the answer is 600, the hint asks whether $50 is the contribution per unit; 13 Dec 2026),
`maths-distance-minutes` (not knowing why an answer is wrong: the time left in minutes in distance = speed × time, 1,800 km where the answer key says 30 km, the hint asks whether the time is in hours; 13 Dec 2026),
`chemistry-gas-kelvin` (silly slips: the temperatures left in °C in V2 = V1 × T2 ÷ T1, 28.2 L where the answer is 8.0 L, the hint asks whether the temperatures are in kelvin; 14 Dec 2026),
`physics-wave-night-before` (leaving study to the night before: exam tomorrow and rushing, the frequency left in kilohertz in wavelength = speed ÷ frequency, 170 m where the answer is 0.17 m, the hint asks whether the frequency is in hertz; 14 Dec 2026),
`nursing-weight-grams` (not knowing why an answer is wrong: a newborn's weight left in grams in dose = mg per kg × weight, 35,000 mg where the answer key says 35 mg, the hint asks whether the weight is in kg; 15 Dec 2026),
`engineering-torque-cm` (silly slips: a 30 cm spanner left in centimetres in torque = F × d, 6,000 N m where the answer is 60 N m, the hint asks whether the distance is in metres; 15 Dec 2026),
`economics-night-before` (leaving study to the night before: exam tomorrow and still cramming, 600 thousand unemployed left beside a labour force of 12 million in an unemployment rate, 5,000% where the answer is 5%, the hint asks whether both numbers are in millions; 16 Dec 2026),
`finance-present-value` (not knowing why an answer is wrong: $1,100 due in a year multiplied by 1.1 instead of divided in a present value, $1,210 where the answer key says $1,000, the hint asks times or divided by; 16 Dec 2026),
`accounting-inventory-cents` (silly slips: the cost of 2,400 pens left in cents in an inventory value, $180,000 where the answer is $1,800, the hint asks whether the cost is in dollars; 17 Dec 2026),
`maths-map-scale-night-before` (leaving study to the night before: test tomorrow and rushing, a map scale of 500 m to the centimetre left in metres when the answer is wanted in km, 3,000 km between two towns where the answer is 3 km, the hint asks whether the scale is in km; 17 Dec 2026),
`chemistry-heat-kilograms` (not knowing why an answer is wrong: 2 kg of water left in kilograms in q = m × c × temperature rise with c per gram, 83.6 J where the answer key says 83,600 J, the hint asks whether the mass is in grams; 19 Dec 2026),
`physics-momentum-grams` (silly slips: a 150 g cricket ball left in grams in p = m × v, 3,000 kg m/s where the answer is 3 kg m/s, the hint asks whether the mass is in kilograms; 19 Dec 2026),
`nursing-syrup-night-before` (leaving study to the night before: dosage test tomorrow and only just started, a 0.5 g dose left in grams against a syrup of 250 mg in 5 mL, 0.01 mL where the answer is 10 mL, the hint asks whether the dose is in mg; 20 Dec 2026),
`engineering-density-volume` (not knowing why an answer is wrong: a 2,000 cm³ steel block left in cubic centimetres in mass = density × volume, 15,700,000 kg where the answer key says 15.7 kg, the hint asks whether the volume is in m³; 20 Dec 2026),
`economics-real-gdp` (silly slips: the × 100 dropped from real GDP = nominal ÷ deflator × 100, $4 billion where the answer is $400 billion, the hint asks where the × 100 went; 21 Dec 2026),
`physics-what-to-revise` (not knowing what will be on the test: Test Predictor's real screens again, told as six topics on the notice and no idea which to revise, sit the practice test, get it marked and see what needs work; 21 Dec 2026),
`maths-circle-diameter` (not knowing why an answer is wrong: a 10 m diameter used as the radius in the area of a circle, 314 m² where the answer key says 78.5 m², the hint asks whether 10 m is the radius; 22 Dec 2026),
`accounting-depreciation-months` (silly slips: the 5-year life of a van left in years when the depreciation for each month is asked, $6,000 a month where the answer is $500, the hint asks whether the life is in months; 22 Dec 2026),
`physics-more-practice` (running out of practice questions: Practice Questions' real screens again, told as a test on Friday and one revision sheet of eight questions, all done; it writes a new question from yours, then the working is checked line by line; 23 Dec 2026),
`finance-return-cost` (not knowing why an answer is wrong: the profit on shares bought for $2,000 and sold for $2,500 divided by the selling price, 20% where the answer key says 25%, the hint asks whether $2,500 is what you paid; 23 Dec 2026),
`chemistry-moles-milligrams` (silly slips: a 500 mg tablet left in milligrams in n = mass ÷ molar mass, 5 mol where the answer is 0.005 mol, the hint asks whether the mass is in grams; 24 Dec 2026),
`engineering-strain-night-before` (leaving study to the night before: exam tomorrow and rushing, a 1 mm stretch of a 2 m steel rod left in millimetres in strain = extension ÷ length, 0.5 where the answer is 0.0005, the hint asks whether the extension is in metres; 24 Dec 2026),
`nursing-daily-dose` (not knowing why an answer is wrong: a child's daily dose of 30 mg per kg × 20 kg multiplied by the 3 doses instead of divided, 1,800 mg where the answer key says 200 mg, the hint asks whether it is shared between the 3 doses; 25 Dec 2026),
`economics-exchange-rate` (silly slips: A$400 divided by the exchange rate of 0.80 instead of multiplied, US$500 where the answer is US$320, the hint asks times the rate or divided; 25 Dec 2026),
`maths-gradient-night-before` (leaving study to the night before: exam tomorrow and rushing, rise and run swapped in the gradient of the line through (1, 2) and (4, 11), 0.33 where the answer is 3, the hint asks whether the rise is on top; 26 Dec 2026),
`accounting-gst-included` (not knowing why an answer is wrong: 10% GST taken off a $220 price that already includes it, $22 where the answer key says $20, the hint asks whether $220 includes the GST; 26 Dec 2026).

## Challenge reels (`challenge.py`): every new Instagram reel from 9 Dec 2026

Owner's instruction, 9 Dec 2026: the Instagram reels must be more engaging, with better conversion from views to
sign-ups, and must tell people StudyCrest is free. Views fell after the switch to the calm 30-second Problem → Fix
reels (about 110 views a reel before, about 35 after), with no comments. The new format is a game the viewer plays:

- 0 s: the question and the student's working are already on screen, with a huge two-line hook and the StudyCrest
  badge (logo, name, FREE). Nothing fades in on the first frame.
- "Three seconds. Go!": a 3-second countdown with ticks; the lines are numbered; "Comment the line number".
- "Time's up! It's line two.": flash, StudyCrest's check sweeps down (ticks, then the flag on the slip), a small
  push-in on the wrong line; the hint says why; the fixed line and the right answer are written in green.
- "Comment below. Did you get it before StudyCrest?" (comments are what push a reel to new people).
- "Try StudyCrest free. Link in bio." with the end sheet: free study app; AI checks free for 30 days with code STUDY30.
- 13 to 22 s in total, dark navy, big type, word-by-word captions in yellow, readable with the sound off.

Make one:
1. Add an entry to `CH` in `challenge.py` (key `<subject>-<topic>`; for @studycrestbusiness start the key with `biz-`
   and use a business-degree subject). Fields: `tag`, `hook` (one of `HOOKS`), the question `q` (at most 3 lines on the
   card), three short `lines` of handwritten working with exactly one wrong line (`wrong`, 0-based; never the first
   line, so the formula is right and the slip is in the numbers), `hint` (why it's wrong, short), `fix`, `final`,
   `why`/`why_show` (spoken/shown reason, 4 to 10 words), `fix_say`/`fix_show` ("Fix it, and it's ..."),
   `result` (headline after the fix, e.g. `["*$112*,", "not $3,280."]`), `hook_caption`, `hashtags`.
2. The slip must be findable in 3 seconds by a student who knows the topic: one clear slip (units, a power, a sign,
   a percentage, a conversion), short lines that fit at 90 px. Check every number by running the arithmetic: the wrong
   line must give the wrong answer and the fix the right one. The handwriting font has no √, π, σ or superscript minus.
3. Rotate: never the same hook two reels running on an account; never the same subject two reels running. Subjects:
   maths, physics, chemistry, engineering, nursing dosage, accounting, finance, economics, statistics, law (numbers).
4. `python3 challenge.py audio <key>` must print "all lines fit" (it stops on a line the voice check cannot hear:
   rewrite it; "StudyCrest" goes at the end or the start of a spoken line, never before a verb).
5. `python3 challenge.py stills <key>` and LOOK at `ch-<key>.jpg`: nothing cut off, nothing over the pink lines,
   the countdown, the flag on the right line, the fix and the end sheet. Then `python3 challenge.py render <key>`
   and read the transcript (a garbled first word of a line can be the window catching the previous word; check
   the clean voice if in doubt).
6. Queue: @studycrestapp -> `../queue/reels/studycrest-<next number>-challenge-<key>.mp4`, cover with
   `python3 challenge.py cover <key> ../queue/covers/<same name>.jpg`, caption from `python3 challenge.py caption <key>`
   in `../queue/captions.json`, kind `challenge` in `../queue/reel_kinds.json`. @studycrestbusiness ->
   `../queue/business/reels|covers/sb-reel-<next number>-challenge-<topic>` and `../queue/business/captions.json`.
   Commit and push.

"Free" must stay exact (owner wants it said; the pricing page is the source): the StudyCrest app is free to use
(notes, documents, paper and subject tools, grade calculator, calendar, timer, sync; no card needed). AI checks,
Test Predictor and Practice Questions are Pro, free for the first 30 days with the code STUDY30. Never say or show
that the AI checking is free forever. No statistics, testimonials, user numbers or "most students" claims.

Made so far: `engineering-ohms` (milliamps used as amps; hook one-line), `accounting-markup` (40% used as 40; hook teacher), `biz-finance-percent-change` (divided by the new value, not the old; hook looks-right; @studycrestbusiness sb-reel-09), `nursing-tablets` (grams used as milligrams, 0.002 tablets vs 2; hook one-slip), `maths-equation` (6 subtracted instead of added: x = 2 vs x = 8; hook looks-right), `physics-speed` (45 minutes used as 45 hours: 2 km/h vs 120 km/h; hook one-line), `chemistry-concentration` (250 mL used as 250 L: 500 mol vs 0.5 mol; hook teacher), `statistics-mean` (sum of four scores divided by 5, not 4: 6.4 vs 8; hook one-slip), `finance-interest-months` (6 months used as 6 years: $3,600 vs $300; hook looks-right), `economics-real-interest` (inflation added instead of subtracted: 10% vs 4%; hook one-line), `physics-force-grams` (500 g used as 500 kg: 2000 N vs 2 N; hook teacher), `chemistry-moles` (molar mass divided by mass, 18 ÷ 36: 0.5 mol vs 2 mol; hook one-slip), `maths-order` (added before multiplying in 2 + 3 × 4: 20 vs 14; hook one-line), `accounting-breakeven` (cost added to the price instead of subtracted: 150 units vs 300; hook looks-right), `finance-discount` (25% off $80 taken off as $25: $55 vs $60; hook teacher), `engineering-efficiency` (input and output swapped, 500 ÷ 400: 125% vs 80%; hook one-slip), `statistics-median` (middle of the unsorted list taken as the median of 7, 3, 9, 5, 1: 9 vs 5; hook one-line), `physics-kinetic-energy` (speed not squared in 0.5 × m × v², 0.5 × 2 × 3: 3 J vs 9 J; hook looks-right), `maths-negative-square` (square of −3 left negative in x² − 4, −9 − 4: −13 vs 5; hook teacher), `nursing-infusion-rate` (1 L used as 1 mL, 1 ÷ 8: 0.125 mL/h vs 125 mL/h; hook one-slip), `chemistry-kelvin` (273 subtracted instead of added, 25 − 273: −248 K vs 298 K; hook one-line), `economics-elasticity` (price change put on top in PED, 10 ÷ 20: 0.5 vs 2; hook looks-right), `engineering-torque` (20 cm used as 20 m, 50 × 20: 1000 N m vs 10 N m; hook teacher), `statistics-range` (first score taken as the lowest in the range of 4, 9, 2, 7, 9 − 4: 5 vs 7; hook one-slip), `physics-acceleration` (starting speed not subtracted in a = (v − u) ÷ t, 30 ÷ 5: 6 m/s² vs 4 m/s²; hook one-line), `finance-interest-percent` (5% used as 5, not 0.05, 2000 × 5 × 3: $30,000 vs $300; hook looks-right), `accounting-equity` (liabilities added instead of subtracted in equity = assets − liabilities, 90,000 + 35,000: $125,000 vs $55,000; hook teacher), `maths-triangle-area` (the half left out of A = 0.5 × b × h, 10 × 6: 60 cm² vs 30 cm²; hook one-slip), `chemistry-density` (mass and volume swapped in density = mass ÷ volume, 30 ÷ 240: 0.125 g/cm³ vs 8 g/cm³; hook one-line), `nursing-dose-weight` (divided by the weight instead of multiplied in dose = mg per kg × weight, 15 ÷ 20: 0.75 mg vs 300 mg; hook looks-right), `statistics-probability` (divided by the blue marbles instead of the total in P(red) = red ÷ total, 2 ÷ 8: 0.25 vs 0.2; hook teacher), `engineering-power-loss` (the current not squared in P = I² × R, 2 × 10: 20 W vs 40 W; hook one-slip), `economics-revenue-cents` (50 cents used as 50 dollars in TR = P × Q, 50 × 400: $20,000 vs $200; hook one-line), `physics-power-minutes` (2 minutes used as 2 seconds in P = W ÷ t, 6000 ÷ 2: 3000 W vs 50 W; hook looks-right), `accounting-depreciation-residual` (residual value not taken off in D = (cost − residual) ÷ life, 12,000 ÷ 5: $2,400 vs $2,000 a year; hook teacher), `maths-perimeter` (only the length doubled in P = 2 × (l + w), 2 × 8 + 5: 21 cm vs 26 cm; hook one-slip), `chemistry-dilution` (the two volumes swapped in c2 = c1 × V1 ÷ V2, 2 × 200 ÷ 50: 8 mol/L vs 0.5 mol/L; hook one-line), `finance-profit-margin` (profit divided by the cost instead of the revenue in margin = profit ÷ revenue, 100 ÷ 400: 25% vs 20%; hook looks-right), `engineering-pressure` (force multiplied by the area instead of divided in P = F ÷ A, 600 × 2: 1200 Pa vs 300 Pa; hook teacher), `nursing-syrup-volume` (dose and stock swapped in vol = dose ÷ stock × 5 mL, 125 ÷ 250 × 5: 2.5 mL vs 10 mL; hook one-slip), `economics-multiplier` (the MPC not taken away from 1 in k = 1 ÷ (1 − MPC), 1 ÷ 0.8: 1.25 vs 5; hook one-line), `physics-work-cm` (40 cm used as 40 m in W = F × d, 25 × 40: 1000 J vs 10 J; hook looks-right), `statistics-z-score` (the mean not taken off in z = (x − mean) ÷ sd, 80 ÷ 5: 16 vs 3; hook teacher), `accounting-current-ratio` (assets and liabilities swapped in ratio = assets ÷ liabilities, 20,000 ÷ 50,000: 0.4 vs 2.5; hook one-slip), `maths-gradient` (the rise and the run swapped in m = rise ÷ run, 2 ÷ 8: 0.25 vs 4; hook one-line), `chemistry-percent-yield` (actual and theoretical yield swapped in yield = actual ÷ theoretical, 20 ÷ 16: 125% vs 80%; hook looks-right), `finance-rule-of-72` (8% used as 0.08 in years = 72 ÷ rate, 72 ÷ 0.08: 900 years vs 9 years; hook teacher).

## StudyCrest Business reels (owner's instruction, 15 Nov 2026: 2 reels + 1 swipe post a day)

@studycrestbusiness posts a reel at 6:00am, a swipe post at 11:45am and a reel at 4:45pm (Sydney).
- Reels wait in `queue/business/reels/sb-reel-NN-...mp4`, each with a cover of the same name in
  `queue/business/covers/` and a caption under the same name in `queue/business/captions.json`.
  Published reels are logged in `posted_business.json` with `"type": "reel"`.
- To make a new one: add a tip list to `TIPS` in `generator/tips.py` with a key starting `biz-`, following
  "Make a new tip-list reel" above (same rules: 3 to 5 tips, exactly one StudyCrest tip with `tag=SC_TAG`,
  no statistics or "most students" claims, look at the stills sheet). Topics: accounting, finance,
  economics, business statistics, marketing, management, HR, sports business, and business-degree study
  and exam technique; never repeat an earlier reel's topic or tips (check the `biz-` keys).
  Then copy `out/tips-<key>.mp4` and `.jpg` to `queue/business/reels|covers/sb-reel-<next number>-tips-<topic>`,
  and add the caption from `python3 tips.py caption <key>` to `queue/business/captions.json`, replacing
  "the promo code in our bio" with "the promo code in the bio at @studycrestapp". Commit and push.
- Owner's instruction, 29 Nov 2026: every business reel is now a Problem → Fix reel; tip-list reels are no longer
  published. Add an entry to `FIX` in `fix.py` with a key starting `biz-`, `biz=True` and a script ending in
  `+ OFFER_BIZ` (the offer names the bio at @studycrestapp on screen, in the voice and in the caption), on a
  business-degree problem, then follow "Problem → Fix reels" above. Queue it as
  `queue/business/reels|covers/sb-reel-<next number>-fix-<topic>` with `python3 fix.py caption <key>` in
  `queue/business/captions.json`. First one: `biz-econ-elasticity` (30 Nov 2026).
- Owner's instruction, 9 Dec 2026: business reels are now Challenge reels too (see "Challenge reels"), keys starting
  `biz-`, on business-degree problems.
