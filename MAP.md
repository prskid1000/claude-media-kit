# Map: job -> command -> model -> nodes
One model per job. Pick the row, run the command; its help has the options. A job without a row: `researcher` agent, never a new model on your own.

| Job | Command | Model file | Nodes | Know before |
|---|---|---|---|---|
| New picture, sketch, manga panel | `media.py image make` | minimax_h3_image_pruned_nvfp4 + minimax_h3_image_vae_fp16 | core H3 Image | text is read by the text encoder below; say only what the story needs |
| Change a picture by words | `media.py image edit` | same | core H3 Image | the whole picture is made again; `--hold` when only one thing changes |
| Change one part, fill in, extend | `media.py image inpaint`, `outpaint` | same | core, masks | the rest stays exact |
| Find a thing, make a mask | `media.py image mask` | sam3.1_multiplex_fp16 | core SAM3 | |
| Cut out from the background | `media.py image cutout` | RMBG-2.0 | plugin comfyui-rmbg | |
| Crop, resize, rotate, flip, pad, stitch, blend, adjust, sharpen, blur, match | `media.py image crop` ... | none | core | seconds, no GPU model |
| Larger and sharper, picture or clip | `media.py image upscale`, `video upscale` | seedvr2_3b_nvfp4 + seedvr2_ema_vae_fp16 | core SeedVR2 | clips: finished takes only, slow |
| New clip with sound and speech | `film.py go`, single: `media.py video make` | fasth3_omniref_qad_nvfp4_comfy + minimax_h3_video_vae_int8_convrot + minimax_h3_audio_vae_fp32 | core H3 | --first and --last alone are hints: `film.py` also gives them as references, do the same by hand; the job prints how well they match (wanted 23 dB) |
| Make a take longer | `media.py video extend` | same | core H3 | 6 min for 5 s; look at the seam |
| Change one thing in a finished clip | `media.py video edit` | same | core H3 | 8 min for 6 s; compare the faces; `--say`: new lips, for a dub |
| A clip that moves like another clip | `media.py video make --guide` | minimax_h3_fun_controlnet_union_2.0_pruned_int8_convrot + sdpose_wholebody_fp16 | core H3 Fun ControlNet, SDPose, Canny | |
| Is it the same person? | `look.py same` | face_detection_yunet_2023mar + face_recognition_sface_2021dec | none, OpenCV | drawn faces often not seen, turned ones score low |
| Trim, join, dub, speed, loop, frame, sound, `tight` (pauses), `steady`, `shake` | `media.py video trim` ... | none | core, FFmpeg | |
| Film before its clips exist | `film.py animatic` | none | none | judge story and lengths |
| Cut, soft changes, cards, colours, looks, music under speech | `film.py cut`, all words: `cutting.py` | none | FFmpeg | takes need a little more than the cut shows |
| Captions word by word, sung lines, titles, credits | edit.json `captions`, `titles`; try: `words.py try` | word times: whisper-large-v3-turbo | none | |
| Tempo, cuts on the beat, music to an exact length | `beats.py find`, `snap`, `fit` | none | none | needs a steady beat |
| A drawn face that talks and blinks, a loop from a few drawings | `anime.py talk`, `blink`, `cycle` | none | none, own script | the other mouths by `media.py image inpaint` |
| Depth in a drawn scene, animation on twos, a frame that follows a person | `layers`, `every`, `center` in edit.json; `cutting.py follow` | sam3.1_multiplex_fp16 | core SAM3 | |
| Cover; lyric video; files to hand out | `words.py cover`, `lyrics`; `film.py deliver` | none | none | no title over a face |
| Subtitles, dubbing | `film.py subs`, `dub` | OmniVoice | plugin ComfyUI-OmniVoice-TTS | lips keep the first language |
| Episodes: facts, threads, recap, teaser, join | `series.py` | none | none | |
| Copy a voice, design a voice | `media.py voice clone`, `design` | OmniVoice | plugin ComfyUI-OmniVoice-TTS | clone only with consent on record |
| Sound effect | `media.py sfx make` | stable_audio_3_small_sfx + t5gemma_b_b_ul2 | core | |
| Song, music, score | `media.py song make`, `score` | yue2_3b_int8_convrot | core YuE2 | length is not exact: trim |
| Voice off a song (karaoke), voice alone, stems | `media.py audio stems` | hdemucs_high_trained | plugin audio-separation-nodes-comfyui | traces stay: listen |
| Trim, join, mix, gain, fade, speed, eq, denoise, loudness, convert, pitch, `tight` | `media.py audio trim` ... | none | core, FFmpeg | |
| Speech to text, check a spoken line | `look.py check` | whisper-large-v3-turbo | none, own script `kitlib/hear.py` | |
| Bubbles, letters, pages, scroll, slices, book | `manga.py` | none | none | never let the model draw letters |
| Printed dots, speed lines, mood marks, leaning and inset panels | page file and book.json | none | own script | tones: black and white only; print: `scale` 2 |
| Reel from finished manga pages | `manga.py reel`, then `film.py cut` | none | none | |

Text encoder for all H3 pictures and clips: qwen3vl_32b_minimax_h3_nvfp4_awq.

## Installed, used by no command
- Plugins comfyui-kjnodes, comfyui-videohelpersuite, ComfyUI-Whisper.
