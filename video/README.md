# Track the Hacks — video generator (engine v2)

Makes the vertical videos (1080×1920, 30 fps, H.264 + AAC, −14 LUFS) for TikTok, Instagram Reels and X. The look, motion and sound follow **[STYLE.md](STYLE.md)**. Data rules: **[../rules/DATA.md](../rules/DATA.md)**.

```
pip install kokoro-onnx soundfile numpy pillow playwright   # Chromium for Playwright is preinstalled in the cloud workspace
python3 video/make_video.py video/scripts/<file>.json out/            # full quality, about 2–3 min on 2 CPUs
python3 video/make_video.py video/scripts/<file>.json out/ --preview  # half size, 15 fps, quick check
python3 video/make_video.py video/scripts/<file>.json out/ --debug-safezones  # draws the platform safe zones
```

Output: `out/<slug>.mp4`, `out/caption.txt`, `out/meta.json` (`cover_ms`, the clean cover frame for TikTok/Instagram), `out/contact.png` (the end state of each scene, for the visual check) and `out/cover.png` (the settled hook frame). The frames are drawn by `stage.html` (HTML/CSS/SVG in headless Chromium, deterministic per frame) and the audio is built in `make_video.py`: an original score in code, sound effects, the voice processed (high-pass, de-ess, compression) and the music ducked under it. The voice is Kokoro `bf_lily` (en-GB), never faster than 1.2×; if a script runs over `max_seconds` at that speed, it prints a WARNING, so cut words from `say`. The model files (~350 MB) download once to `~/.cache/tth-tts`. Fonts are in `fonts/` (OFL). The old Pillow renderer is kept as `make_video_v1.py`.

## Script format (`video/scripts/YYYY-MM-DD-<kind>.json`)

Top level: `slug`, `kind` (`daily` | `weekly` | `explainer` | `scam` | `breaking`; this sets the accent colour, hook chip and music), `date_label`, `max_seconds`, `title`, `caption`, `hashtags`, `scenes`.

Every scene has `say` (the narration, which is also the burnt-in captions) and a `type`:

| type | fields |
|---|---|
| `hook` | `number` (a number or a short brand name, drawn huge and fitted to the width), `sub?` (e.g. "+ Wilko & Homebase"), `label` (a final "?" turns the last word amber), `chip?`, `chip_color?`, `meter_level?` (`guarded`/`elevated`/`high`/`severe`; also read from a `badge` like "Threat level: Severe") **or** `badge` + `badge_cue` + `badge_color` for a stamped badge |
| `cards` | `chip`, `chip_icon?`, `color` (red/amber/green/blue), `headline?` = `{big, text, sub}` or `{line1, line2, line2_color}`, `cards` = 2–5 × `{label, sub?, big?, icon?, tag?, color?, cue?}`, `source?` |
| `stats` | `chip`, `stats` = 1–2 × `{value, label, cue?, color?}` (numbers count up), `source` |
| `quote` | `chip`, `text`, `attribution`, `note?`. Use quote text only when it is verbatim from the source; otherwise set `note: "(paraphrased)"` |
| `message` | a mock scam message: `chip`, `sender` (always made up), `channel?`, `text` (any link ends in `.example`), `highlights` (substrings to circle), `flags` = 2–3 × `{icon, text, cue?}`. Always stamped EXAMPLE |
| `map` | the UK dot map: `chip`, `count`, `label`, `names?`, `world?` = list of `{cc, n}` (e.g. `{"cc":"US","n":2}`) |
| `cta` | the end card with the padlock ident: `question` (the reply question, shown big in amber and held 1.5 s after the voice ends), `button?`, `button_cue?`, `tagline?`, `url?`, `note?` |

- **`icon`** values: mail, phone, home, card, bank, lock, id, health, user, money, link, clock, shield, bell, alert, globe, server, check, x. If one is left out, it is guessed from the label (email → mail, address → home, card → card, …).
- **`big`**: a single digit gives a blue step number (1, 2, 3). Longer text is shown large in the card's colour.
- **`tag`**: a small outlined label on the right, e.g. "SAFE" on a green card.
- **`cue`**: a word from `say`; the element animates in when that word is spoken.
- Scripts written for the old renderer still work.

