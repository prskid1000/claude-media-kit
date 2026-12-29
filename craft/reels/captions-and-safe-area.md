---
id: reels/captions-and-safe-area
roles: cutty, camy, posty
formats: reel
steps: storyboard, edit, release
when: A reel needs words on the picture, or faces and text may lie under the app's buttons.
gist: Keep faces, hands and words inside the shared safe box; captions follow the voice, two to five words, and never sit on the thing we should see.
words: captions, subtitles, safe area, safe zone, text on screen, buttons, 9:16, title, font, readable, sound off, upright, framing
see: fxy/moving-words, reels/evidence, reels/hook, camy/vertical
---
## Why
Some watch without sound; how many is not known (evidence). Captions also help those who hear badly or know another language, and that is reason enough. The app lays its own words over the lower part.
## Do
- Meta asks in its guide for ads to leave free 14% at the top, 35% at the bottom, 6% at the sides. The shared box for all apps (x 120 to 888, y 288 to 1248 of 1080 x 1920) is in research/series.md 6. These are ad margins: stricter than needed for normal posts, but safe.
- Compose for it at the storyboard: eyes at the upper third of the box, hands within it, empty floor below.
- Captions: the script's words, at the voice's time, in groups of sense. "He did | not call" is wrong, "He did not call" right.
- A machine's text is a draft: correct names, then split and time each group again. Never break a name over two groups; move the border between groups to the breath, often by up to a second.
- Burned words cannot be switched off; a file beside the film can, and carries other languages. For a feed burn them; keep the file as well (`film.py cut` writes it, `film.py subs` translates).
- A soft half-clear box behind plain captions if the picture changes from light to dark. One style for the whole reel.
- One place for the whole reel. Same size, two colours at most.
- Show important sounds as a word if the story hangs on them: [bell], in another style than speech (slanted or capitals).
- A text hook in the first second only if it adds something to the picture.
## Avoid
- Word by word jumps in a quiet story: `plain` suits better. `pop` and `one` for talk to the viewer.
- Captions that show the punch line before the voice says it. Emoji. Text over a mouth.
- The film's wide shot cropped so that the listener is lost.
## Decide
- Film made upright afterwards: upright-version.
- Two people: over-shoulder in depth, or one near and one far; not side by side.
- Hindi and Bengali: check letters that join at real size; longer lines need smaller groups.
## Example
Her line "That was my key" waits as caption until she says it; under the hand, not over it. The key lies at box centre.
## With our tools
- `captions`: `pop`, `one`, `plain`; `caption_up` (share of the height), test with `words.py try 1080x1920 pop "..."`.
- `film.py shape` plus `cutting.py follow`; then look at each shot with two people.
- MISSING: an overlay of each app's buttons for a look, and a check of faces against the box.
## Checks
- Are all eyes and all words in the box in every shot?
- Does no caption run ahead of the voice?
- Read on a phone at arm's length: every word?
## Sources
- [Meta: Reels ad guide](https://www.facebook.com/business/ads-guide/update/video/instagram-reels) (read): margins. [Video caption statistics traced to their origins, Mark Studios](https://www.markstudios.com/research/video-captions-statistics) (read): weak base of caption figures. Box: research/series.md. [The Editor's Guide to DaVinci Resolve 20, Blackmagic](https://documents.blackmagicdesign.com/UserManuals/DaVinci-Resolve-20-Editors-Guide.pdf) (lesson 9): correcting, box, style, sounds. Rest [ours].
