---
id: continuity/wounds
roles: continuity, designer, artist, effects, writer
formats: film, series, anime, manga, webtoon
steps: script, design, make, review
when: Somebody is hurt, wet, dirty, sweating or crying and it must be right in every later shot
gist: Give each mark a cause, a body side and a birthday; it changes in one direction only, and it hinders the person.
words: wound, injury, bruise, cut, scab, scar, bandage, blood, wet, mud, dirt, tears, sweat, healing, plaster, limp
see: continuity/state-sheet, continuity/story-days, continuity/series-state, designer/hair-makeup
---
## Do
- At the shot where it happens write: what, where on the BODY (her left, not picture left), how long in finger widths, story day and hour.
- From then on it stands in every shot of this person, also when hidden: "under the sleeve".
- Fix the steps before the first picture. Make one approved picture for each step and build the next FROM it, so place and shape stay.
- Write what it hinders: does not grip, sleeps on the other side, winces at the door handle. A wound nobody feels looks painted.
- Somebody treats it, or not: bandage, who tied it, clean or dirty.
## By format
What it looks like. Order from the medical pages; exact days are rules of thumb [ours]:
| Mark | At once | Days 1 to 3 | Days 4 to 10 | Weeks | Later |
|---|---|---|---|---|---|
| Cut | wet red, clot in minutes | scab, edge red and a little swollen | scab dry, smaller | scab gone, new pink skin, about 3 weeks | shiny red line that fades over months, up to two years |
| Bruise | pinkish red, swollen | blue to violet | greenish, then yellow, from the edge | gone after about two; heavy ones longer | nothing |
| Wet hair, cloth | drips, clings | (hours) damp at seams, hair in strands | | | |
| Mud | dark, shiny | (hours) light, cracks, falls off | stain | | |
| Tears | wet track | (an hour) red lids, dull skin | | | |

On dark skin red and yellow show less; the bruise reads as a darker, violet brown patch with swelling. Judge it on this person.
Manga: no colour; one fixed sign (plaster, three strokes, a tone patch) at the same place, and it gets smaller.
## Avoid
- A bruise before the fight, a yellow one on the same evening.
- Going back: scab after the scar, dry then wet without new rain.
- More blood than the scene needs: it spoils the face, runs differently in each clip and may be refused at upload.
## Decide
- Cannot be held in motion: cover it early with a plaster or sleeve, and let the story say so.
- Time between scenes unknown: `story-days` first, then the step.
- Mark in the wrong place in a good take: small and still, `effects` paints it; moving with the face, new first picture and new take.
- Mirrored clip: the wound changes the side. Never.
## Example
Day 2, 21:00, broken glass: cut, right palm, two fingers wide. Sc 9 (an hour later): cloth round the hand, red spot. Sc 12 (day 4): plaster, he turns the key with the LEFT hand. Sc 20 (day 25): pink line, she sees it when he pays.
## With our tools
Asset versions for each step; `clothes`: `"cloth tied round the right palm"`; `before` and `after` in the same words in all shots; `series.py fact <series> <episode> <who> "right palm" "cut" --why "broken glass"`. Look with `look.py zoom`.
## Checks
- Does each mark have a cause, a side and a day?
- Does it only move forward?
- Does it change how the person acts?
- Is it there in every shot where the place is bare?
## Sources
- [MedlinePlus, Bruise healing](https://medlineplus.gov/ency/article/007213.htm): order of colours, days to months (read)
- [MedlinePlus, How wounds heal](https://medlineplus.gov/ency/patientinstructions/000741.htm): clot, redness 2 to 5 days, new tissue about 3 weeks, scar up to 2 years (read)
- [Lowerated, Continuity in film](https://www.lowerated.com/post/continuity-in-film): the injury logged by story day (read)
- Stanton, Crafting Theatrical Magic, https://pressbooks.cuny.edu/craftingtheatricalmagic/, ch. 7: bruise by age and skin tone, a chart for each look (read: these parts)
- [ours] wet, mud, tears, what it hinders, manga sign
