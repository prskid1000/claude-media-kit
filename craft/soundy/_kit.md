# soundy: wishes for the tools
Checked against the code on 28 Dec 2026. Struck because it exists: view of joins with levels (`look.py seams`), verdict on the whole film (`film.py verdict`), several cuts in one take (`cuts`), prompt leaks in delivered files.

1. **Speech against the whole** (`film.py deliver`, note in `film.py cut`). Value: high.
   Does: gated loudness of the voice track, of the whole, the loudest 3 s; prints "whole -16.2, speech -18.0, 1.8 apart". ffmpeg `ebur128` gives all of it; the tracks are made anyway.
   Refuses: whole more than 5 LU over speech. Notes: loudest 3 s more than 5 LU over the target in works under 2 minutes; no speech, no check.
   Test: voice with noise 10 dB louder in the gaps is refused; quiet noise passes; film without speech passes.

2. **Sounds across cuts** (`cutting.py check`). Value: high.
   Does: one line for each cut: which voice, body and bed sounds run over it. `seams` shows levels only, after the cut is built; this works on the plan.
   Notes, no refusal: more than half the cuts of a scene with only a bed or nothing; more than half the sounds starting within 1 s after a cut; the same gap (within 0.15 s) before three lines. A cut with a note "hard" is left out.
   Test: the old tea stall edit gives all three; with two lines moved over cuts the first is gone.

3. **Right fades and loops** (`sounds` in edit.json). Value: middle.
   Does: `in`/`out` at equal power (`afade curve=qsin`); today straight, two unlike sounds dip about 3 dB. `"curve": "line"` keeps the straight one for the same file in step. `loop_to` lays copies that overlap 1 to 2 s; today a hard seam (`-stream_loop`).
   Refuses: overlap longer than half the file.
   Test: two noises crossed over 2 s stay within 1 dB; looped noise has no step; old edits still build.

4. **Moving level** `"line": [[0, -14], [6, -14], [7, -22]]` in a sound (seconds, dB). Value: high: the slow move under speech is our rule and has no tool.
   Refuses: times out of order. Notes a `duck` over 6.
   Test: levels at three points fit within 0.5 dB; `duck` 10 gives the note and still builds.

5. **Voice tone** `media.py audio voice F [--low-cut 90] [--like G]`. Value: middle.
   Does: low cut, light compression; with `--like` the band balance and level of G, at most 3 dB a band; prints changes.
   Refuses: G under 3 s, silence.
   Test: a line dulled by a known filter comes back within 1.5 dB; length unchanged.

6. **Room by number** `audio through F --what room [--tail 0.8] [--amount 0.3] [--first 0.012]`, and `"room"` in the place's asset. Value: middle. Today: seven fixed characters.
   Refuses: tail over 10 s, amount outside 0 to 1. Notes: voice or effect in a scene of that place without it.
   Test: amount 0 gives the dry file; the longer tail measures longer; loudness stays.

7. **Side position** `"pan": -0.3` in a sound. Value: low: voices stay in the middle.
   Refuses: outside -1 to 1. Test: levels left and right fit; mono sum within 1 dB.

8. **Picture of a line** `look.py line F [G ...]`: pitch, pauses and speed of several lines under each other. Value: middle: the only way for us to see equal, flat readings.
   Refuses: nothing; says "no voice found". Test: a monotone tone gives a flat line; a rising sweep rises.

9. **Contact times** of feet and hands from the pose model, as proposals for `at`. Value: middle. Test: a walk clip with eight steps gives eight times within 0.05 s.

10. **Target by option** `look.py check --lufs N` and "left and right are the same". Value: low. Test: a -23 file passes with `--lufs -23`, fails without.

11. **Waits between speakers** from the times of the lines in edit.json or a radio scene. Value: high.
   Does: list of each change of speaker: wait or overlap; middle and longest. Notes: middle over 0.35 s; each over 0.6 s without a reason; fewer than two overlaps.
   Test: a scene with nine waits 1.5 s longer is noted; today's `real.py` stays silent on it (tried).

12. **More partners for `real.py`**, several real files at once. Value: high.
   Does: FLAG only when ours lies outside the span of all; adds loudness range, share over 4 kHz, room level just after a word against 1 s later, level of each line, room too loud as well as too soft.
   Why: tried on 29 Dec 2026, it saw 1 of 7 planted faults and flagged real against real in 21 to 32% of pairs.
   Test: the seven planted faults; real scenes against each other under 10%.

13. **Flat tops at any level** (`look.py check`). Value: middle. A clipped file turned down passes today. Test: such a copy is noted; a clean one passes.

14. **Listening page for the owner**: letters, equal loudness, one clip twice, big buttons, one question, key kept apart. Value: high.
   Refuses: more than 5 clips, more than 20 s in a comparison. Test: loudness within 0.5 LU, the key is not on the page.

15. **"mix" as an item of `grade.py`**, and "not heard" as a mark on a grade; a leading voice, a radio scene and a song wait for the owner. Value: high.