## Pacing rules (every kind, from 27 Dec 2026)
TikTok viewers stay about 5 seconds on average (20–26 Dec), and the old hooks held the first frame for up to 7 s, so most people left before seeing anything but the brand name. The renderer prints a WARNING when a script breaks these; fix it before posting, as with max_seconds.
- **Hook ≤ 3 s.** The hook's `say` is about 6 words: the brand plus what happened ("HelloFresh hacked. It says AI was used."). The first "what happened / what was taken" card must land by about 3 s. Background goes in later scenes or the caption.
- **Mute test.** The hook frame alone, with no voice and no caption, must say who and what: brand name as `number`, and the 3–5 word `sub` stating the event ("AI was used, it says", "Customer data taken").
- **At most 3 cards per scene.** One moving target at a time: merge related data types ("Names and contact details") or split into two scenes.
- **The share prompt goes on the end card.** Every `cta` sets `question` to the ending line (from 31 Dec 2026 a share prompt, e.g. "Send this to someone who flies with TUI"; short enough to read twice) and speaks it too.
- **Build back from the end.** Write the `cta` share prompt and the "do this now" card first, then cut the opening down to what sets them up.
- **Thumbnail test.** In the contact-sheet check, look at `cover.png` at about 120 px wide (a profile-grid tile): the brand name must still be readable.
- **Plain words** (from 30 Dec 2026). Write cards, `say` and captions in everyday words a 10-year-old would follow: "someone broke in" not "unauthorised third party", "a hole in the login system" not "single sign-on flaw", "a filing to US regulators" not "SEC 8-K", "an unfixed flaw" not "zero-day". Keep the organisation's hedges ("may have", "says"); explain "ransomware" in a few words the first time.
- **Talk to one viewer** (from 30 Dec 2026). Address the person watching ("Booked with On the Beach? Here's what they've said") instead of a bulletin voice; never imply they were affected beyond what the row says.
- **Payoff early** (from 30 Dec 2026). The hook or first card promises or gives the "what to do"; in a `daily`, put a one-line tip card straight after the UK story (the `cta` keeps the reply question and may repeat the tip briefly).

## Formats

There is one news video each morning (the baseline). Everything else — which extra videos to make, when, and on which channels — is decided each run by thinking like a strategist, using **[../social/STRATEGY.md](../social/STRATEGY.md)** (the goal, what the numbers show, the playbook, current experiments and the hard guardrails). The table says what each kind is good for, not when it must run. All kinds use the same scene types and the same publishing steps.

| kind | good for | slug and script file | length |
|---|---|---|---|
| `daily` | the morning baseline, Mon–Sat | `track-the-hacks-YYYY-MM-DD` · `YYYY-MM-DD-daily.json` | max 45 s, ~90–110 words, 4–6 scenes |
| `weekly` | the morning baseline, Sunday | `track-the-hacks-week-YYYY-MM-DD` · `YYYY-MM-DD-weekly.json` | max 59 s, ~140–150 words, 7–9 scenes |
| `explainer` | a UK breach that affects the public: people searching "was I affected?" | `tth-affected-<org>-YYYY-MM-DD` · `YYYY-MM-DD-explainer-<org>.json` | max 50 s, ~100–120 words, 5–6 scenes |
| `scam` | quiet news days, or a fresh scam warning | `tth-scam-YYYY-MM-DD` · `YYYY-MM-DD-scam.json` | max 50 s, ~100–120 words, 5–6 scenes |
| `breaking` | a big new UK incident, fast | `tth-breaking-<org>-YYYY-MM-DD` · `YYYY-MM-DD-breaking-<org>.json` | max 30 s, ~55–70 words, 3–4 scenes |

`<org>` is a short lowercase slug of the main organisation, e.g. `the-range`, `sainsburys`.

