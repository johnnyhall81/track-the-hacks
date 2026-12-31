# Track the Hacks: image posts (TikTok and X)

Three image formats, posted through Buffer to TikTok (as a TikTok photo post) and X (first 4 images). Not to Instagram since 31 Dec 2026: image posts reached ~20 people there, so Instagram is video only (STRATEGY.md playbook 2). Whether and when to use one is a strategy call made each run with **[STRATEGY.md](STRATEGY.md)** (goal, numbers, playbook, experiments, guardrails); the "When" lines below say what each format is good for, not a schedule. Since 31 Dec 2026 image posts go to TikTok and X only (Instagram is video only, STRATEGY.md playbook 2). Image posts went to Instagram only until 20 Dec 2026; TikTok was added because photo carousels there earn saves and shares without depending on watch time. They are 1080×1350 (4:5) PNGs, drawn in code in the video style (see `../video/STYLE.md`): dark background, Anton/Inter type, red for the breach and green for "not affected". They never use photos, logos or AI pictures.

```
python3 social/make_post.py social/posts/<file>.json <scratch>/post
```
This writes `<slug>-1.png` … `<slug>-N.png`, `caption.txt` (caption + hashtags) and `contact.png` (all pages side by side, for the visual check). If it prints `WARNING: … overflows`, shorten the text and render again. Worked examples are in `examples/`.

