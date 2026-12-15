# 微信表情透明 240 九宫格版 / WeChat Sticker Transparent 240 Grid

## 中文说明

### 这是做什么的？

这是一个用于制作微信表情九宫格物料的 Codex skill：从一张参考图默认生成一张带纯绿幕 `#00FF00` 的无文字 3×3 九宫格母图，默认移除边缘连通绿幕，并可在提示词禁止主体使用绿色时清理封闭绿幕后恢复真实透明，按安全边距拆成 9 个独立表情，并输出 240×240 与 500×500 RGBA PNG、浅色/深色预览、动画提示词和验收结果。

它还支持第二种输入：用户直接提供已有 MP4 时，将 MP4 作为动画源逐帧裁切、去除边缘连通背景、缩放并压缩为微信透明 GIF。这个路线不会重新生成视频，也不会调用付费视频 API。

### 什么时候使用？

- 用户明确要求“九宫格”“3×3 母图后拆分”。
- 用户明确要求一张母图拆成 9 个独立反应。
- 已有 3×3 MP4 需要拆为九条透明 GIF。

不适用于只做普通单张生图，也不把已有 MP4 自动上传或重新生成视频。

### 核心规则

- 生图前展示 9 个反应和完整英文提示词；收到明确确认前不调用生图。
- 静态母图默认使用 RGB 纯绿幕 `#00FF00`，除非用户指定其他背景或前景与绿色冲突；绿幕是中间母图底色，透明 PNG 仍由后处理输出。
- 确认方形母图均等分格后，可用 `--normalize-grid` 统一补齐至可被 3 整除；默认每格保留 24px 透明安全边距。
- 不把查看器棋盘格或绿幕误认为真实透明；默认只从画布边缘连通区域移除绿幕。默认绿幕提示词禁止主体使用绿色，因此可用 `--remove-enclosed-green` 清理人物缝隙中的封闭绿幕；如果主体本身需要绿色，停下来改背景或关闭该选项。
- 真实透明直接保留，绿色前景优先原生透明或洋红幕。成品从透明单格直接导出，洋红副本只归档。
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

### Workflow

Use [SKILL.md](SKILL.md) for Chinese instructions, [SKILL.en.md](SKILL.en.md) for the equivalent English workflow and [grid-prompt.md](references/grid-prompt.md) for the bilingual reaction table. Show all nine reactions and the complete English prompt before generating one sheet with explicit approval. Inspect cell boundaries and use transparent crops directly. Supplied grid videos use local conversion. Paid video generation and subsequent GIF conversion each require a separate confirmation. See [layered captions and GIF review](references/layered-gif-workflow.md).
