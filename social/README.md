# Track the Hacks: Instagram image posts

Two image formats for Instagram only, posted through Buffer by the midday and evening refresh runs. They are 1080×1350 (4:5) PNGs, drawn in code in the video style (see `../video/STYLE.md`): dark background, Anton/Inter type, red for the breach and green for "not affected". They never use photos, logos or AI pictures.

```
python3 social/make_post.py social/posts/<file>.json <scratch>/post
```
This writes `<slug>-1.png` … `<slug>-N.png`, `caption.txt` (caption + hashtags) and `contact.png` (all pages side by side, for the visual check). If it prints `WARNING: … overflows`, shorten the text and render again. Worked examples are in `examples/`.

## Breach card (`kind: "card"`)
- **When:** a refresh run has just added a NEW UK incidents row (not an update) with severity ≥ 3 that affects members of the public. One card per incident. Skip the organisation if it got a video or a card today.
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
- **When:** the evening run, on a day without an evening video, at most twice a week (count `social/posts/*-carousel-*.json` in the last 7 days). Pick a story that has built up over several days in the tracker (several rows, or one row updated several times, or a run of related warnings), UK-relevant first, and not carouselled in the last 14 days.
- **File:** `social/posts/YYYY-MM-DD-carousel-<topic>.json`, slug `tth-carousel-<topic>-YYYY-MM-DD`.
- **Slides:** 3–5 × `{chip?, text, source, motif}`. One sentence per slide (≤ ~22 words), each a fact from the CSVs with its source; colour 2–4 key words with `*…*`. Only the first slide has a `chip` (e.g. "AI-LINKED" only if the rows' `ai_link` is Confirmed, otherwise "UK BREACHES", "CYBER ATTACK" etc.). `motif` sets the drawn background: `lock`, `dots`, `lock-racks`, `racks`, `binary`, `blue` (use `blue` for a warning or advice slide).
- **Caption:** 2–3 sentences summing up the story. **Hashtags:** 4–5, incl. #cybersecurity and #UKnews where relevant.

## Editorial rules
Same as the videos: facts only from `data/` CSVs, the organisation named with what it said, AI only per `ai_link`, never leak-site or social-media claims, numbers as the source gives them. Always show trackthehacks.com (it is built in).

## Publishing
1. Render, then check `contact.png`: nothing cut off or overlapping, names spelt right (max 2 re-renders, shortening text).
2. Commit the JSON spec to `main` (author "Claude" <noreply@anthropic.com>).
3. On the `videos` branch (shallow clone, normal push, never force), add the PNGs and `<slug>.txt` (the caption). Delete files older than 7 days and update its README. Check each `https://raw.githubusercontent.com/johnnyhall81/track-the-hacks/videos/<file>.png` returns HTTP 200.
4. Buffer, organisation "My organization" `6b227141f6c6428e06467b7a`: `upload_asset` each PNG by URL (wait for `ready`), then one `create_post` on **Instagram only** (`6b227db4b77058c040e4c0ce`), `schedulingType` "automatic", `mode` "shareNow", `assets` = the images in order (`{image: {id, metadata: {altText}}}`; the alt text is the slide's text without the `*`), `metadata.instagram` = `{type "post", shouldShareToFeed true, isAiGenerated true}`, text = caption + "\n\nFull tracker and sources: link in bio\n\n" + hashtags.
5. A couple of minutes later, confirm with `list_posts` that it is `sent`.
