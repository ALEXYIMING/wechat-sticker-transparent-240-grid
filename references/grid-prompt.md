## 固定英文风格底稿与随机反应库

默认绿幕版逐字保留下列英文底稿。用户指定另一种画法时保留明确要求。改为原生透明或洋红幕时，同步替换整段背景和间隔描述，最终提示词只保留一种背景。

```text
Create a Meme sticker pack based on the images attached, remixing with 😎😛💕🚀🥳. Use exaggerated internet-reaction expressions, including crying, confusion, shock, smugness, side-eye, and deadpan disbelief, with awkward poses, low-fi cutout textures, and absurd humor.
Create a single square(1:1) RGB green-screen sticker sheet with nine distinct stickers arranged in a 3×3 grid, each showing a different expression, pose, or reaction. Separate the stickers with wide, fully opaque chroma-green gaps. Use a flat pure chroma-green background (#00FF00) behind all stickers. No shadows, gradients, or overlapping elements.
```

这段固定底稿锁定整体风格和绿幕默认值，不锁定每一轮的具体九个格子。每次使用时，在它后面追加本轮随机抽中的 9 个英文反应描述，以及主体参考图、无文字、Emoji 视觉元素、边界安全间隔等动态约束。背景变更也需要随最终提示词一次展示。

反应库固定保存为以下 24 个候选。中文用于和用户对齐，英文短句用于拼接最终生图提示词：

| 分类 | 中文反应 | English prompt cue |
|---|---|---|
| 哭泣 | 奶酪眼泪大哭 | huge crying reaction with stretchy melted-cheese tears |
| 哭泣 | 泪崩缩成一团 | collapsed sobbing reaction, curled into an awkward ball |
| 哭泣 | 委屈啜泣 | hurt pout and tiny sobbing reaction |
| 哭泣 | 崩溃嚎叫 | overwhelmed meltdown with a wide wailing mouth |
| 哭泣 | 边哭边擦眼泪 | crying while clumsily wiping away tears |
| 哭泣 | 感动到失控 | overwhelmed by emotion, joyful tears and trembling hands |
| 困惑/震惊 | 困惑歪头 | confused tilted-head reaction with mismatched uncertain eyes |
| 困惑/震惊 | 脑袋宕机 | brain-frozen reaction with blank unfocused eyes |
| 困惑/震惊 | 瞳孔地震 | extreme shock with trembling oversized pupils |
| 困惑/震惊 | 惊恐后退 | startled recoil with awkward backward steps |
| 困惑/震惊 | 灵魂出窍 | stunned spirit-leaving-the-body reaction, absurd and harmless |
| 困惑/震惊 | 被吓到僵住 | frozen in place after a harmless surprise |
| 态度/怀疑 | 得意墨镜 | smug reaction with oversized dark sunglasses, inspired by 😎 |
| 态度/怀疑 | 挑眉自信 | cocky raised-eyebrow reaction with an awkward confident pose |
| 态度/怀疑 | 尴尬侧目 | awkward side-eye while leaning away |
| 态度/怀疑 | 死鱼眼怀疑 | deadpan disbelief with a flat unimpressed stare |
| 态度/怀疑 | 无语摊手 | speechless shrug with helpless open hands |
| 态度/怀疑 | 扶额不敢相信 | forehead-covering disbelief, quietly horrified but harmless |
| 搞怪/荒诞 | 吐舌搞怪 | goofy tongue-out reaction, inspired by 😛 |
| 搞怪/荒诞 | 社恐躲避 | shy social-avoidance pose hiding awkwardly behind itself |
| 搞怪/荒诞 | 尴尬石化 | embarrassed petrified reaction with stiff tiny limbs |
| 搞怪/荒诞 | 偷偷观察 | sneaky peek from the side with nervous curious eyes |
| 搞怪/荒诞 | 摆烂躺平 | completely defeated lying-flat reaction, absurdly relaxed |
| 搞怪/荒诞 | 假装没看见 | pretending not to notice with a deliberately blank face |

随机规则：

- 每轮默认从 24 个候选中随机抽取 9 个，同一轮不得重复；
- 为保持九宫格情绪分布，四个分类至少各抽中 1 个，再从剩余候选中随机补足 5 个；
- 用户明确指定某些反应时，用户指定内容优先，剩余格子再随机补足；
- 每轮把实际抽中的中文名称、英文 cue 和随机结果记录到 `生图提示词.md`，方便复现和检查；
- 这 9 个随机反应不是视频授权，也不跳过后续英文提示词确认。

英文提示词确认闸门：随机抽取完成后，先向用户展示本轮 9 个中文反应，再展示完整英文最终提示词。未收到用户明确的“确认执行”或同等清晰指令前，禁止调用 `image_gen`。确认后才生成一张九宫格母图。

逐行写出 Row 1、Row 2、Row 3，每行从左到右三个动作。每格一个完整主体，先写动作剪影、视线、情绪峰值，再写辅助道具。参考图只锁定角色、配色和质感。主体特征与格内反应冲突时优先保留身份，改用相容的道具。最后指明所有五官、手脚、泪滴、配饰和动效都留在单格内，距边界约 28px，格线处必须留空。Emoji 只转译为造型，不直接绘制字符。禁止文字、数字、气泡、标线、阴影、反光、签名、Logo 与水印。母图仅一次生成；需额外生成或编辑时先说明失败格、拟改内容、数量与费用，获得授权。
