# WeChat Sticker Transparent 240 Grid — English Skill Reference

## Purpose

This skill creates a text-free 3×3 WeChat sticker master sheet from one reference image. Every generated static master defaults to an RGB chroma-green screen (`#00FF00`); the workflow removes edge-connected green by default, or explicitly removes enclosed green pockets when the prompt forbids green foreground elements, then restores true transparency, splits the sheet into nine safe individual stickers, and validates the resulting 240×240 and 500×500 RGBA PNGs.

It also supports an existing-MP4 route: when the user supplies MP4 files and explicitly asks for WeChat GIF conversion, treat those files as the animation source. Crop and process the frames, remove only edge-connected flat backgrounds, and encode transparent GIFs. Do not generate a video, upload the MP4, or call a paid video API in this route.

## Scope and routing

- Use this skill only when the user asks for a “3×3 grid”, “nine-grid master”, or “split the grid into nine stickers”.
- If the user supplies only a static reference image, follow the static PNG workflow.
- If the user supplies an existing MP4 and asks for GIF conversion, follow the existing-MP4 workflow below. A clear conversion request is sufficient authorization for local processing; merely attaching an MP4 for inspection is not.
- If the user asks to create animation from static PNGs, first choose direct GIF, pose-frame composition, explicitly requested light motion or AI video; only the AI-video route uses the separate MP4 gate. Never infer paid video authorization from an earlier static confirmation.
- Do not change `/Users/alex.feng/微信表情包/.codex/skills/wechat-sticker-transparent-240/` during ordinary grid tasks unless the user explicitly requests joint maintenance; this grid skill owns its own scripts and references.
- Unless the user explicitly requests another background, every static image-generation prompt must require a flat RGB chroma-green screen (`#00FF00`) across the cells and the gaps. The green screen is an intermediate master background, not the final transparent sticker background.

## Static image workflow

Before calling the image generator, confirm or state:

- the reference image and food name;
- no Chinese, English, letters, numbers, logo, signature, or watermark in the artwork;
- the nine reactions and their left-to-right, top-to-bottom order;
- emoji as visual motifs only, never rendered Unicode glyphs;
- whether the delivery is static only or will later include animation.

The final English image prompt must begin with the fixed prompt block in the Chinese `SKILL.md`, then add the actual nine reaction cues and the subject-specific constraints. Show the complete prompt and wait for explicit confirmation before calling `image_gen`. Submit one grid-sheet generation task at a time; if the master is invalid, stop and repair or regenerate rather than blindly splitting it.

The master must be square and divisible by three. For the default green-screen master, use `scripts/extract_grid_sheet.py --input-background green --remove-enclosed-green`; it removes the green screen, including enclosed green pockets between character parts, then recovers alpha, preserves white foreground details, shrinks each cell proportionally, and keeps a default 24px transparent safety margin. This option is safe only when the image prompt forbids green foreground clothing, props, food, or decorations. Use `--input-background checkerboard` only for a baked checkerboard and `--input-background auto` when the source format is unknown. Use `#ff00ff` for keyed crops so green ingredients are not deleted. If a green foreground object is connected to the green screen, stop and report it rather than broadening color deletion.

Run the skill-owned scripts for 240×240 and 500×500 outputs. Never use broad color deletion to remove halos or backgrounds. If the validator finds only exact low-alpha key residue, use `scripts/clean_exact_key_residue.py` once with `--alpha-max 2` and validate again.

## Static validation

The final evidence must prove:

- exactly 9 keyed source PNGs;
- exactly 9 240×240 RGBA PNGs;
- exactly 9 500×500 RGBA PNGs;
- transparent corners and non-empty subjects;
- zero visible exact key-color residue;
- a square RGBA master with transparent 3×3 boundary strips;
- one-to-one agreement among numbering, filenames, labels, and animation prompts.

Generate and inspect both light and dark previews. Confirm that no checkerboard, white square, magenta edge, clipped topping, clipped hand, clipped heart, or detached cross-cell fragment remains.

## Existing MP4 → WeChat transparent GIF

This is a conversion route, not a video-generation route.

