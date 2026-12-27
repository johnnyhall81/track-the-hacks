# Track the Hacks: style bible (approved 16 Dec 2026)

## 1. Review of the current output
| | What works | What to fix |
|---|---|---|
| Hook | It opens with a number or a brand, so it is fast. | It opens on a count-up from 0, so frame 0 (the cover, and what people see as they scroll) is nearly empty. |
| Layout | Clean dark cards and strong type. | The captions sit at about 72% of the screen height, underneath TikTok's and Reels' own caption text. The right-hand cards run under the like/comment/share buttons. The brand bar sits under the platforms' top tabs. |
| Motion | Cards slide in when the voice names them. | Every scene moves the same way, and nothing in the movement tells you anything. |
| Graphics | None, so it stays factual. | Without icons, the data that was taken has to be read rather than seen. The threat level is just a word. |
| Sound | Original music, no rights problems. | The beat never changes, there are no sound effects, the voice isn't processed, and it ends on a fade-out. |
| Identity | Name, red and a dot. | No mark, no ident, no end card worth recognising. |

## 2. References (what we take from each)
- **Bloomberg Quicktake:** data as the hero; numbers that count, bars that grow; never decoration.
- **Vox explainers:** one idea per scene, labels drawn straight onto the visual, a calm voice of authority.
- **Apple keynote type:** huge, confident words with lots of empty space, one at a time.
- **Thriller title sequences (Mr. Robot, Mindhunter):** tension from darkness, grain, slow push-ins and restraint, not from glitches.
- **Monzo/Revolut fraud alerts:** a friendly, practical "what to do" voice with clear ticks and crosses.

## 3. Mood
**Calm authority under pressure.** We're the friend who works in security: serious, never panicky, always tells you what to do. Tension comes from darkness, light and sound; reassurance comes from blue and green.

## 4. Colour (exact)
| Role | Hex | Use |
|---|---|---|
| Ink (base) | `#0A0C10` | Background |
| Surface / surface 2 | `#141921` / `#1B222D` | Cards |
| Line | `#2A3240` | Borders and rules |
| Text / muted / dim | `#F4F6F9` / `#8D96A6` / `#5A6372` | Text |
| **Signal red** | `#FF3B30` | Breaches, the brand, "affected" |
| **Amber** | `#FFB020` | Warnings, scams, the spoken-word highlight in captions |
| **Safe green** | `#30D158` | Not affected, safe |
| **Cool blue** | `#4DA3FF` | Actions ("do this now") |

Rule: one signal colour per scene, plus white. Red never appears on a "what to do" scene.

## 5. Typography
- **Anton** for brand names and big numbers (condensed, loud): 196–260 px.
- **Inter Display Black** for headlines, the brand name and captions: 46–96 px.
- **Inter Bold / Medium** for card titles (38–42) and card subtitles (26–29).
- **JetBrains Mono Bold** for labels, chips, dates and sources: 20–28 px, letter-spaced 0.1–0.2em.
- Size scale: 260 · 196 · 96 · 66 · 50 · 42 · 38 · 28 · 22.

## 6. Grid and safe zones (1080 × 1920)
- **Everything important goes inside x 60–900, y 220–1400.** The right-hand 180 px is the platforms' buttons; above y 220 are their top tabs; below y 1400 are their caption and username.
- Brand bar at y 236 · content from y 330 to 1170 · **caption band from y 1196 to 1386** · nothing important below 1400, only atmosphere.
- Content is left-aligned at x 60, centred only on the end card.
- The renderer has a `--debug-safezones` overlay to check this on any video.

## 7. Motion rules
- **Every movement carries meaning:** a card arrives when it is spoken, a counter ticks to the real number, the threat needle sweeps to the actual level, a green tick stamps "not affected".
- Easing: an expo-out for arrivals (0.35 s), a back-out bounce only for badges and stamps, a linear slow push-in of about 4% per scene for the camera.
- A new visual event every 1.5–2.5 s. Nothing stays still for more than 2 s. 0.15 s between scenes.
- **One signature transition:** a 4-frame "scan line" wipe in red. No other glitch effects.
- **Frame 0 shows the finished hook**, fully readable. Its motion is a push-in, not a fade from empty.
- **The hook hands over by 3 s** and makes sense on mute; at most 3 cards per scene; the end question is held long enough to read twice (27 Dec 2026, see README "Pacing rules").

## 8. Texture and depth
Film grain at 10%, a vignette, a red haze at the top left and a faint blue one at the bottom right, and a perspective grid floor at 5%. Cards cast soft shadows. Three layers (haze/grid, cards, type) move at different speeds for parallax.

## 9. Identity system
- **Mark:** a red padlock. In the **0.6 s ident** its shackle snaps shut, the breach reversed, with a two-note sonic logo plus a metallic click.
- **Threat meter:** a 4-band gauge (Guarded, Elevated, High, Severe). It appears on the hook of every daily and weekly video, with the needle sweeping to the real level.
- **Chips:** mono caps on a solid colour; the colour tells you the scene type (red = breach, blue = action, amber = scam).
- **End card:** mark, name, "UK breaches, sourced. Every morning.", follow button, tracker URL, "Every item linked to its source".

## 10. Sound
- One motif (4 notes), with three arrangements: news (steady pulse), explainer (warmer and slower), breaking (alarm pulse with sub-bass).
- Effects: a soft thud when a card lands, ticks on counters, a needle sweep, a whoosh on the scan wipe, a short end sting.
- The music drops 8–10 dB under the voice. Voice processing: normalise, light compression, de-ess. Overall loudness −14 LUFS.

## 11. Non-negotiables
Facts only from the tracker CSVs, and "may" stays "may". No logos, photos, real likenesses or AI pictures of real places or brands. Mock scam messages use made-up senders, a `.example` link and an EXAMPLE stamp.