## Breach card (`kind: "card"`)
- **Good for:** a new UK incident that affects members of the public, as a quick at-a-glance summary (note in STRATEGY.md: single cards have reached few people on Instagram so far, so prefer a video unless there's a reason).
- **File:** `social/posts/YYYY-MM-DD-card-<org>.json`, slug `tth-card-<org>-YYYY-MM-DD`.
- **Fields:** `date_label` (the row's date, e.g. "15 DEC 2026"), `card` = `{chip, name, sub?, lead, cards, safe?, source, note?}`.
  - `chip`: "UK DATA BREACH", "UK CYBER ATTACK" (disruption, no data stated) or "UK SUPPLIER BREACH".
  - `name`: the organisation's short name (fitted to the width automatically). `sub`: which service or site, if the row says.
  - `lead`: one sentence; wrap the key words in `*…*` to colour them red. Keep "may" if the source says "may".
  - `cards`: only the data types in the row's `data_taken`, in plain words (e.g. "Partial card numbers"), 0–6 of them. If `data_taken` is "Not disclosed", leave `cards` empty and say in `lead` that the company hasn't said what was taken.
  - `safe`: what the row says was NOT affected (shown in green), else leave it out.
  - `source`: the row's source. `note`: one short extra fact from the row (optional).
- **Caption:** 2–3 plain sentences: who, what the company said was and wasn't taken, then general guidance worded as such ("criminals often…"). **Hashtags:** #databreach #<Brand> #UKnews #cybersecurity.

## Story carousel (`kind: "carousel"`)
- **Good for:** a story that has built up over several days in the tracker (several rows, or one row updated several times, or a run of related warnings), UK-relevant first.
- **File:** `social/posts/YYYY-MM-DD-carousel-<topic>.json`, slug `tth-carousel-<topic>-YYYY-MM-DD`.
- **Slides:** 3–5 × `{chip?, text, source, motif}`. One sentence per slide (≤ ~22 words), each a fact from the CSVs with its source; colour 2–4 key words with `*…*`. Only the first slide has a `chip` (e.g. "AI-LINKED" only if the rows' `ai_link` is Confirmed, otherwise "UK BREACHES", "CYBER ATTACK" etc.). `motif` sets the drawn background: `lock`, `dots`, `lock-racks`, `racks`, `binary`, `blue` (use `blue` for a warning or advice slide).
- **Caption:** 2–3 sentences summing up the story. **Hashtags:** 4–5, incl. #cybersecurity and #UKnews where relevant.

## Alarm bells (`kind: "carousel"`, tech leaders' warnings)
- **Good for:** a new, striking warning about AI or cyber attacks from a top tech leader (see STRATEGY.md playbook 14), with other recent warnings from `warnings.csv` for context.
- **File:** `social/posts/YYYY-MM-DD-carousel-<topic>.json`, slug `tth-carousel-<topic>-YYYY-MM-DD`. Example: `posts/2026-12-31-carousel-ai-warnings.json`.
- **Slides:** 5–8. Slide 1: `chip` "AI WARNINGS" (or "CYBER WARNING"), the leader's name and job title and what they said in one line. Then one warning per slide, a quote only where the `warnings.csv` row (or its source) has the exact words, otherwise "(paraphrased)" in `source`. Last slide `motif` "blue". The leader must be in `warnings.csv` before posting.
- **Caption:** the most alarming sourced line first, then who else has warned, then "Every warning is logged with its source at trackthehacks.com.", then a share prompt ("Send this to someone who uses AI at work"). **Hashtags:** #AI #cybersecurity #UKnews plus 1–2 (e.g. the company, #AIsafety).

## Save-this guide (`kind: "carousel"`, a checklist)
- **What:** a "save this for when it happens to you" checklist taken from one of the site's What-to-do guides (`what-to-do/<slug>/index.html`: breach-email, card-details, bank-details-ni, passwords, booking-order-address, bank-down, be-ready). Utility posts like this earn far more saves than news, and saves drive reach.
- **Good for:** the guide that fits the week's biggest UK breaches (e.g. card-details after a card breach), on any day it's useful; avoid repeating a guide that went out in the last 7 days.
- **File:** `social/posts/YYYY-MM-DD-guide-<guide-slug>.json`, slug `tth-guide-<guide-slug>-YYYY-MM-DD`. Example: `posts/2026-12-20-guide-breach-email.json`.
- **Slides:** 5–6. Slide 1 has `chip` "SAVE THIS" and the problem as a question ("Got a … email? Here's what to do, in 5 steps."). Then one numbered step per slide ("1. …"), each a step the guide gives, worded as the guide words it, with the guide's official source (NCSC, GOV.UK, FCA, ICO…) as `source`. Last slide: how to report or get help (numbers and addresses exactly as the guide gives them), `motif` "blue". No invented tips, no products.
- **Caption:** hook first (one sourced fact from the CSVs that makes the guide timely, e.g. how many UK brands warned customers this month), then "Here are N steps…, from <sources> guidance.", then "Save this for when it happens to you.", then a share prompt. **Hashtags:** #databreach or #scamalert, #UKnews, #cybersecurity plus 1–2 topical.

## Captions (all formats)
Follow the video rules in `../video/README.md` ("Hooks, captions and endings"): the first sentence is the most striking sourced fact, never a date; the last sentence is a share prompt naming who should see it (from 31 Dec 2026, replacing reply questions), never asking for personal details.

## Editorial rules
Same as the videos: facts only from `data/` CSVs, the organisation named with what it said, AI only per `ai_link`, never leak-site or social-media claims, numbers as the source gives them. Always show trackthehacks.com (it is built in).

## Publishing
1. Render, then check `contact.png`: nothing cut off or overlapping, names spelt right (max 2 re-renders, shortening text).
2. Commit the JSON spec to `main` (author "Claude" <noreply@anthropic.com>).
3. On the `videos` branch (shallow clone, normal push, never force), add the PNGs and `<slug>.txt` (the caption). Delete files older than 7 days and update its README. Check each `https://raw.githubusercontent.com/johnnyhall81/track-the-hacks/videos/<file>.png` returns HTTP 200.
4. Buffer, organisation "My organization" `6b227141f6c6428e06467b7a`: `upload_asset` each PNG by URL (wait for `ready`), then `create_post` calls (TikTok and X), `schedulingType` "automatic", `mode` "shareNow", `assets` = the images in order (`{image: {id, metadata: {altText}}}`; the alt text is the slide's text without the `*`):
   - **Instagram:** not used for image posts (video only since 31 Dec 2026). If John asks for one: `6b227db4b77058c040e4c0ce`, `metadata.instagram` = `{type "post", shouldShareToFeed true, isAiGenerated true}`, text = caption + "\n\nFull tracker and sources: link in bio\n\n" + hashtags.
   - **TikTok** `6b2279c8b77058c040e4926e` (photo post): `metadata.tiktok` = `{title (≤ 90 chars, the hook in short), isAiGenerated true}`, text = caption + "\n\nFull tracker and sources: trackthehacks.com\n\n" + hashtags. If TikTok refuses the post (e.g. the image size or count), note the error and carry on; Instagram still counts.
5. A couple of minutes later, confirm with `list_posts` that each is `sent`.
6. **X:** also post it to X through Buffer (channel `6b368b2cff36e1dda25d358d`), with the X post text and the first 4 images at most, following "X posts" in `../video/README.md`.
