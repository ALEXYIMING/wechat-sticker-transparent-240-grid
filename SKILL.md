---
name: wechat-sticker-transparent-240-grid
description: 明确要求九宫格、3×3 母图拆成 9 张独立微信表情，或逐帧拆分已有 3×3 动画母片时使用。支持反应抽选、键控和原生透明母图、双尺寸 PNG 与 GIF 验收。仅指定九张、九个姿势或普通 MP4 不默认走宫格。
---

# 微信表情透明 240 九宫格版

独立维护本目录的脚本和参考资料。普通宫格任务不改逐张技能。工作流变化时同步 [English reference](SKILL.en.md) 和 [README](README.md)。

## 按输入确定下一步

- **已有母图**直接检查和拆分，不重画。九个独立聊天反应与一个动作的九帧序列分开处理。仅要反应清单或提示词时到此为止。
- **从参考图做新母图**先查看参考，识别身份、比例、主色、线条、材质与不可改变的细节。已有角色卡优先。默认无文字、无字母数字、无水印、无分割线，Emoji 只转为画面元素。
- **已有 MP4** 仅检查时保持只读。明确转 GIF 时直接做本地转换，不调用生图或视频平台。见[已有视频处理](references/animation-video-workflow.md)，3×3 母片用 `--grid-labels`，逐帧拆为九条，勿把整张母片缩成一张动图。
- **字幕、动图或制作清单**见[分层和最终验收](references/layered-gif-workflow.md)。无字项目 `plan` 加 `--no-captions`。连续动作图集按时间顺序用 `compose --grid 列数 行数`，不套用独立反应抽选。

## 新作只生成一张母图

1. 读取[固定英文底稿与反应库](references/grid-prompt.md)。尊重用户指定顺序。其余格子用 `python3 scripts/choose_reactions.py`，24 选 9 不重复，四类各至少一个。可传 `--fixed 困惑歪头 偷偷观察` 固定前几项，`--seed` 可复现。自定义项的空 cue 需补成英文。核对相似姿势，按行记录中文、英文和种子。用户指定优先。
2. 默认沿用纯绿幕 `#00FF00` 和固定英文底稿。绿色前景与绿幕冲突时保留主体颜色，优先改为工具支持的真实透明，或用不冲突的品红幕。用户指定背景按要求执行。原生透明使用 `transparent_background: true`，色幕使用不透明输出。不要混写绿幕、品红幕和透明。
3. 先展示九项中文反应和完整英文最终提示词，等用户明确确认后，才用参考图提交一次 1:1 母图生图。接口可选尺寸时在授权范围内按每格有效分辨率选取。保留原母图，检查格数、顺序、相似动作、手脚、道具和边界。额外付费重试、修正或变体先展示当前结果和拟改项、数量与费用，获准后执行。

## 拆分与验证

命令相对本技能目录，使用新目录。需 Pillow、NumPy 和 OpenCV。先看原图，脚本实际检查 Alpha、四边、两条水平和垂直分界、空格。真实透明直接保留。自动仅识别透明或均匀绿幕、品红幕。确认是烘焙棋盘格才用 `--input-background checkerboard` 并核对浅色主体。默认只移除边缘连通色幕。仅确认主体无相似绿色且存在封闭幕布时加 `--input-background green --remove-enclosed-green`。

```sh
python3 scripts/extract_grid_sheet.py 母图/源图.png \
  --transparent-sheet 母图/透明.png --transparent-crops 母图/透明单格 \
  --keyed-crops chroma-sources --base-name 主题 --safe-margin 24 \
  --labels 哭泣 困惑 震惊 得意 搞怪 侧目 怀疑 偷看 躺平
python3 scripts/prepare_transparent_stickers.py 母图/透明单格/*.png \
  --pack --sizes 240 500 --out-dir 成品
python3 scripts/validate_grid_pack.py --source-dir chroma-sources \
  --dir-240 成品/transparent-240 --dir-500 成品/transparent-500 \
  --master 母图/透明.png --safe-margin 24 --matte-source green
python3 scripts/make_grid_previews.py --master 母图/透明.png \
  --dir-500 成品/transparent-500 --out-dir 成品/previews
```

- 例中标签换成实际顺序。校验用 `--matte-source green|magenta|native` 表示实际抠过的幕色或原生透明。归档用 `--key-color` 默认品红，仅用于键控副本，成品始终从透明单格直接导出。保留中文主题、编号及反应。像素画在拆分和导出两步都加 `--pixel-art`。
- 如果正方形边长不整除 3、实测九格均等且分割带干净，拆分时可显式加 `--normalize-grid`，仅整图补 1–2 个透明像素。遇到跨格、偏移、空格、非方形时先修复或核对实际裁切框。不能靠事后缩小掩盖截断。低透明精确键色残点仅在核实后对工作副本用 `scripts/clean_exact_key_residue.py --alpha-max 2`，再从源重建预览与验收。
- 核对九个编号、文件名、含义与首帧。实际查看 240 双底和 500 细节，检查重复、残色、白底、手脚、动效和亮色配料。核对 `audit.json` 的浅深底低对比提示。视频按[转换说明](references/animation-video-workflow.md)查看成品残色帧，只清理已核实的格子。单格不足 500 时说明放大。记录实际采用的 `生图提示词.md`，项目与可写的本次默认生图输出目录各一份。每张独立编写 4 秒动画提示词，引用对应 500 首帧并描述动作与复位，文字固定，无字不添字。

静态交付后停止。若另需付费视频，先列模型、参数、输入编号、费用上限、失败处理和目录，收到当前确认才上传和提交。下载后再次等待用户检查并确认 GIF 转换。直接 GIF 或姿势合成按已授权路线执行。最终 GIF 240×240、默认约 4 秒、无限循环、全帧透明、严格小于 500000 字节；用 `review` 解码，实际播放两轮看接缝，审查与文件哈希绑定，未播放时留待审。
