# Map: job -> command -> model -> nodes
One model per job. Pick the row, run the command; its help has the options. No row: `rechy` agent.

| Job | Command | Model file | Nodes | Know before |
|---|---|---|---|---|
| New picture, sketch, manga panel | `media.py image make` | minimax_h3_image_pruned_nvfp4 + minimax_h3_image_vae_fp16 | core H3 Image | say only what the story needs |
| Change a picture by words | `media.py image edit` | same | core H3 Image | `--hold` when only one thing changes |
| Change one part, fill in, extend | `media.py image inpaint`, `outpaint` | same | core, masks | the rest stays exact |
| Find, mask | `media.py image mask` | sam3.1_multiplex_fp16 | core SAM3 | |
| Cut out | `media.py image cutout` | RMBG-2.0 | plugin comfyui-rmbg | |
| Crop, resize, rotate, flip, pad, stitch, blend, adjust, sharpen, blur, match | `media.py image crop` ... | none | core | seconds, no GPU |
| Larger and sharper, picture or clip | `media.py image upscale`, `video upscale` | seedvr2_3b_nvfp4 + seedvr2_ema_vae_fp16 | core SeedVR2 | clips: finished takes, slow |
| New clip with sound and speech | `film.py go`, single: `media.py video make` | fasth3_omniref_qad_nvfp4_comfy + minimax_h3_video_vae_int8_convrot + minimax_h3_audio_vae_fp32 | core H3 | --first and --last alone are hints: also give them as references, as `film.py` does (wanted match 23 dB) |
| Make a take longer | `media.py video extend` | same | core H3 | 6 min for 5 s; look at the seam |
| Change one thing in a finished clip | `media.py video edit` | same | core H3 | 8 min for 6 s; compare the faces; `--say`: new lips, for a dub |
| A clip that moves like another clip | `media.py video make --guide` | minimax_h3_fun_controlnet_union_2.0_pruned_int8_convrot + sdpose_wholebody_fp16 | core H3 Fun ControlNet, SDPose, Canny | |
| Is it the same person? | `look.py same` | face_detection_yunet_2023mar + face_recognition_sface_2021dec | none, OpenCV | drawn faces often not seen, turned ones score low |
| Slower without judder; depth | `media.py video slower`, `depth` | rife_v4.26; depth_anything_3_small | core | |
| Still background crawls | `media.py video calm` | none | own plugin calm (KitCalm) | single takes, 15 s |
| Trim, join, dub, speed, loop, frame, sound, `tight` (pauses), `steady`, `shake` | `media.py video trim` ... | none | core, FFmpeg | |
| Steps of a work; where a file goes | `place.py kinds`, `flow`, `things`; `media.py --goes` | none | none | |
| Beside a real work; grade | `real.py`, `grade.py` | none | none | each step |
| Film before its clips | `film.py animatic` | none | none | |
| Cut, soft changes, cards, colours, looks, music under speech | `film.py cut`, all words: `cutting.py` | none | FFmpeg | takes need a little more than the cut shows |
| Captions word by word, sung lines, titles, credits | edit.json `captions`, `titles`; try: `words.py try` | word times: whisper-large-v3-turbo | none | |
| Tempo, cuts on the beat, exact length | `beats.py find`, `snap`, `fit` | none | none | steady beat only |
| A drawn face that talks and blinks, a loop from a few drawings | `anime.py talk`, `blink`, `cycle` | none | none, own script | mouths: `image inpaint` |
| Depth in a drawn scene, animation on twos, a frame that follows a person | `layers`, `every`, `center` in edit.json; `cutting.py follow` | sam3.1_multiplex_fp16 | core SAM3 | |
| Cover; lyric video; files to hand out | `words.py cover`, `lyrics`; `film.py deliver` | none | none | no title over a face |
| Subtitles, dubbing | `film.py subs`, `dub` | OmniVoice | plugin ComfyUI-OmniVoice-TTS | lips keep the first language |
| Episodes: facts, threads, recap, teaser, join | `series.py` | none | none | |
| Copy or design a voice | `media.py voice clone`, `design` | OmniVoice | same plugin | clone only with consent on record |
| Sound effect | `media.py sfx make` | stable_audio_3_small_sfx + t5gemma_b_b_ul2 | core | |
| Song, music, score | `media.py song make`, `score` | yue2_3b_int8_convrot | core YuE2 | length is not exact: trim |
| Voice off a song (karaoke), voice alone, stems | `media.py audio stems` | hdemucs_high_trained | plugin audio-separation-nodes-comfyui | listen |
| Trim, join, mix, gain, eq, denoise, loudness, pitch ... | `media.py audio trim` ... | none | core, FFmpeg | |
| Speech to text | `look.py check` | whisper-large-v3-turbo | none, own script `kitlib/hear.py` | |
| Letters, pages, book | `manga.py` | none | none | the model never draws letters |
| Dots, speed lines, mood marks, leaning panels | page file and book.json | none | own script | tones: black and white only; print: `scale` 2 |
| A long film as a table | `scan.py` | whisper-large-v3-turbo | none | study only |
| Reel from finished manga pages | `manga.py reel`, then `film.py cut` | none | none | |

Text encoder for all H3 pictures and clips: qwen3vl_32b_minimax_h3_nvfp4_awq.

Own plugins: `setup/plugin.py`.

Installed, used by no command: comfyui-kjnodes, comfyui-videohelpersuite, ComfyUI-Whisper.
