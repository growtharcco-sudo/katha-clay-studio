# Film engine (Blender Cycles)

The new Katha Clay look: real light, soft clay, moving camera. The old three.js engine (engine/, pipeline/) still works.

| File | What it does |
|---|---|
| clay.py | renderer settings, clay materials, shapes, water/hair strands, sky and light |
| cast.py | characters: Shiva (approved design), King (Bhagiratha, needs Samrit's yes before posting) |
| ganga.py | film 010: sets (Kailash above the clouds, inside the hair, the valley) and ten shots, one function each |
| sound.py | drums, strings, conch, river, impact, all made in code; mixes both languages |
| overlay.html / overlay.py | titles, captions, counter, impact graphics; one version per language |
| preview.py | quick stills on one sheet: `python film/preview.py films/<id> out.png 270 10 hook:.5 end:.5` |
| render.py | renders frames, used by .github/workflows/film.yml on 20 machines |

## Make a film
1. Script in work/<id>/script.json, then `python pipeline/voice.py work/<id>` and `python film/sound.py work/<id>`.
2. Write the shots, check them with preview.py. Test EVERY line of the timeline: a crash in one shot stops the render.
3. Copy timeline.json, ui.json, script.json, report.json, mix_*.flac to films/<id>/. First push job.json with
   `{"w": 270, "samples": 10, "step": 2}` (about 5 minutes) and check movement, then `{"w": 1080, "samples": 24, "step": 1}`.
4. Change films/<id>/RENDER and push. The finished videos land on the `preview` branch. Nothing is posted.
5. Independent review (REVIEW.md), send to Samrit, and only then queue the posts.

Rules learned: only skin gets subsurface light (3x faster); no petals or foam across a deity's face;
keep subjects above the captions (captions sit at 73% of the height); haze must equal the horizon colour.
