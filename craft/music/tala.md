---
id: music/tala
roles: music, writer, editor
formats: song, film, series, reel
steps: script, make, edit
when: You need the drum syllables, claps and bar counts of an Indian rhythm, or fit Hindi or Bengali words to one.
gist: Count the cycle by its parts, put the word that matters on the first beat, and measure Indian lines in long and short syllables, not in stresses.
words: theka, tabla bols, teentaal, keharwa, dadra, rupak, jhaptaal, ektaal, dhamar, deepchandi, claps, khali, sam, matra, metre, laghu, guru, dholak, 7/8, 6/8
see: music/raga-and-tala, music/raga-table, music/melody, music/indian-film-songs
---
## Decide
### Basic patterns
Bar line = a part. X clap on the first beat, 2 3 4 further claps, 0 open hand.
| Tala | Beats | Syllables | Hands |
|---|---|---|---|
| Teentaal | 16 | Dha Dhin Dhin Dha / Dha Dhin Dhin Dha / Dha Tin Tin Ta / Ta Dhin Dhin Dha | X 2 0 3 |
| Keharwa | 8 | Dha Ge Na Ti / Na Ka Dhi Na | X 0 |
| Dadra | 6 | Dha Dhi Na / Dha Ti Na | X 0 |
| Rupak | 7 | Tin Tin Na / Dhin Na / Dhin Na | 0 first, then two claps |
| Jhaptaal | 10 | Dhi Na / Dhi Dhi Na / Ti Na / Dhi Dhi Na | X 2 0 3 |
| Ektaal | 12 | Dhin Dhin / Dhage Tirkit / Tu Na / Kat Ta / Dhage Tirkit / Dhin Na | X 0 2 0 3 4 |
Dh sounds have the low drum in them, T sounds do not: in the open part the bass disappears. That is what you hear as lift, also in a drum loop of our own.
### Rarer ones
| Tala | Parts | For |
|---|---|---|
| Tevra | 3+2+2 | seven with a firm first beat |
| Dhamar | 5+5+4 | songs of Holi |
| Deepchandi, Jhumra | 3+4+3+4 | swaying, slow |
| Chautaal | 12, in twos | grave old style with the barrel drum |
| Sool | 10 | quick grave style |
### Which one for the scene [ours]
Keharwa: walk, tease, most songs. Dadra: cradle, boat, swing. Rupak: someone who does not arrive. Jhaptaal: limping pride. Teentaal: display.
### The drum by place
Tabla: rooms, concerts, light songs. Dhol: wedding, a hollow bang with palm or stick. Dholak: smaller, homes and village songs. Pakhawaj: old grave style. Khol with small cymbals: kirtan in Bengal. Madal: the dry west of Bengal. Nagara: war, temple, wandering theatre. Hourglass damaru: beggars, snake charmers. Shehnai with a held drone pipe: wedding gate.
## Do
### Words
1. Count each line in time units: short syllable 1, long syllable 2. In classical metres of India the lines balance by this sum, not by stresses or by number of syllables.
2. Long vowel or closed syllable = long. Bengali speech today shortens many long vowels: speak it, count what you hear [ours].
3. Give each part of the cycle a word or half a line; lines in the same place get the same sum.
4. The word that matters lands on the first beat; begin the line earlier so that it gets there.
5. Leave one part of the last cycle empty for breath and drum.
### Growth of a piece
Free opening, then pulse without drum, then song with drum, then doubled speed, then the first line again. For a film of two minutes: 15 s, 15 s, 60 s, 20 s, 10 s [ours].
A return may end with a phrase played three times, the last stroke on the first beat [ours, common practice].
## Avoid
- Teentaal under a village song. The same round 20 times without a fill.
- Counting English stresses in a Hindi line.
- Cutting a seven or ten in the middle because the tool shows bars of four.
## Example
Seven beats, line for a girl on a ladder: "abhi / na- / hi" says the open first part softly, the word "nahi" gets the first clap (beat 4). The picture: foot stops on the fourth beat, not on the first.
## With our tools
- Score head: Keharwa `M:4/4`, Dadra `M:6/8`, Rupak `M:7/8`, Jhaptaal `M:10/8`, Teentaal four bars of `M:4/4`. All but 4/4 not tested with our model.
- Name the drum and its hits in the style text; the model does not read tabla syllables.
- Seconds of a cycle = beats x 60 / BPM. `beats.py` counts in four: for other cycles compute cut points by hand from the first beat. MISSING: `beats.py --meter`.
## Checks
- Is the count of beats a whole number of cycles?
- Does the open part really have less bass?
- Did a speaker of the language read the words in rhythm?
## Sources
- [NIOS Hindustani Music 242, theory book 1](https://nios.ac.in/online-course-material/secondary-courses/hindustani-music.aspx) (lessons 2 to 4; study only): beats, syllables, hands, speeds.
- [The Music of India, Popley, 1921](https://archive.org/details/musicofindia00popl_0), V (parts, verse by length), VI (order of a performance), VII (drums and pipes). [The Folk Music of Bengal, Chakravarty, 1954](https://archive.org/details/dli.ministry.13089): khol, madal.
