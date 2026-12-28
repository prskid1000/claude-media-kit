---
id: effects/recipes
roles: effects, animator, editor
formats: film, series, anime, reel
steps: make, edit, review
when: You need a blend, join, light wrap, lamp blur or a number that no kit command gives.
gist: Seven tested ffmpeg filters for a finished clip: lay an element behind a person, wrap light, darken a sky, join takes, blur lamps, tremble light, measure.
words: ffmpeg, screen, add, darken, light wrap, mask, behind the person, split screen, defocus, bokeh, flicker, measure, grain number, black level, difference, patch
see: effects/elements, effects/edges, effects/light-maths, effects/split-takes, effects/fire, effects/sit-in, effects/sky-place
---
## Do
- Write the filter into a text file and call it, one line, no GPU:
`ffmpeg -i CLIP -stream_loop -1 -ss 2 -i ELEMENT -loop 1 -i MASK.png -/filter_complex f.txt -map "[v]" -map "0:a?" -c:a copy -t SECONDS -crf 14 OUT.mp4`
- SECONDS is the length of CLIP: loops have no end of their own. A mask clip goes in without `-loop 1`; it comes from `media.py video mask`, white = the thing.
- Write the size of your clip for 864:480, everywhere. All files 24 pictures a second.
- `format=gbrp` before each blend and merge: else colours shift.
- `maskedmerge` takes three: what stands under black, what stands under white, the mask.
- Test one second, look at 200%, then the whole. New file name each time.
## With our tools
**1 Element behind the person** (rain, haze, flame on black; in front of all: a black mask)
`[0:v]fps=24,format=gbrp,split[p][q];[1:v]fps=24,scale=864:480,format=gbrp[e];[2:v]scale=864:480,gblur=1.5,format=gbrp[m];[p][e]blend=all_mode=screen:all_opacity=0.5[s];[s][q][m]maskedmerge,format=yuv420p[v]`
**2 Cleaned still over a standing shot**: input 1 is the still (`-loop 1`), mask white where it is clean:
`[0:v]fps=24,format=gbrp[p];[1:v]scale=864:480,noise=alls=3:allf=t,format=gbrp[s];[2:v]scale=864:480,gblur=2,format=gbrp[m];[p][s][m]maskedmerge,format=yuv420p[v]` ; set the noise by recipe 7.
**3 Darker pixel wins** (sky behind wires): input 1 the sky, mask white over people and bright ground: recipe 1 with `all_mode=darken:all_opacity=1`.
**4 Person on a new place with light over the edge**: 0 person, 1 place, 2 mask:
`[0:v]fps=24,format=gbrp[f];[1:v]scale=864:480,format=gbrp,split[b][b2];[2:v]scale=864:480,format=gbrp,split=3[m][m2][m3];[m]gblur=1[mm];[b][f][mm]maskedmerge,split[c][c2];[m2]negate,gblur=10[rim];[b2]gblur=25[soft];[soft][rim]blend=all_mode=multiply[w];[c][w]blend=all_mode=screen:all_opacity=0.3[g];[c2][g][m3]maskedmerge,format=yuv420p[v]`
Opacity 0.2 to 0.5; over a dark place it does nothing by itself, as it should. Mask that boils: `tmix=frames=3` right after `[2:v]`; not on fast hands.
**5 Two takes, one picture**: 0 left person, 1 right person (`-ss 0.5` before `-i` shifts it), join at x=430:
`color=black:s=864x480:r=24,format=gray,drawbox=x=0:y=0:w=430:h=480:t=fill:color=white,gblur=3,format=gbrp[m];[0:v]fps=24,format=gbrp[a];[1:v]fps=24,format=gbrp[b];[b][a][m]maskedmerge,format=yuv420p[v]`
**6 Trembling fire light** on a soft mask (input 1) of the near wall and faces:
`[0:v]fps=24,split[p][q];[q]eq=brightness='0.05+0.03*sin(t*19)+0.02*sin(t*31+1)+0.02*sin(t*7)':gamma_r=1.25:gamma_b=0.85:eval=frame,format=gbrp[l];[p]format=gbrp[b];[1:v]scale=864:480,format=gbrp[m];[b][l][m]maskedmerge,format=yuv420p[v]`
**7 Numbers**, printed for each picture; crop is width:height:x:y:
- Tones: `ffmpeg -v error -ss 2 -i CLIP -frames:v 1 -vf "crop=100:100:0:300,signalstats,metadata=print:file=-" -f null -` : YLOW dark, YAVG middle, YHIGH bright end (video: black 16, white 235), UAVG and VAVG colour, 128 = grey.
- Moving grain, on a flat still wall: `-t 1 -vf "crop=120:120:740:60,format=gray,tblend=all_mode=difference,signalstats,metadata=print:key=lavfi.signalstats.YAVG:file=-"`. One clean H3 take gave 0.15, with `noise=alls=8:allf=t` 5.8.
- Strip between two takes: crop both, `blend=all_mode=difference`, the same print. Near the grain number: it fits.
Lamp blur: light-maths.
## Avoid
- Many steps with a file between each: one filter chain, or `-crf 10`.
- Judging by the number alone.
## Checks
- Outside or inside the mask unchanged, as wanted?
- Same length, sound still there?
- Element already moving on the first picture?
## Sources
- [ours] all run on a finished take on 28 Dec 2026, ffmpeg 8.0
- Natron user guide 2.5, LightWrap and Merge reference: wrap by brightness of the ground, formulas of the blends (read)
- Advanced Visual Effects in DaVinci Resolve 20, lessons 2 and 3 (read)
