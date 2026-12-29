# Kitty: works read, second pass of 2026-12-28

**Digital Preservation Handbook**, 2nd ed., Digital Preservation Coalition, 2015. https://www.dpconline.org/handbook. Open Government Licence v3.0.
Read: Getting started; Acquisition and appraisal; Retention and review; Storage; Preservation action; Metadata and documentation; Risk and change management; Fixity and checksums; File formats; Information security; Moving pictures and sound. Good for: sums, intake, what to keep, rhythm of checks. Its advice on several stores does not apply here (owner's decision). Left: institutional policy, cloud services, legal chapters.

**Site Reliability Engineering**, Beyer, Jones, Petoff, Murphy (eds.), Google / O'Reilly, 2017 web edition. https://sre.google/sre-book/table-of-contents/. CC BY-NC-ND 4.0: read and cite, do not adapt the text.
Read: ch. 5, 6, 8, 9, 12 to 17, 26; in part 7, 24, 25, 27; appendices B to E. Good for: finding faults, incidents, deletion, tests, way back. Third pass: ch. 27 and appendix E whole (each question on a checklist stands for a past failure; read the list again yearly), start of 31. No use for us: load balancing, consensus, management.

**Creating and Archiving Born Digital Video**, parts I to IV, FADGI, 2014. https://www.digitizationguidelines.gov/guidelines/video_bornDigital.html. US federal work; no licence line found.
Read: I and III; II only in part; IV was not available in full. Good for: masters, conversions, FFV1. Later: II, case histories of archives, if a lossless master is built.

**Pro Git**, 2nd ed., Scott Chacon, Ben Straub. https://git-scm.com/book/en/v2. CC BY-NC-SA 3.0.
Read: ch. 2, 5 (commit guidelines), 7 (reset, debugging, rewriting), 10 (maintenance, recovery). Good for: taking back, finding the breaking change. Left: servers, GitHub, other internals. Useful from ch. 10 if the kit's repository ever grows: `git count-objects -vH` shows its size (1.5 MB packed today), `git verify-pack -v` the largest things in it.

**Blender Studio, Pipeline and Tools**, web documentation, state of 2026. https://studio.blender.org/tools/. Content CC BY 4.0, tools GPL.
Read: design principles, workflow, naming, asset pipeline, editorial, convention checker, render review, backups; Pipeline proposal 2019. Good for: names, versions, one owner for each part, checks before publishing. Pattern worth copying: each check answers pass or fail with a message, may offer a repair, and all run again after a repair. Third pass: guides for artists (storyboard, animation and its testing, lighting, effects, editorial, final render). Left: add-ons, cloudrig, their Linux setup.

**ComfyUI documentation**, Comfy Org, 2026. https://docs.comfy.org. GPL-3.0 repository.
Read: troubleshooting (all), update, startup flags, system requirements, dependencies, models, server routes, workflow metadata and API format, registry standards; custom nodes: properties, lifecycle, images, tensors, lists, lazy inputs, hidden inputs, node replacement, V3 migration; execution model in part. Good for: every fault in ComfyUI, node code. Fourth pass: the changelog up to 0.50.0 (`kitty/releases`). Later: page scripts (js), node expansion and loops, subgraphs, tutorials for single models. The pages change: read them fresh at an update.

**A Manual for TV Anime Series Production Assistants**, Association of Japanese Animations, 2020, English 2021. https://aja.gr.jp/jigyou/ikusei. Copyright of the makers.
Read here: video editing and work after completion. The rest belongs to bossy.

**The Debugging Book**, Andreas Zeller. https://www.debuggingbook.org. CC BY-NC-SA 4.0, code MIT.
Used: Introduction to Debugging, through revy's notes. Later: Reducing failure-inducing inputs, Statistical debugging.

Single pages, linked in the cards: IDA DIY Digital Preservation (Linda Tadic, 2025); Google engineering practices; The Mayhem Co on dailies; Production Designers Collective; model cards of RMBG-2.0 and OmniVoice.

Not read, worth a look later: Preserving Moving Pictures and Sound (Richard Wright, DPC Technology Watch 12-01, 2012), on what lossy steps do over years; NDSA Levels of Digital Preservation, as a yardstick (protect, know, monitor, repair).
