# 微信表情透明 240 九宫格版 / WeChat Sticker Transparent 240 Grid

## 中文说明

### 这是做什么的？

这是一个用于制作微信表情九宫格物料的 Codex skill：从一张参考图默认生成一张带纯绿幕 `#00FF00` 的无文字 3×3 九宫格母图，默认移除边缘连通绿幕，并可在提示词禁止主体使用绿色时清理封闭绿幕后恢复真实透明，按安全边距拆成 9 个独立表情，并输出 240×240 与 500×500 RGBA PNG、浅色/深色预览、动画提示词和验收结果。

它还支持第二种输入：用户直接提供已有 MP4 时，将 MP4 作为动画源逐帧裁切、去除边缘连通背景、缩放并压缩为微信透明 GIF。这个路线不会重新生成视频，也不会调用付费视频 API。

### 什么时候使用？

- 用户明确要求“九宫格”“3×3 母图后拆分”。
- 用户提供食物参考图并需要 9 张透明微信表情。
- 用户提供已有 MP4，并明确要求按微信规格转换透明 GIF。

不适用于只做普通单张生图，也不把已有 MP4 自动上传或重新生成视频。

### 核心规则

- 生图前展示 9 个反应和完整英文提示词；收到明确确认前不调用生图。
- 静态母图默认使用 RGB 纯绿幕 `#00FF00`，除非用户明确指定其他背景；绿幕是中间母图底色，透明 PNG 仍由后处理输出。
- 图片母图必须是正方形、可被 3 整除；默认每格保留 24px 透明安全边距。
- 不把查看器棋盘格或绿幕误认为真实透明；默认只从画布边缘连通区域移除绿幕。默认绿幕提示词禁止主体使用绿色，因此可用 `--remove-enclosed-green` 清理人物缝隙中的封闭绿幕；如果主体本身需要绿色，停下来改背景或关闭该选项。
- 默认使用 `#ff00ff` 洋红键控底，避免误删绿色食材。
- 已有 MP4 路线输出 240×240、无限循环、全帧透明、严格小于 500000 字节的 GIF，并保留原始 MP4。
- 如果 MP4 本身是 3×3 动画母片，必须逐帧拆成 9 条动画，不能只裁第一帧或把整张九宫格缩成一个 GIF。
- AI 生视频是独立的付费阶段；静态交付后必须等待新确认，AI 视频下载后还要等待 GIF 转换确认。用户明确要求处理已有 MP4 时，不进入 AI 生视频闸门。

### 主要文件

```text
SKILL.md                         # 中文执行规范 / Chinese operational skill
SKILL.en.md                      # English companion documentation
agents/openai.yaml               # 双语显示名和默认提示 / bilingual UI metadata
references/animation-video-workflow.md
scripts/extract_grid_sheet.py
scripts/prepare_transparent_stickers.py
scripts/prepare_transparent_gifs.py
scripts/validate_grid_pack.py
```

### 静态输出结构

```text
主题-九宫格表情/
├── 母图/                         # 生成母图与真实透明母图
├── chroma-sources/               # 9 张洋红键控源图
├── transparent-240/              # 9 张 240×240 RGBA PNG
├── transparent-500/              # 9 张 500×500 RGBA PNG
├── previews/                     # 浅色与深色检查图
├── 生图提示词.md
├── 动画提示词.md
└── 文案.txt
```

### 已有 MP4 输出结构

```text
主题-九宫格表情/
├── 视频/                         # 原始 MP4，扁平保存
└── 透明GIF/
    ├── 编号-主题-240x240-透明.gif
    └── 透明帧/                    # 抽帧检查
```

## English documentation

### What is this?

This Codex skill creates WeChat sticker assets from one reference image. It generates one text-free 3×3 RGB chroma-green master sheet by default, removes edge-connected green by default or explicitly removes enclosed green pockets when the prompt forbids green foreground elements, restores real transparency, splits the sheet into nine independently named stickers, and produces 240×240 and 500×500 RGBA PNGs, light/dark previews, animation prompts, and validation evidence.

It also accepts existing MP4 animation sources. In that route, the MP4 is an input asset: frames are cropped, edge-connected flat backgrounds are removed conservatively, and the result is encoded as WeChat-compatible transparent GIFs. It does not generate a video or call a paid video API.

### When to use it

Use it when the user explicitly asks for a 3×3 grid master sheet, nine split WeChat stickers, or conversion of supplied MP4 files into transparent WeChat GIFs. Do not use it for ordinary single-image generation, and do not upload or regenerate a supplied MP4.

### Workflow contract

1. Before image generation, show the nine reactions and the complete English prompt. Wait for an explicit confirmation. The prompt must require a flat RGB chroma-green screen (`#00FF00`) unless the user explicitly requests another background.
2. Require a square master divisible by three. Use `scripts/extract_grid_sheet.py --input-background green --remove-enclosed-green` for the default green-screen master, or `checkerboard` for a baked checkerboard / `auto` when the source format is unknown. The enclosed-green option is only safe when the prompt forbids green foreground elements.
3. Split all nine cells with a default 24px transparent safety margin. Preserve white cream, eyes, highlights, and natural green ingredients.
4. Use magenta `#ff00ff` keyed sources when keyed extraction is needed; never use broad white/green deletion. If a green foreground object is connected to the green screen, stop and report it.
5. Validate exactly nine keyed sources, nine 240×240 RGBA PNGs, nine 500×500 RGBA PNGs, transparent corners, non-empty subjects, zero visible key residue, and transparent grid boundary strips.
6. For supplied MP4, preserve the original file and encode 240×240, looping, fully transparent GIFs under 500000 bytes. A 3×3 animated sheet must be split on every frame into nine animations before GIF encoding.
7. AI video generation remains a separate paid workflow with a fresh confirmation before generation and another confirmation before GIF conversion.

See [SKILL.en.md](SKILL.en.md) for the detailed English workflow and [references/animation-video-workflow.md](references/animation-video-workflow.md) for the media-route procedures.

## 新增GIF工作流 / Added GIF workflow

支持固定文字层、直接GIF能力核验、连续姿势图集合成、像素采样、制作清单及最终GIF逐帧深浅色预览与版本绑定验收。默认九宫格仍然无字；新增功能不意味着自动生成动画或追加付费任务。详见 [分层GIF工作流](references/layered-gif-workflow.md)。

Adds fixed caption layers, current direct-GIF capability checks, real pose-atlas composition, pixel sampling, production manifests and final decoded-frame light/dark review bound to the GIF revision. The nine-grid default remains text-free. Animation generation and paid retries require the appropriate user scope. See the [English workflow](SKILL.en.md#layered-captions-direct-gif-and-revision-bound-review).
