---
videomd: 1
name: example-1
description: 《example_1》。 制作方式（推断）：3D 渲染 100%
source:
  file: example_1.webm
  sha256: 760af21a3c256f70fbb1e77acb3222328d1245d754bb4a3dc93de2d7a4dfd2bd
  duration: 39.108
  size: 1080x1920
  fps: 30.001
  aspect: '9:16'
shots: 2
lang: zh
made_mix:
  cg_3d: 1.0
confidence: 0.568
readers:
- tools
open_questions: 6
generator:
  name: rea-video
  version: 0.1.0
---

# example_1.webm

**结论**（推断）：混合制作：3D 渲染 100%；叠加层：字幕（代码/剪辑软件合成）；声音：人声 + BGM 129.2BPM（待确认，倾向现成曲库配乐） + 音效 6 处；剪辑包装：文字标注 48 处、3 个音效卡在文字/贴纸出现上
**制作方式**（推断，按时长）：3D 渲染 100%
**复刻**：3D 渲染 2 镜 → 2 个生成单元、4 次 MiniMax H3 / H3 Max 调用

## 下一步

- 没开 VLM：能看图就先复核，`rea-video review <本目录>` → 填 `review_answers.json` → `rea-video apply-review <本目录>`
- 复刻：生成、拼接和验收由 Capsule Cinema 负责。`rea-video remake <本目录>` 会交给它，能自动做的先做掉，其余原片占位；`remake/status.md` 逐镜写了还要做什么。拿到新镜头写进 `remake/mine.json` 再跑一次
- AI 类镜头：提示词在 `video/remake.md` 的「生成单元」；要自动生成用 Capsule Cinema：`scripts/remake_reference.py prepare <本目录>`，再 `run <jobs.json> --dry-run`，会计费，先问用户

## 不确定点

- VLM 没有生效（未开 VLM；实拍/AI/3D 的区分只靠像素统计，可信度有限。能看图的 agent：运行 rea-video review 逐镜看图并 apply-review 并入；否则建议配置 VLM：设置 GEMINI_API_KEY 直接用 Gemini；用其他多模态模型（GPT-4o、豆包、Qwen-VL…
- 镜头 #1（0.0–7.0s）：3D 渲染 只有 56% 置信，次选 代码/模板渲染
- 镜头 #2（7.0–39.1s）：3D 渲染 只有 57% 置信，次选 代码/模板渲染
- 声音没有 AI 听过：人声是真人还是 TTS 是按波形推断的；音效是从单独分离出的音效轨里找的，类型是按声音特征估的。可以在「声音」里试听分轨和每处音效核对
- 背景音乐来源待确认：更像现成曲库配乐（60%），确认方法见「声音」
- 人声来源待确认：更像TTS 配音（43%），确认方法见「声音」

## 地图

先读本页；要细节时只打开需要的文件。每行是 `路径 | 约 token | 里面有什么 · 什么时候读`，路径相对本目录。

```videomd-map
video/timeline.md | 258 | 时间线：一行一个镜头 · 想知道某段讲什么、哪镜要复核、某镜怎么做
video/content.md | 72 | 内容与结构 · 要讲什么、叙事线、结构时间轴、台词
video/cast.md | 31 | 角色、场景与道具 · 做角色参考图、写首帧提示词
video/sound.md | 653 | 声音 · 人声、BGM、音效、节拍和来源
video/rhythm.md | 218 | 节奏与关键帧 · 切点和转场的时间、镜头长度、画面变化曲线、每镜关键帧
video/packaging.md | 1643 | 剪辑包装 · 字幕、花字、贴纸、画中画的时间和样式
video/remake.md | 1724 | 复刻方案 · 生成单元、拍摄场次、代码合成、要准备的真实素材、表演与情绪
video/shots/*.md | 561 | 逐镜细节，token 是每个文件的平均值 · 核实某一镜：看得到的、推断和依据、提示词、帧图
breakdown.json | 25251 | 完整原始数据 · 程序读取；模型一般不用打开
shots/ | - | 每镜的联系表和首尾帧 · 看图核实
storyboard.jpg | - | 全片故事板 · 一眼看全片
stems/ | - | 人声、配乐、音效分轨 · 听声音、复刻配音配乐
sfx/ | - | 每处音效的试听片段 · 找同款音效
packaging/ | - | 字幕文件、包装时间轴、贴纸截图 · 复刻字幕和包装
audio.png | - | 声音波形和节拍图 · 看节奏
```

## 读法

- 每行一个镜头：`#编号 起-止(秒) | 键 值 | …`。键后带 `~` 的是工具推断，不带的是画面里看得到或直接测得的。
- `story` 在叙事里的作用和讲的点 · `seen` 画面里看到的 · `act` 表演（情绪、强度、表情）· `camera` 运镜 · `overlay` 叠加层 · `made~` 制作方式（推断）· `material~` 素材来源（推断）· `remake` 复刻路线 · `flag` 需要复核
- 某一镜的全部细节在 `video/shots/编号.md`（如 `video/shots/07.md`）。
- 「看到的」可以对着截图核实；「推断」是工具和看图模型的判断，依据写在每镜文件的「判断依据」里，两者对不上时以截图为准。
