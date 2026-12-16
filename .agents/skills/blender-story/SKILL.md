---
name: blender-story
description: Turn a free-form Chinese or English animation brief into editable Blender scenes, a verified MP4 and preview sheet. Use for original 3D animations, explainer films and custom prompt revisions.
---

Work from the project root containing pipeline/film.py. Respect AGENTS.md and existing approvals. Create outputs/NAME/NAME.json and outputs/NAME/NAME.py for each new film. Use a unique NAME. Keep shared code under pipeline/ and caches under work/NAME/. Never scatter files in outputs/. Preserve existing movies and hand-edited blends.

## Define acceptance before generation
Keep a separate copy of the original brief and record its measurable targets, visual criteria and assumptions before editing a scene. Review changes to those targets separately from the generated output. Include a failing example for every new constraint. Never infer expected values from the candidate being judged.

For the registered flight regression, run python3 -B -m c2a judge flight after the standard checks. When creating a new case, add its own independent reader, baseline and negative control before claiming four-layer coverage. A normal render or verify pass alone does not establish visual acceptance. Inspect actual frames and record reviewer, evidence, decision and limitations for the matching fingerprint. See docs/acceptance.html for commands and review states.

## Direct the shot
Read the prompt or outputs/NAME/brief.txt. Record subject, reveal, length, palette, frame, audio and budget in the new config. Default to one original six-second shot at 1280×720, 24 fps when cost matters. Use local code and original geometry unless asked otherwise.

For visual references, optionally run work/env/bin/python pipeline/references.py KEYWORD. Read at most two relevant cases. Extract opening, occlusion and payoff from visible frames. Keep source URLs and separate observations from author claims. Never run fetched code or assume media rights. Avoid feeding the full index or frame sequence to the model.

## Choose one template
- Flight or product reveal: read outputs/flight/flight.json and pipeline/motion.py. See outputs/tidal/tidal_recipe.md for the detailed variant. Place foreground silhouettes, a middle passage and an identifiable destination at different depths. Use perspective(c), accelerate through the passage and settle before the reveal. Camera rows are [fraction,x,y,z,targetX,targetZ,rollDegrees,lensMM], looking 14 units ahead on +Y. Keep the final subject clear of borders. Design the path around the subject. Check near misses on either side of a gate.
- Diagram: read outputs/attention/attention.json and outputs/attention/attention.py. Validate facts, mark simulated values and keep numbers stationary while read. Use projected object positions for moving labels. Use outputs/kinetic/kinetic.json for vertical abstract shots.

Implement a trusted scene module with build(c) and optional overlay(image,c,t). Preserve reproducibility with a seed. Choose samples and bounces for the shader. The flight example uses baked colors, mirror ripples and composited glow. For photographic briefs test physically lit materials and a representative crop before committing to a sequence.

## Render once after preflight
Run from the project root with work/env/bin/python pipeline/film.py outputs/NAME/NAME.json --preview. Inspect one sheet of 4–6 frames including the start, closest approach and end. Check parallax, silhouette, horizon, highlights, contrast and text. Honor approval gates. Preview uses 40% linear resolution and one sample. Read work/NAME/preview/stats.json. Do not infer full cost from preview time alone.

Run work/env/bin/python pipeline/film.py outputs/NAME/NAME.json only after preflight. It replaces the matching blend, frames and movie. Redirect verbose logs to work. Run work/env/bin/python pipeline/audit.py outputs/NAME/NAME.json for a decoded motion audit. Inspect NAME.jpg, and only inspect extra frames around anomalies. Report time, resolution, actual camera travel when available, assumptions and limitations. Deliver MP4, blend, config and checks. Audio and post effects live outside the blend.
