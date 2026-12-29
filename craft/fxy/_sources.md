# Sources of fxy cards
Works studied in full or in large parts; single web articles stand in each card. First and second pass 28 Dec, fourth pass 29 Dec 2026 (numbers checked again; grain by brightness and order of colour steps corrected).

1. **The Visual Effects Guide to DaVinci Resolve 20**, Damian Allen, Tony Gallardo, Dion Scoppettuolo, Blackmagic Design, 2025. Free official download, all rights reserved: own words only. https://www.blackmagicdesign.com/products/davinciresolve/training
   Read: lessons 1 to 5 (black and white point, split screen, sky, sign on a van, green screen with helper masks); 6 and 7 (titles, movement) in the third pass. Good for: order of steps, masks by halves, difference view, frozen patch under changing light. Left out: menus of that program.
2. **Advanced Visual Effects in DaVinci Resolve 20**, Damian Allen, Dion Scoppettuolo, Blackmagic Design, 2025. Same page, same terms.
   Read: lessons 2 to 5 (three keys, colour of the old ground, light over the edge, glass reflection, dry street to rain, camera solve, far things in haze, fog with patches); 1 is a 3D fly-through, little use. Error: says middle grey is 0.5 in linear light; the usual value is 0.18 (work 4 has it right). Its rain is started 48 frames early, its text once says 24.
3. **Natron user guide 2.5**, Natron documentation authors, 2024, CC BY-SA 4.0. https://natron.readthedocs.io/
   Read: theory of compositing, roto, tracking, colour, do's and don'ts, spill as mask; from the node reference LightWrap, EdgeExtend, EdgeBlur, Despill, Merge (all blend formulas), SeGrain (film grain in numbers). Its chapters on keying and noise removal are empty. Left: the other nodes, installation, scripting. Worth a look when a new filter is built: Keyer, G'MIC filters.
4. **Cinematic Color: From Your Monitor to the Big Screen**, Jeremy Selan, VES Technology Committee, 2012. Free white paper, no open licence stated: own words only. https://cinematiccolor.org/
   Read: 1 to 4.5 (3.2 in part) and the appendix. Good for: which work in which light values, lamps in the blur, rings, steps, checks some stops up and down. Left out as no use here: lookup tables, file formats, cinema projection, camera systems.
5. **Blender Manual 5.3**, Blender Documentation Team, CC BY-SA 4.0. https://docs.blender.org/manual/en/latest/
   Read: 23 pages: keying, spill, difference key, masks, tracking, solving, plane track, 2D stabilising, fluid (gas, fire, noise, liquid, spray, thickness, flow). Good for: choice of tracks, faults of steadying, what makes fire, smoke and water look large or small. Left: all the rest; for a real 3D simulation start at Physics, Fluid, and at Compositing.
6. **Fluid Simulation, SIGGRAPH 2007 course notes**, Robert Bridson, Matthias Mueller-Fischer, 2007. On the author's university page, no open licence: own words only. https://www.cs.ubc.ca/~rbridson/fluidsimulation/fluids_notes.pdf
   Read: 1, 5, 6 (start and 6.4), 7, 8, 9 (start). Good for: what moves smoke and water, why swirls and clear borders matter, rings and walls. Left: 2 to 4 and the rest of 6 and 9: mathematics of solvers. Only needed if we ever write a simulator.

Web articles used more than once
- Andrea Geremia, Supervisor notes, https://www.andreageremia.it/supervisor_notes.html : checked again: "dial it back" is 20 to 30% less; order black, white, contrast, grain, edges, defocus.
- Compstart, Compositing tech check, https://compstart.pro/lessons/tech-check : checked again: black by adding, not multiplying; grain by amount, size and channel, also in the middle tones; it says nothing on grain in dark against bright.
- VFX Voice, Secrets behind stock effects elements, https://vfxvoice.com/the-secrets-behind-stock-effects-elements/
- befores and afters, creature into practical rain, https://beforesandafters.com/2020/03/11/when-you-need-to-comp-a-cg-creature-into-practical-rain-plates/
- Genkosha, Ozawa Kazunori (Japanese): fire https://genkosha.pictures/movie/19091027609 (loop of about 8 drawings, checked again), smoke https://genkosha.pictures/movie/19091928111 , water https://genkosha.pictures/movie/19091827924

Own tests: the lines in recipes, elements and light-maths were run on a finished take and looked at (ffmpeg 8.0, no GPU).

Searched and not found free and complete: a handbook of matte painting, of holograms and magic light, of moving-camera work without a paid program.
