---
id: critic/ai-tells-drawn
roles: critic, artist, inker, mangaka, animator
formats: manga, webtoon, anime
steps: design, make, review, release
when: you hunt for what gives manga pages or drawn animation away as generated
gist: Drawn work is given away by lines that mean nothing and faces that never change: every line should describe a form, every face be one odd reaction.
words: AI manga, generated drawing, tells, same face, line quality, hatching, tone, hands, generic style, background, screentone
see: inker/value-plan, inker/tells, animator/tells, mangaka/tells, critic/manga-editor, critic/anime-judge, critic/blind-test, mangaka/flow
---
## Do
| Where | Tell | Drawn by a person | Avoid by |
|---|---|---|---|
| Page | panels like separate illustrations, same size, all finished alike | one loud panel, others nearly empty | plan the page first, drop backgrounds |
| Shot choice | faces and waist-up, three-quarter view, centred | whole bodies, backs, feet, empty rooms | name the view for each panel |
| Expression | pretty, half open mouth, same in all | squashed, odd when needed | write the reaction, not the mood |
| Line | even or wandering, ends nowhere, double | thick to thin with form and speed | inker cleans; fewer lines |
| Hair, folds | strands merge, folds without a cause | follow gravity and pull | design with few large shapes |
| Hands | hidden, or wrong finger joins | act in most panels | reference of the same grip |
| Tone, black | grey photo shading | clear black, white and one or two tones | tones by code, spotted black |
| Background | windows and shelves that do not meet, detail everywhere | drawn where place matters, left out elsewhere | one drawn place sheet |
| Objects | strap, button, weapon change by panel | same | locked asset, count them |
| Letters | sound words as foreign shapes, bubbles pasted on | lettering is part of the drawing | code letters; place planned |
| Movement | everything floats, line boils | poses and stops | `critic/anime-judge` |
| Style | the average of all anime | one person's habits | two or three fixed quirks |

Method: page pair at reading size and speed; then upside down, for balance of black; then follow one hand, one button and one hair shape through all panels; then the edges.

## Avoid
- "Clean" as praise. Professional pages have rough and empty places, on purpose.
- Refusing because of a wobbly line that describes the form well.

## Decide
- Faults in a panel: repair it. All panels equally finished: plan the page again, single repairs do not help.
- Style is average: back to design, with quirks written down (how eyes close, how hands are shortened).

## Example
"p3: six panels, five are faces of the same size with the same light grey background. Any one is fine. Together: an album. FIX the page: panel 2 only the bus stop, no people; panel 5 without background; panel 6 twice as high, black behind her."

## With our tools
- `manga.py` tones, effects and letters come from code, which removes two tells.
- Probably not yet avoidable: one hand's living line across a whole book; very odd expressions that remain the same person; crowds; exact machines and buildings from all sides.

## Checks
- Do sizes, views and finish clearly differ within each page?
- Shrunk to a thumb, is there one leading black or white, and the strongest contrast on what matters (`inker/value-plan`)?
- Does each face show a reaction only this person would have?
- Do lines describe a form and end where it ends?
- Are the counted details the same in all panels?
- Is there a panel left empty on purpose?

## Sources
- Jump manga school 3, deputy editor Saito on panels (Japanese), https://jump-manga-school.hatenablog.com/entry/03: beginners' faces and waist-up views; hands act; long shots (read)
- Jump manga school 6, Yusei Matsui on defence (Japanese), https://jump-manga-school.hatenablog.com/entry/06: quiet pages before loud ones; extreme views used sparingly (read)
- Saito, Jump editor's blog 11, over and gap (Japanese), https://www.shonenjump.com/p/sp/2019/saito_blog/blog/011.html: over and gap make a face remembered (read)
- M2W, what manga editors look at (Japanese; a company that sells name review), https://m2w.ai/ja/blog/manga-editor-judgment-criteria: size of panel follows size of feeling (seller of a tool) (read)
- Tells in line, tone, background and style: [ours]