- Do not call `image_gen`, a video-generation platform, an upload connector, or a paid video API.
- Keep the source MP4 in a flat `视频/` directory and never overwrite it.
- Inspect dimensions, duration, frame rate, background type, and naming before conversion. If the user only asks for inspection, stop after inspection.
- For one MP4 per sticker, use the skill-owned `scripts/prepare_transparent_gifs.py`, optionally passing a matching 500×500 transparent PNG directory through `--reference-dir`. Use `--remove-enclosed` only when a closed interior background is confirmed to be a flat plate rather than artwork.
- For one MP4 containing an animated 3×3 sheet, split every decoded frame using the same 3×3 cell boundaries, label order, and 24px safety margin. Then encode nine independent GIFs. Never crop only the first frame, and never scale the entire grid into one GIF.
- Preserve the animation timing. If the source is not approximately four seconds, the grid cannot be determined, or the subject is already clipped, report the problem instead of silently fabricating frames or changing the timeline.

Default WeChat GIF contract:

- 240×240;
- approximately 4 seconds;
- infinite loop;
- every frame contains transparent pixels;
- each file is strictly smaller than `500000` bytes;
- original MP4 is retained;
- light and black-background keyframes show no square plate, checkerboard, or visible magenta residue.

For independent MP4 inputs, the standard command is:

```bash
python3 scripts/prepare_transparent_gifs.py \
  <sticker-01.mp4> <sticker-02.mp4> \
  --out-dir <GIF-output-dir> \
  --frames-dir <transparent-frames-dir> \
  --reference-dir <transparent-500-dir>
```

The script keeps 240×240 and tries 10/8/6/5 FPS with progressively smaller palettes and stronger compression before lowering dimensions. High-motion stickers may use lower FPS, but size should not be reduced first.

## AI video gate

For AI-generated videos only, static PNGs and animation prompts must be complete before asking for a fresh confirmation. Report the intended inputs, model, duration, aspect ratio, resolution, subtitle setting, estimated cost, failure handling, and MP4 output directory. After all MP4s are downloaded, stop again and wait for a separate explicit GIF-conversion request. This second gate does not apply when the user has already supplied an MP4 and explicitly requested local conversion, but it does apply when the MP4 is merely provided for inspection.

## Output layout

```text
theme-grid-stickers/
├── 母图/                       # generated and transparent masters
├── chroma-sources/             # 9 magenta-keyed source crops
├── transparent-240/            # 9 RGBA PNGs
├── transparent-500/            # 9 RGBA PNGs
├── previews/                   # light/dark validation previews
├── 视频/                       # supplied MP4 sources, flat
├── 透明GIF/                    # flat GIF outputs and transparent frames
├── SKILL.md / SKILL.en.md
├── 生图提示词.md
├── 动画提示词.md
└── 文案.txt
```

## Layered captions, direct GIF and revision-bound review

For animation, layered text or batch progress, read [layered-gif-workflow.md](references/layered-gif-workflow.md) and use this skill's own `scripts/sticker_animation.py`. Preserve the text-free grid default. Add captions only for an explicitly requested captioned derivative; generate text-free art and keep captions fixed across all frames. A multi-pose animation atlas is a time sequence for one action, distinct from the nine independent stickers in a 3×3 sheet.

Route direct animated GIF output, genuine pose-frame composition, explicitly selected light motion, and supplied MP4 conversion separately. Verify the CURRENT model, tool fields, reference-image/alpha support and account eligibility before direct GIF generation. GPT Image 2.6 supports animated GIF in official documentation verified on 2026-11-06; this does not prove that every wrapper exposes it. A current request for N GIFs authorizes the covered route and local encoding, not extra paid attempts; do not require an artificial MP4 stage. Existing AI-video gates still apply to that route, and static-only tasks stop after static delivery.

Use `plan` for a non-overwriting production manifest and character invariants; `compose` for GIF/PNG frames/atlas to fixed-size GIF with optional captions, with `--pixel` for nearest-neighbor pixel art. Keep 240×240 and strictly less than 500000 bytes; preserve timing and actual poses rather than silently shrinking or dropping frames. Frame counts are task-dependent. Only use edge-connected chroma removal after confirming that the key color is not foreground.

Run `review` on the FINAL delivered GIF to extract every numbered frame, native-size light/dark sheets, actual-timing player, technical audit and pending review. Inspect faces, hands, accessories, captions, normal playback and loop seam. Scores only nominate possible defects. Run `check` after actual inspection; review binds to SHA-256 and is invalid after revision. Keep technical, assistant visual, user acceptance and platform status separate. Leave playback pending without actual playback evidence. Preserve uncaptioned sources and user originals; no paid retry without scope and cost authorization.
