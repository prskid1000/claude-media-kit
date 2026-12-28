---
id: animator/flow
roles: animator, director, editor, continuity, critic
formats: anime, series, film, reel
steps: storyboard, make, edit, review
when: A drawn scene feels like separate animations starting one after another, or you want to prevent that.
gist: A cut must not begin with a start and end with a finish: open inside a movement or a hold, and hand pose, look or motion to the next cut.
words: flow, continuous, choppy, every five seconds a new animation, starts and stops, does not flow, disconnected, jumpy, links between cuts, tsunagi
see: animator/action-cut, animator/timing, animator/ekonte, animator/camera-moves, animator/satsuei, animator/tells, artist/flow, director/flow, editor/flow
---
## Why
In our refused film nine of ten shots stood on a fixed camera, nearly all ran about 4 s, and each held one action that started on its first frame and ended before its last. The viewer felt ten restarts. Studios know the same fault from another cause: animators who do not read the neighbouring cuts deliver acting that does not connect, and one director has to unify poses, light and props afterwards.
## Do
- Write for each cut four words before drawing: comes in with ..., goes out with .... The out of one is the in of the next: a pose, an eye line, a direction, a falling object, a sound.
- Plan movement for the scene, not per cut. One gesture may live in three cuts: reach, detail of the hand, face that reacts while the arm still moves.
- Vary what a cut is: burst then hold, hold only, moving place, reaction. Never the same shape twice in a row.
- Keep travel direction through the scene; a person going left out of a picture enters the next from the right.
- Carry something that never stops over the cuts: rain at one speed, a drifting crowd, one ambience, one slow camera direction.
- Judge by flipping: run the board fast. Where the eye stumbles, repair the drawing size, side or direction.
## Decide
- Two cuts will not join: put a different picture between them (detail, listener, place).
- Everything moves and it still feels chopped: there are too many starts. Take motion out of the cuts between.
- Same angle comes back again and again: change size or side clearly, or the scene goes slack.
## Example
A boy drops a coin. Cut 1, wide: his hand is already in the pocket when the picture opens; the coin leaves the fingers on the last frames. Cut 2, floor: the coin is in the air, bounces, rolls out right. Cut 3, a shoe: the coin comes in from the left and stops against it; hold. Cut 4, his face: already looking, no move but the eyes. One movement, four cuts, one real burst.
## With our tools
- Ask for clips longer than needed and use the middle: cut away the settled start and the finished end (`from`, `to`).
- `first` of a shot can be the last picture of the shot before when place and size agree; for another angle draw the same pose.
- People stay in one place: write one take with `cuts` in the shot file (4 to 14 s). Pose, light and movement are carried over each cut; name in `over` what goes on.
- Let sound run over cuts with `early` and `late`; one rain or room bed for the scene.
- Between takes: write the same keys, for example `pose`, `look`, `motion`, into `after` of one shot and `before` of the next. `film.py lint` names each difference; a key that one side forgot passes in silence, so write both.
## Checks
- Does any cut begin with everybody still and end with everybody still?
- Do three cuts in a row have the same length within half a second?
- Can you name what each cut hands to the next?
- With sound off, can you point at every cut as a new start?
## Sources
- Otsuka Masahiko, CEDEC talk (Denfaminicogamer, Japanese), https://news.denfaminicogamer.jp/kikakuthetower/231226b : links between cuts break when animators do not know the neighbours; a director unifies pose, light, props (read)
- Fujitsu Ryota on storyboards (Anime Anime, Japanese), https://animeanime.jp/article/2019/04/05/44686.html : board means continuity; checking by flipping; direction kept (read)
- Aniken wiki, same position (Japanese), https://w.atwiki.jp/aniken/pages/448.html : repeated camera position slackens, place another shot between (read)
- Watanabe Hideo, paper on limited animation (J-STAGE, Japanese), https://www.jstage.jst.go.jp/article/jjas/17/1/17_25/_pdf : trimming heads and tails of cuts for tempo; burst then hold (read)
