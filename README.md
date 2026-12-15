# 微信表情透明 240 九宫格版 / WeChat Sticker Transparent 240 Grid

把一张 3×3 母图拆成 9 张透明微信表情，或把一条九宫格视频拆成 9 个透明 GIF。仅处理已有素材时，脚本在本地运行。

## 一键安装

**发给 Agent 安装**。把下面整段复制到支持文件操作的 Agent 对话框里。

```text
请从 https://github.com/ALEXYIMING/wechat-sticker-transparent-240-grid 安装微信表情技能。
仓库根目录就是技能目录。请以 wechat-sticker-transparent-240-grid 为技能名，安装到当前 Agent 的用户级技能目录。
同名版本先核对，保留本地修改。检查 SKILL.md、脚本和依赖，告诉我安装路径和用法。只做安装检查，不生成图片或视频。
```

**终端安装**需要 Git 和带 npx 的 Node.js。按工具选一条即可，命令会安装到用户目录并自动确认。已有同名技能请先备份本地修改。

**Codex**

```sh
npx -y skills add ALEXYIMING/wechat-sticker-transparent-240-grid -g -a codex -y
```

**Claude Code**

```sh
npx -y skills add ALEXYIMING/wechat-sticker-transparent-240-grid -g -a claude-code -y
```

成功时会列出 1 个技能。新开对话，发送「用 `$wechat-sticker-transparent-240-grid` 列出九个不同的聊天反应，先不出图。」即可试用。若未识别，重启 Agent 后再试。也可以用 [Codex 内置安装器或手动安装](https://github.com/ALEXYIMING/wechat-sticker-skills/blob/main/INSTALL.md)。

## 运行脚本前

拆图和验收需要 Python 3、Pillow、NumPy 和 OpenCV。请在准备用来运行脚本的虚拟环境中安装缺少的依赖。已有可用的 `cv2` 时，无需再装另一种 OpenCV 包。

```sh
python3 -m pip install "Pillow>=9.1" numpy opencv-python-headless
```

在安装后的技能目录执行 `python3 scripts/extract_grid_sheet.py --help` 可以检查拆图入口。具体制作步骤见 [SKILL.md](SKILL.md)。

## 中文说明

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

### Quick install

Use the **Codex** or **Claude Code** command above for a first-time user installation. It requires Git and Node.js with npx. Choose one command, back up any edits to existing skills first, and start a fresh chat after installation. See the [installation guide](https://github.com/ALEXYIMING/wechat-sticker-skills/blob/main/INSTALL.md) for project scope, dependency checks and manual setup.

### What is this?

This Codex skill creates WeChat sticker assets from one reference image. It generates one text-free 3×3 RGB chroma-green master sheet by default, removes edge-connected green by default or explicitly removes enclosed green pockets when the prompt forbids green foreground elements, restores real transparency, splits the sheet into nine independently named stickers, and produces 240×240 and 500×500 RGBA PNGs, light/dark previews, animation prompts, and validation evidence.

It also accepts existing MP4 animation sources. In that route, the MP4 is an input asset: frames are cropped, edge-connected flat backgrounds are removed conservatively, and the result is encoded as WeChat-compatible transparent GIFs. It does not generate a video or call a paid video API.

### When to use it

Use it when the user explicitly asks for a 3×3 grid master sheet, nine split WeChat stickers, or conversion of supplied MP4 files into transparent WeChat GIFs. Do not use it for ordinary single-image generation, and do not upload or regenerate a supplied MP4.

### Workflow

Use [SKILL.md](SKILL.md) for Chinese instructions, [SKILL.en.md](SKILL.en.md) for the equivalent English workflow and [grid-prompt.md](references/grid-prompt.md) for the bilingual reaction table. Show all nine reactions and the complete English prompt before generating one sheet with explicit approval. Inspect cell boundaries and use transparent crops directly. Supplied grid videos use local conversion. Paid video generation and subsequent GIF conversion each require a separate confirmation. See [layered captions and GIF review](references/layered-gif-workflow.md).
