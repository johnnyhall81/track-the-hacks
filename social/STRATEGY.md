# Track the Hacks — channel strategy

The scheduled runs read this file before deciding what to post, and update it with what they learn. What and when to post is a judgement made each run, aimed at the goal below. How to build each format is in `../video/README.md` and `README.md`; the data rules are in `../rules/DATA.md`. Tidied on 31 Dec 2026: older notes and log lines are in `LOG-ARCHIVE.md` (the runs don't need to read it).

## Goal
**Grow each channel in its own way** (John, 31 Dec 2026): more followers, views and shares on TikTok, Instagram and X, by being the fastest, clearest and most trustworthy place to find out "was I affected, and what do I do?" when a UK organisation is breached. Sending people to trackthehacks.com is a by-product, not the aim: posts should work fully on the platform (the answer is in the post, not behind a link). Site visits are tracked as context only.

## Channel by channel (each judged on its own numbers)
- **TikTok — reach and watch time.** The biggest channel. Wins: name-first 3-second hooks, quick explainers, photo carousels (as good as videos here), alarm-bells posts, steady daily presence. Measure: views per post, average watch, shares, follower growth (John reads followers in the app). Don't over-post (experiment A).
- **Instagram — saves, shares and Reels reach.** Smaller, slower, holds viewers longer (7–12 s). Wins: one or two strong Reels a day on brands people use, "do this now" steps worth saving, share prompts. Measure: views and reach per Reel, saves, shares, avg watch.
- **X — speed and conversation.** The first place a breach should appear. Wins: text-only alerts within minutes of a big UK breach, the facts in the post itself (what was taken, what wasn't, what to do), videos and the first 4 carousel slides, tech leaders' warnings. Measure: impressions, reposts, replies, follows. Links: fine at the end, never instead of the facts.

## Audience
Ordinary UK people who just got a breach email, saw a headline or worry about scams; secondarily small-business owners and people in IT, finance or government. They want plain answers, quickly, and follow accounts that are reliably useful, not alarming.

## What the numbers show (newest first; the weekly report adds an entry and folds entries older than 3 weeks into one line)
**31 Dec 2026 review** (Buffer, posts 24–31 Dec):
- **TikTok reach per post fell when volume rose.** Posts on 24–27 Dec reached 261–351 each; posts on 28–29 Dec reached 86–129, three days on. The drop follows the cap rise to 6 a day on 27 Dec (4 posts that day). Being tested (experiment A).
- **Instagram dailies track how familiar the lead brand is:** Barbour 212, Korea Customs 151, Orlando Health 128, Fidelity 107, Vodafone 73, On the Beach 50, Blackboard 36, RS Group 27 (same-day). Businesses people don't buy from themselves (RS Group, Blackboard) flop.
- **Reply questions don't produce comments:** 1 comment across ~35 posts. Shares did a little better (Fidelity 3, Camden 3, Artex 1). Share prompts are now the standard ending.
- **Instagram holds viewers well** (avg watch 7–12 s against TikTok's 2–8 s), so the reach problem there is distribution, not the videos.
- YouTube: 1–15 views per Short, then Buffer's free plan blocked it from 28 Dec. Replaced by X on 31 Dec.

**27 Dec 2026 weekly** (20–26 Dec; full report video/reports/2026-12-27.md): TikTok 67% of all views (238–354 per post, photo posts as good as videos); Instagram views flat while posts doubled (image posts ~23, videos ~165), UK-led dailies ~2.3× foreign-led ones; comments near zero.

## Playbook (current best judgement — change it when the numbers say so)
1. **Lead with a UK brand ordinary people use, and what happened to them**, in the first second, on screen and spoken. "Use" means people buy from it, bank, travel, shop or have an account with it (TUI, Vodafone, Fidelity, Barbour). A business-to-business supplier, a platform people don't know they use, or a foreign brand without UK customers is not a lead; on a day with none, lead with the most useful advice instead (a "do this now" tip tied to the week's breaches).
2. **Video only on Instagram (at most 2 a day); images are fine on TikTok and X.** Instagram image posts reach ~20 people against ~165 for videos.
3. **Big, recognisable UK consumer breach → explainer video the same day,** when the company's email is going out and people are searching. Size of the story matters more than the hour.
4. **On X, be first.** When a big UK breach lands and the video will take a while, post a short text-only alert to X straight away (the X post text rules in video/README.md, no media), then the video later as its own post (it counts against the X cap).
5. **Quiet day → useful evergreen content** (a scam warning or a "what to do" guide, as video or carousel), not a weak story.
6. **Don't post just to fill a slot.** One strong post beats three weak ones; weak posts teach the algorithm that the account is skippable.
7. **Variety:** never two posts on the same story in the same format on one channel in a day.
8. **The first 3 seconds decide it:** brand + what happened in ~6 words, readable on mute, handing over to the first fact by 3 s (video/README.md "Pacing rules").
9. **Stay in one lane: UK people asking "was I affected?"** (John, 28 Dec 2026). A non-UK story only when it touches UK users (Coinbase, HelloFresh); leave the rest to the site and the daily round-up.
10. **Plain words, talk to one viewer, payoff early** (John, 30 Dec 2026): everyday words ("someone broke in", not "unauthorised third party"), speak to the person watching without implying they were affected, and give the "what to do" in the hook or first card.
11. **End with a share prompt** naming who should see it ("Send this to someone who flies with TUI"), spoken in the cta, shown on the end card and at the end of the caption. Never ask for personal details. (Replaced one-word questions on 31 Dec: 1 comment in ~35 posts.)
12. **Tech leaders sounding the alarm** (John, 31 Dec 2026). When a top tech leader makes a new, striking warning about AI, cyber attacks or loss of control (the CEOs of Microsoft, Microsoft AI, Google, OpenAI, Anthropic, Nvidia, Meta, Apple, Amazon, CrowdStrike, Palo Alto Networks; Microsoft's Brad Smith), make an "alarm bells" carousel (social/README.md): TikTok photo post and X (first 4 slides); Instagram only as a video. At most one a day, never the same warning twice, never instead of a big UK breach. If warnings.csv has no unposted tech-leader warning from the last 3 days, run 1–2 searches at posting time ("<leader> warns AI", "AI predictions 2027 CEO", with the month/year); log a confirmed one in warnings.csv first (rank 1–2 source, never the X post itself). Example: posts/2026-12-31-carousel-ai-warnings.json.
13. **Only well-sourced facts on screen:** videos and images use rows backed by rank 1–2 sources (rules/DATA.md "Source ranking"), or say "reported by <outlet>". If page fetching fails, don't build a video on headline-only facts (lesson of Fidelity v1, 23 Dec).

## Hard guardrails (always apply)
- Editorial rules: facts only from `data/` and the guides' official sources; the organisation named with what it said; "may" stays "may"; AI only per `ai_link`; never leak-site or social-media claims; numbers as digits.
- **Daily caps per London day** (the morning video counts): **TikTok at most 4, at least 3 hours apart** (from 1 Jan 2027, experiment A; was 6 and 2 hours); **Instagram at most 2, videos only, at least 3 hours apart**; **X at most 6, at least 1 hour apart**, one per story.
- **No YouTube through Buffer** (removed 31 Dec 2026). Never post or schedule there, even if a task prompt names a YouTube channel.
- The **morning daily (weekly on Sundays) video always goes out**: it's the baseline people come back for.
- Never ask viewers for personal details; never claim a scam is happening unless a row says so.

## Current experiments (1–7 Jan 2027; judge in the 10 Jan weekly report; at most 3 running)
A. **TikTok volume:** at most 4 posts a day, 3 h apart. Compare reach per post (Buffer, 3+ days after posting) with 24–27 Dec (261–351) and 28–29 Dec (86–129).
B. **Familiar-brand leads on Instagram:** dailies and Instagram videos lead only with a brand ordinary people use (playbook 1), else with advice. Compare Instagram daily views with 27–31 Dec (27–107).
C. **Posting time:** the morning daily is scheduled for **07:45 London** on TikTok, Instagram and X (instead of going out at ~06:40). Compare first-48-hour views with the 24–31 Dec dailies.
Standing (not experiments): share-prompt endings, 3-second hooks, Instagram video only.

## Log (one line per run that decides, newest at the bottom; keep the last 10 days, older lines go to LOG-ARCHIVE.md)
- 2026-12-22: card-details guide carousel (IG+TikTok, John); booking-scam video (IG; TikTok next day). TikTok photo posts do reach people (guide 269 views); TikTok cap raised to 4.
- 2026-12-23: daily (F1 Arcade); outage-guide video (16 countries); Fidelity explainer (v1 deleted for wrong "data not stated", v2 posted). Page fetching failing; don't build on headlines.
- 2026-12-24: daily (Barbour); cash-in-pounds carousel and first Instagram story; midday/evening nothing (caps / no UK story).
- 2026-12-25: daily (Orlando Health, Artex); passwords guide video; Coinbase breaking video (non-UK brand travelled badly on IG: 26–43 views).
- 2026-12-26: daily (Korea Customs, Kirklees); Camden explainer; evening nothing (all abroad).
- 2026-12-27: weekly (Fidelity); HelloFresh explainer (AI confirmed); Vodafone explainer (TikTok); Artex explainer page + video. Pacing rules added; TikTok cap raised to 6.
- 2026-12-28: daily (Vodafone); bank-details guide carousel (TikTok); Indian-banks carousel (TikTok — off-lane, led to playbook 9). YouTube started failing.
- 2026-12-29: daily (Blackboard, weak IG 36); booking-scam guide carousel (TikTok); evening nothing.
- 2026-12-30: daily (On the Beach); midday nothing; MoreMins card (TikTok). Playbook "plain words / one viewer / payoff early" added.
- 2026-12-31: daily (RS Group, weak IG 27); TUI explainer (TikTok, IG; X 17:07); Suleyman/Nadella "alarm bells" carousel (TikTok 16:50; X 18:05) — John: worked well. YouTube removed from Buffer, X connected. Strategy tidied: TikTok cap 4/3 h, 3 experiments, source ranking, rules moved to rules/DATA.md.
- 2026-12-31 (John, live): goal changed: grow each channel in its own way (TikTok reach and watch time, Instagram saves/shares/Reels reach, X speed and conversation); site visits are context, not the aim.
- 2026-12-31 evening: Zen Internet breach card (TikTok photo post scheduled 19:00, X with image 19:10; Instagram at its cap of 2) — new UK consumer ISP breach with partial bank details (ISPreview/thinkbroadband), playbook 1/4; TikTok's 4th post today, matching experiment A's cap from tomorrow. Circle Health Group (hospitals, systems shut) logged, not posted: no data impact stated yet.
- 2027-01-01 morning: daily (Circle Health Group lead; Zen Internet, Zapier; Crypto.com, Google Gemini code, ICICI outage; Rubrik CEO quote) scheduled 07:45 London on TikTok, Instagram and X — experiment C posting time; lead chosen under experiment B (private hospitals people use, freshest UK story, 'keep your appointment' payoff); TikTok 1 of 4 under experiment A. Zapier breach and ICICI outage logged; Circle Health row updated (Wasp claim noted as unverified).
- 2027-01-01 midday: Zapier text-only X alert (12:01; source now Zapier's own bulletin); Be Ready 3-day outage save-this guide carousel (TikTok photo post 12:02, 2 of 4 under experiment A; X first 4 slides scheduled 13:05) — quiet New Year's Day with no new UK consumer breach (playbook 5/6), guide tied to the TSB outage and Circle Health/RS Group shutdowns; Instagram left at 1 (no video-worthy story, experiment B). No new tech-leader warning in the last 3 days.
- 2027-01-01 evening: Princess Cruises phishing text-only X alert (18:01; X 4 of 6) — fake payment emails quoting real booking details, Princess statement via TechRadar; a useful scam warning for cruise customers, too thin and not UK-specific enough for a video (playbook 5/6/9). TikTok left at 2 of 4 and Instagram at 1 (no UK consumer breach tonight; experiments A/B). TUI row upgraded to The Independent; Vail Resorts (8.9m emails, HIBP), Foxit and Princess logged. No new warning from a playbook-12 tech leader (Hoffman lead unreadable).
- 2027-01-02 morning: daily (Blue Light Card lead; Camden bank details, A2A AI-confirmed theft, France Titres) scheduled 07:45 London on TikTok, Instagram and X — experiment C posting time; lead chosen under experiment B (UK discount card used by NHS and emergency staff, site and app offline, company statement, 'ignore unexpected calls' payoff); TikTok 1 of 4 (experiment A). Logged Blue Light Card, France Titres, Lithuania e-gov gateway (2.9m, rank 3 source, re-check), Relay, Chemist Warehouse, Smiggle/Peter Alexander; A2A upgraded to AI Confirmed (Reuters); AU10TIX row adds CommSec, Interactive Brokers, Plus500US. Trackers refused except fmcybersecurity.
- 2027-01-02 midday: breach-email save-this guide carousel (TikTok photo post 12:02, 2 of 4 under experiment A; X first 4 slides 12:02, X 2 of 6) — no new UK consumer breach since the morning and no new playbook-12 tech-leader warning (Nadella quote in the news is his 20 Dec post, already used), so playbook 5/6: the guide that fits this week's TUI, Zen Internet and MoreMins customer emails; guides hold TikTok viewers longest (12.7–13.6 s). Instagram left at 1 (no video-worthy story, experiment B). Logged AG Insurance (Belgium, 8 Dec); Lithuania VIISP and Vail rows moved off rank-3 sources (Nasha Niva citing VSSA/LRT; POWDER citing Vail Daily). WorldFirst (fmcybersecurity lists it under AU10TIX) unconfirmed, not logged.