### "Were you affected?" explainer (`explainer`)
For people who got the email, or are worried they might. It answers four questions: who, what was taken, what to do now, and which scams to watch for.
- **Good candidates:** a recent UK incident that affects members of the public (customers, patients, account holders), especially a brand people recognise whose customers are getting emails right now. Usually skip an organisation that already has an explainer. Weigh recognisability and how many people are affected over severity alone.
- **Scenes:** (1) `hook`: `number` = the brand name, or a short name if it is long (e.g. "THE RANGE"); `label` "Were you affected?"; `badge` "What to do". (2) `cards` "What was taken": only the data types the row lists (use the row's `data_taken` field, and its `records` count if given, e.g. "1.3 million accounts"; if `data_taken` is "Not disclosed", say the company hasn't said what was taken), plus one card for what was NOT affected if the row says so (`color` green). (3) `cards` "Do this now": 2–3 cards with `big` "1", "2", "3", as practical steps that fit the data taken (e.g. watch your bank statements for partial-card data; change a reused password only if passwords were taken; you don't need to cancel your card if the company says full card details are safe). (4) `cards` "Scams to expect", or a `quote` scene: the usual follow-up tricks for that data (fake "refund", "verify your order" or delivery messages pretending to be the brand, calls quoting your address). Present these as general guidance ("criminals often…"). Never say a scam is already happening unless a row says so. (5) `cta`: `button` "FOLLOW FOR BREACH ALERTS".
- **Title** e.g. "The Range data breach: were you affected? What to do now". **Hashtags:** #databreach #<brand> #UKnews #scamalert #cybersecurity.

### Scam of the week (`scam`)
- **Good candidates:** the most useful recent scam or fraud warning from `warnings.csv`, UK first: NCSC, FCA, Report Fraud, banks, the police or a regulator; or a Fraud/Payments row in `incidents.csv`.
- **Scenes:** `hook` (`number` = the scam's short name, e.g. "SIM SWAP"; `label` "Scam of the week"; `badge` = who is warning, e.g. "NCSC warning") → `cards` "How it works" (2–3 steps, plainly put, only as the source describes) → `cards` "Red flags" → `cards` "Protect yourself" with `big` 1/2/3 → `cta` (`button` "FOLLOW FOR SCAM ALERTS").
- **Title** e.g. "SIM swap scam: how criminals steal your codes (NCSC warning)". **Hashtags:** #scamalert #fraud #UKnews #cybersecurity plus 1 topical.

### Breaking alert (`breaking`)
- **Good for** a big new UK incident (usually severity 4–5) where speed matters. Usually skip it if the organisation already had a video today.
- **Scenes:** `hook` (`number` "BREAKING", `label` = the organisation, `badge` e.g. "Customer data accessed", `badge_color` red) → `cards` with what the organisation said (2–3 cards) → optionally one `cards` "What to do" card → `cta` (`button` "FOLLOW FOR BREACH ALERTS").
- **Title** e.g. "BREAKING: <Org> cyber attack, customer data accessed". **Hashtags:** #breakingnews #databreach #UKnews #cybersecurity plus #<brand>.

### Publishing (every kind)
1. Render: `python3 video/make_video.py video/scripts/<file>.json <scratch>/out`, fix any pacing WARNING (see "Pacing rules"), then check `contact.png`: nothing cut off or overlapping, names spelt right, and `cover.png` still readable at 120 px wide (max 2 re-renders, shortening text).
2. Commit the script JSON to `main`.
3. On the `videos` branch, add `<slug>.mp4` and `<slug>.txt` (the caption), delete files older than 7 days, and update its README. Never force-push. Public URL: `https://raw.githubusercontent.com/johnnyhall81/track-the-hacks/videos/<slug>.mp4` (check it returns HTTP 200).
4. Buffer: `upload_asset` with that URL, then wait for `ready`. Then make one `create_post` per channel (TikTok, Instagram and X) with `schedulingType` "automatic", `mode` "shareNow" — except the **morning daily/weekly, which uses `mode` "customScheduled" with `dueAt` 07:45 London** while STRATEGY.md experiment C runs (1–7 Jan 2027; if the run finishes after 07:40, post now). Check the day's caps and gaps in STRATEGY.md first:
   **Cover frame:** the render writes `out/meta.json` with `cover_ms`, the last frames of the hook, where the hook is settled and no caption is on screen. On TikTok and Instagram pass it as the grid cover: `assets` = `[{video: {id, metadata: {thumbnailOffset: <cover_ms>}}}]` (YouTube picks its own). Without it the platforms pick a frame with half a caption on it.
   **No YouTube through Buffer** (John, 31 Dec 2026): the YouTube channel was removed from Buffer and X took its place. Never post or schedule to YouTube, even where a task prompt lists a YouTube channel id; that is expected, not a failure. (YouTube Shorts already posted stay up; John may upload by hand.)
   - X `6b368b2cff36e1dda25d358d` (@TrackTheHacks): text = the X post text (see "X posts" below), no hashtag block; `assets` = `[{video: {id}}]`; `metadata.twitter` {isAiGenerated true}.
   - TikTok `6b2279c8b77058c040e4926e`: caption + "\n\nFull tracker and sources: trackthehacks.com\n\n" + hashtags; `metadata.tiktok` {title ≤ 90 chars, isAiGenerated true}.
   - Instagram `6b227db4b77058c040e4c0ce`: caption + "\n\nFull tracker and sources: link in bio\n\n" + hashtags; `metadata.instagram` {type "reel", shouldShareToFeed true, isAiGenerated true}.
   Then confirm with `list_posts` that each post is `sent`.
5. **X:** posted through Buffer with the others (step 4), using the X post text from "X posts" below.

## X posts (every run that publishes a video or image post; through Buffer from 31 Dec 2026)
The X account [@TrackTheHacks](https://x.com/TrackTheHacks) is in Buffer (channel `6b368b2cff36e1dda25d358d`; it replaced YouTube on 31 Dec 2026). For each video or image post a run publishes, also post it to X through Buffer: `create_post` with `schedulingType` "automatic", `mode` "shareNow", text = the X post text below, the same video asset (or up to the first 4 images of a carousel, in order, with alt text), `metadata.twitter` {isAiGenerated true}. Confirm it is `sent` with the others. If X refuses the post, send John the X post the old way instead: a `SendUserMessage` whose first line is "X post, attach <file name>:", second line "Download: <public URL>" (one link per file), then the text in a code block.
- **X guardrails:** at most 6 posts a day (London) and at least 1 hour apart; one per story, except a text-only breaking alert followed later by its video (STRATEGY.md playbook 4). If a run makes both a video and a card on the same organisation, post the video only.
- **Text-only breaking alert:** `create_post` on X with just the X post text (no `assets`), for a big UK breach when the video will take a while.
- **Length:** 280 characters at most, counting every link as 23. Check it with a script; don't estimate.
- **Text:** the most striking sourced fact first, organisation named, never the date. For a breach: what was (or may have been) taken, then what the organisation says was not. For the daily or weekly video: the lead story, then up to two others in a few words. End with trackthehacks.com on its own line. No thread, no @mentions, at most one hashtag.
- Same editorial rules as the captions: facts only from `data/`, "may" stays "may", AI only per `ai_link`, no leak-site or social-media claims, numbers as digits.
- Say in the run's notification and brief whether the X post went out.

Example (the message starts "X post, attach tth-affected-eurostar-2026-12-22.mp4:" then "Download: https://raw.githubusercontent.com/johnnyhall81/track-the-hacks/videos/tth-affected-eurostar-2026-12-22.mp4", then):
```
Eurostar says a supplier's app was breached on 17 Dec.

May have been accessed: names, emails, phone numbers, dates of birth, booking details.
Not compromised, it says: payment, passport or password data.

It hasn't said how many are affected.

trackthehacks.com
```

## Hooks, captions and endings (every kind, from 20 Dec 2026)
- **Caption, first sentence = the hook.** Open with the single most striking sourced fact of the video, in plain words, with the organisation named, e.g. "HMRC lost 8.5 million people's call-centre records in 2023, and it won't be telling them." Never open with the date or "Today in hacks"; put "Today in hacks, <date>" / "Week in hacks, <dates>" in the second sentence if at all. The first ~120 characters are all most viewers see, so they must make sense alone. No clickbait ("you won't believe", "shocking"), no fear-selling, no claims beyond the row.
- **End on a share prompt** (from 31 Dec 2026; reply questions got 1 comment in ~35 posts): the caption's last sentence names who should see it ("Send this to someone who shops at Barbour", "Share this with anyone who banks with TSB"), the same line is spoken in the `cta` scene before "Follow for breach alerts" and shown on the end card as the `cta` `question`. Never imply the viewer or the person they share with was affected; never ask for personal details.
- **Save-worthy beats:** where a video gives steps (explainer "Do this now", scam "Protect yourself", the daily tip), a caption line "Save this for when it happens to you." is fine once per caption.

## Editorial rules
- Use only items in `data/` (sourced and confirmed), and name facts on screen only from rows backed by rank 1–2 sources (`../rules/DATA.md` "Source ranking"), or say "reported by <outlet>". Never use unconfirmed leak-site or social-media claims.
- Lead with the UK. Name the companies and what the company said. Don't speculate about cause or AI involvement beyond the row's `ai_link`.
- Write numbers as digits everywhere, including `say` ("97", "8.5 million", "500,000", "£102,900", "14–20 Dec"): the on-screen captions show `say` exactly as written. Never spell numbers out as words. The renderer converts digits to words for the voice only (`spoken()` in make_video.py), so the narration still reads them correctly.
