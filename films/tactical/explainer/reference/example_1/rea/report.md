# 这条视频是怎么做的：example_1.webm

**怎么做的**：混合制作：3D 渲染 100%

- 0:39 · 竖屏 9:16 · 2 个镜头，平均 19.5 秒一个
- 判断可靠度 57%，依据：工具测量
- ⚠️ **画面还没有人看过**：实拍 / AI / 3D / 代码渲染只靠像素统计，平台转码后经常整体判错。先开 VLM 或让 agent 看图复核，再按这份报告去复刻
- ⚠️ 有 6 处拿不准，见「不确定点」

![storyboard](storyboard.jpg)

# 第一部分 · 拆解：这条视频的结构

## 制作链路速览

| 环节 | 本片实际构成 | 复刻要点 |
|---|---|---|
| **底层画面** | 3D 渲染 2 镜（100%） | AI 分 4 次生成 |
| **后期包装** | 文字标注 48 处：「Everyone stops」、「in the open」、「to take」、「feels steadier」、「and that's exa」、「why they DIE」等；音效卡点：文字标注出现 3 处 | 导出 `packaging/overlays.ass` 对齐时间轴 |
| **声音配置** | 人声、背景音乐（129 BPM、待确认）、音效 5 种（共 6 处） | 配乐：按节奏和情绪找同类曲；音效：按时间点从音效库加 |

## 内容与结构

- 这次没有分析整片内容（要开 AI 看图）；字幕原文见「剪辑包装层」

- 这次没有整理出叙事线（每个镜头在讲什么，要开 AI 看图）；可以先看分镜表的「画面」列

## 分镜表

| # | 截图 | 时间 | 画面 | 运镜 |
|---|---|---|---|---|
| 1 | ![#1](shots/shot_001_first.jpg) | 0:00.0 · 7.0s | — | 平滑运镜 |
| 2 | ![#2](shots/shot_002_first.jpg) | 0:07.0 · 32.1s | — | 平滑运镜 |

## 角色、场景与道具

- 这次没有整理出角色（要开 AI 看图）

## 剪辑包装层（字幕 / 花字 / 贴纸 / 音效卡点）

- 文字标注 48 处：「Everyone stops」、「in the open」、「to take」、「feels steadier」、「and that's exa」、「why they DIE」等
- 音效卡点：文字标注出现 3 处

<details class="ref"><summary>文字时间轴（48 条）</summary>

| 时间 | 类型 | 文字 | 样式 | 入场 / 出场 | 音效 |
|---|---|---|---|---|---|
| 0.00–0.90s | 文字标注 | Everyone stops | 白字、黑描边、字高 6.3%（约 121px） | 直接消失 | — |
| 0.90–1.40s | 文字标注 | in the open | 白字、黑描边、字高 6.7%（约 129px） | 直接出现 / 直接消失 | — |
| 1.40–1.80s | 文字标注 | to take | 白字、黑描边、字高 5.9%（约 113px） | 直接出现 / 直接消失 | pop |
| 2.50–3.10s | 文字标注 | feels steadier | 白字、黑描边、字高 5.5%（约 106px） | 滑入 / 淡出 | — |
| 3.50–4.10s | 文字标注 | and that's exactly | 白字、黑描边、字高 6.0%（约 116px） | 直接消失 | — |
| 4.50–5.50s | 文字标注 | why they DIE | 白字、黑描边、字高 6.7%（约 129px） | 直接消失 | — |
| 5.50–5.90s | 文字标注 | You're crossing | 白字、黑描边、字高 6.6%（约 126px） | 直接出现 / 直接消失 | — |
| 6.00–6.10s | 文字标注 | a yard | 白字、黑描边、字高 6.7%（约 129px） | 直接出现 / 直接消失 | — |
| 6.50–7.40s | 文字标注 | to that crate | 白字、黑描边、字高 5.5%（约 106px） | 滑入 / 直接消失 | — |
| 7.40–7.90s | 文字标注 | and there's | 白字、黑描边、字高 5.8%（约 111px） | 直接出现 | — |
| 7.90–9.00s | 文字标注 | ONE enemy behind | 白字、黑描边、字高 6.0%（约 116px） | 直接出现 / 直接消失 | ding |
| 9.00–9.90s | 文字标注 | the sandbags | 白字、黑描边、字高 6.4%（约 122px） | 直接出现 / 直接消失 | — |
| 9.90–10.50s | 文字标注 | You spot | 白字、黑描边、字高 6.7%（约 129px） | 直接出现 | — |
| 10.50–11.30s | 文字标注 | him halfway | 白字、黑描边、字高 6.7%（约 129px） | 直接消失 | — |
| 11.50–12.30s | 文字标注 | so you stop | 白字、黑描边、字高 7.4%（约 142px） | 直接消失 | pop |
| 12.50–13.90s | 文字标注 | raise your rifle | 白字、黑描边、字高 5.9%（约 113px） | 直接消失 | — |
| 13.90–14.30s | 文字标注 | and aim | 白字、黑描边、字高 6.0%（约 116px） | 直接出现 / 直接消失 | — |
| 14.50–15.30s | 文字标注 | But he was | 白字、黑描边、字高 5.5%（约 106px） | 直接消失 | — |
| 15.30–16.30s | 文字标注 | already aiming | 白字、黑描边、字高 6.4%（约 124px） | 直接出现 / 直接消失 | — |
| 16.50–17.90s | 文字标注 | before you fire | 白字、黑描边、字高 6.5%（约 124px） | 逐字 / 直接消失 | — |
| 18.00–19.00s | 文字标注 | drop to one | 白字、黑描边、字高 6.1%（约 117px） | 直接出现 / 直接消失 | — |
| 19.00–19.80s | 文字标注 | knee to steady | 白字、黑描边、字高 6.8%（约 130px） | 直接出现 / 直接消失 | — |
| 19.80–20.40s | 文字标注 | the shot | 白字、黑描边、字高 6.3%（约 122px） | 直接消失 | — |
| 20.40–22.20s | 文字标注 | You're smaller | 白字、黑描边、字高 5.9%（约 114px） | 直接出现 / 滑出 | — |
| 22.40–22.70s | 文字标注 | sitting | 白字、黑描边、字高 6.8%（约 131px） | 直接出现 / 直接消失 | — |
| 23.00–23.10s | 文字标注 | in the open | 白字、黑描边、字高 6.0%（约 116px） | 直接出现 / 直接消失 | — |
| 23.30–23.70s | 文字标注 | SO how | 白字、黑描边、字高 6.3%（约 122px） | 淡入 / 直接消失 | — |
| 23.80–24.20s | 文字标注 | do you win | 白字、黑描边、字高 6.6%（约 126px） | 直接出现 | — |
| 24.50–24.90s | 文字标注 | a fight | 白字、黑描边、字高 6.6%（约 126px） | 直接出现 / 直接消失 | — |
| 24.90–26.40s | 文字标注 | Don't stop | 白字、黑描边、字高 7.2%（约 138px） | 直接出现 / 直接消失 | — |
| 26.40–26.90s | 文字标注 | Keep running | 白字、黑描边、字高 7.0%（约 133px） | 直接出现 / 直接消失 | — |
| 26.90–27.20s | 文字标注 | to the crate | 白字、黑描边、字高 6.7%（约 129px） | 直接出现 / 直接消失 | — |
| 27.50–28.40s | 文字标注 | His rifle stays | 白字、黑描边、字高 6.2%（约 120px） | 淡出 | — |
| 28.50–28.90s | 文字标注 | on the open | 白字、黑描边、字高 6.0%（约 116px） | 直接出现 / 淡出 | — |
| 29.00–29.10s | 文字标注 | ground right | 白字、黑描边、字高 6.2%（约 118px） | 直接出现 / 直接消失 | — |
| 29.50–30.30s | 文字标注 | where he last | 白字、黑描边、字高 5.4%（约 104px） | 淡入 / 直接消失 | — |
| 30.30–30.80s | 文字标注 | saw you | 白字、黑描边、字高 5.9%（约 114px） | — | — |
| 30.80–31.50s | 文字标注 | He is waiting for | 白字、黑描边、字高 5.9%（约 114px） | — | — |
| 31.50–32.50s | 文字标注 | you to stop again | 白字、黑描边、字高 6.0%（约 115px） | 直接出现 / 直接消失 | — |
| 32.50–32.60s | 文字标注 | Then wait | 白字、黑描边、字高 6.2%（约 120px） | 直接出现 / 直接消失 | — |
| 33.00–34.00s | 文字标注 | one second | 白字、黑描边、字高 5.2%（约 100px） | 直接消失 | — |
| 34.00–34.30s | 文字标注 | and come | 白字、黑描边、字高 5.9%（约 114px） | 直接出现 / 淡出 | — |
| 34.50–34.70s | 文字标注 | up from | 白字、黑描边、字高 6.3%（约 122px） | 直接出现 / 淡出 | — |
| 34.80–35.30s | 文字标注 | the OTHER side | 白字、黑描边、字高 5.0%（约 96px） | 淡出 | — |
| 35.40–35.60s | 文字标注 | of the crate | 白字、黑描边、字高 5.2%（约 99px） | 直接出现 / 直接消失 | — |
| 36.00–36.90s | 文字标注 | where he isn't | 白字、黑描边、字高 4.8%（约 92px） | 淡入 / 直接消失 | — |
| 36.90–37.40s | 文字标注 | aiming | 白字、黑描边、字高 6.3%（约 122px） | 直接出现 / 直接消失 | — |
| 37.40–39.10s | 文字标注 | even s- | 白字、黑描边、字高 3.8%（约 74px） | 直接出现 | — |

</details>

- 复刻：带样式的字幕/花字版本在 `packaging/overlays.ass`

## 声音

**人声**

- 偏男声
- 来源：待确认
- 复刻：capsule-cinema DoubaoTTSTool / UniversalTTSTool（或 MiniMax 克隆音色）；需要卡原时间窗时用时长可控 TTS；按「脚本」里每句的语气生成，只在情绪转折的句子加语气标签，台词按说话的样子写（停顿、语气词），不按书面稿念

**配乐**

- 节奏：129 BPM；F major；片尾提前结束
- 来源：待确认
- 复刻：原曲倾向现成曲库配乐：按 BPM/情绪/调性在曲库检索同类曲，或用 AI 生成相近风格的免版权曲

**音效**（6 处，5 种声音）

| 声音 | 试听 | 类型 | 次数 | 出现在 | 对应画面 |
|---|---|---|---|---|---|
| F1 | [试听](sfx/sfx_01.wav) | pop | 1 | 1.2s | 文字标注「to take」出现 |
| F2 | [试听](sfx/sfx_02.wav) | ding | 2 | 7.8s、24.0s | 文字标注「ONE enemy behind」出现 |
| F3 | [试听](sfx/sfx_03.wav) | click | 1 | 11.0s | — |
| F4 | [试听](sfx/sfx_04.wav) | pop | 1 | 11.5s | 文字标注「so you stop」出现 |
| F5 | [试听](sfx/sfx_05.wav) | ding | 1 | 26.1s | — |

- 复刻：听一下每种声音，到剪辑软件的音效库找同类的，放到「出现在」的时间点

**听分轨**

- 人声：[stems/vocals.wav](stems/vocals.wav)
- 配乐：[stems/music.wav](stems/music.wav)

<details class="ref"><summary>声音的测量和判断依据</summary>

![audio](audio.png)

- 响度 -17.3 dBFS，峰值 -0.6 dBFS
- 人声占 74% 时长，基频约 112.2Hz
- 人声来源：待确认（TTS 配音 43%，真人录音 43%，AI 视频原生对白（随画面生成） 14%）
- 速度也可能是 64.6/258.4 BPM；配乐占 33% 时长（3.5–38.0s）；段落变化点 14.0s, 18.0s, 24.5s；0% 的切点落在节拍上（随机约 11%）
- 配乐来源：待确认（现成曲库配乐 60%，AI 生成音乐 20%，现成知名歌曲 20%）
  - 音乐是给画面垫底的配乐：普通视频的配乐大概率来自现成曲库（先验）
  - 人声是说话/旁白而不是唱歌（持续音高占比 0.11）：属于「旁白 + BGM」的普通视频形式
  - 除了视频形式的先验和片尾形状这类弱证据，没有关于这段音乐本身的证据（没听出来源、没有平台音乐信息）：来源待确认，AI 生成的配乐在这里和曲库配乐分不开
  - 确认方法：在抖音/小红书原视频页面看音乐标签：显示歌名 → 现成曲目；显示「@作者创作的原声」→ 作者自己上传（MV 类多为 AI 歌）
  - 确认方法：用汽水音乐/QQ 音乐「听歌识曲」或 ACRCloud 识别：识别得到就是现成歌曲

</details>

## 不确定点

- VLM 没有生效（未开 VLM；实拍/AI/3D 的区分只靠像素统计，可信度有限。能看图的 agent：运行 rea-video review 逐镜看图并 apply-review 并入；否则建议配置 VLM：设置 GEMINI_API_KEY 直接用 Gemini；用其他多模态模型（GPT-4o、豆包、Qwen-VL 等）时，设置 REA_VLM_BASE_URL、REA_VLM_API_KEY、REA_VLM_MODEL。配好后加 --vlm 重跑）：实拍 / AI / 3D 的区分只靠信号取证，建议配置多模态模型后加 --vlm 重跑，或由 agent 看图复核
- 镜头 #1（0.0–7.0s）：3D 渲染 只有 56% 置信，次选 代码/模板渲染
- 镜头 #2（7.0–39.1s）：3D 渲染 只有 57% 置信，次选 代码/模板渲染
- 声音没有 AI 听过：人声是真人还是 TTS 是按波形推断的；音效是从单独分离出的音效轨里找的，类型是按声音特征估的。可以在「声音」里试听分轨和每处音效核对
- 背景音乐来源待确认：更像现成曲库配乐（60%），确认方法见「声音」
- 人声来源待确认：更像TTS 配音（43%），确认方法见「声音」

# 第二部分 · 复刻方案

按 **MiniMax H3 / H3 Max** 排：单次 ≤15 秒，一次可出多个镜头，能吃参考视频（3 段，总长 ≤15 秒），参考图 ≤9 张，首尾帧，能直接出声。想用别的模型直接说，分段、时长和提示词会按那个模型重排。

## 自己复刻：按这个顺序做

复刻的是做法和节奏，不是照抄画面：保留每一段在讲什么，换成自己的内容和素材。

这条属于「3D / 动画」。按下面的顺序做，每步要的细节在后面对应的小节里。

1. **写内容**：照分镜表的 2 个镜头逐镜写自己的画面
2. **补提示词**：这次没开看图，生成单元里的镜头描述是空的；先让 agent 看图补写
3. **AI 生成**：4 次生成（共 39 秒），每次连着出几个镜头。每个镜头给一张原片画面定构图（已擦掉字幕，在 `remake/refs/`），换进去的人、动物、商品各给一张参考图，提示词按镜头顺序写动作
4. **按模型改提示词**：每段的草稿已按 MiniMax H3 / H3 Max 的分镜、素材标签和声音字段排好；生成前对照它的提示词指南细化，也可以让 agent 按指南自动重写
5. **配音**：原片人声的来源待确认；自己录或用 TTS 配
6. **剪辑**：按分镜表的顺序和时长剪，原片 2 个镜头、平均 19.5 秒一刀；1 处转场在「剪辑」
7. **字幕和花字**：时间和样式在「剪辑包装层」
8. **配乐**：找同速度、同情绪的曲子（来源待确认，约 129 BPM，F 大调）
9. **音效**：6 处，按「声音」里的时间点从音效库找同类的放上
10. **拼回对照**：做好的镜头交给 agent 拼回原时间线（没做的先用原片占位），出一条和原片并排的对比片

### AI 生成

**分 4 次生成，共 39 秒**

> ⚠️ G1、G2 的提示词是工具草稿，已按 MiniMax H3 / H3 Max 的格式排好。生成前对照它的写法和同类优质提示词核对、改好，放进 `remake/prompts.json`；写好后让 agent 再检查一遍格式。

- **生成方式**：关键帧参考，一次出多个镜头

| 段 | 镜头 | 时间 | 时长 | 要准备 |
|---|---|---|---|---|
| G1 | #1 | 0.0–7.0s | 7.0s | 参考图 |
| G2 | #2 | 7.0–39.1s | 32.1s（3 次） | 参考图 |

<details class="ref"><summary>这样分段的原因</summary>

- 分组：连着的镜头尽量放进同一次生成，单次 ≤10 秒、≤4 个镜头；段太长时优先在换场景处切开
- 输入：这个模型也能吃参考视频，这里用多张关键帧图：每个镜头给一张关键帧图定构图和外观，换进去的东西各给参考图
- 声音：模型可以同时生成动作音效和环境声；口播是真人录的：单独录好再混进去，不让视频模型生成，方便改文案和卡时间
- 包装层：生成镜头上的文字标注属于后期包装，不写进提示词；原片参考上带着的已擦掉，生成后按「剪辑包装层」的时间轴叠回

</details>

<details><summary>先做的图（2 张）</summary>

要换人、换物或改成逐镜图生视频时，按下表准备每个镜头的首帧图：

| 镜头 | 用途 | 怎么做 | 参考图 | 存成 |
|---|---|---|---|---|
| #1 | 首帧图 | 文生图（或垫原片首帧做构图参考图生图） | `shots/shot_001_first.jpg`（原片首帧：构图与画风对照） | `remake/redrawn/shot001.png` |
| #2 | 首帧图 | 文生图（或垫原片首帧做构图参考图生图） | `shots/shot_002_first.jpg`（原片首帧：构图与画风对照） | `remake/redrawn/shot002.png` |

- **#1 首帧图（文生图（或垫原片首帧做构图参考图生图））**
  - 图片提示词：竖屏 9:16。中景，主体在画面上部正中，镜头推
- **#2 首帧图（文生图（或垫原片首帧做构图参考图生图））**
  - 图片提示词：竖屏 9:16。中景，主体在画面上部正中，镜头拉

</details>

<details><summary>G1 · 镜头 #1 · 7.0s</summary>

- 参考图：原片镜头 #1 的画面（擦掉字幕）

提示词草稿（已按 MiniMax H3 / H3 Max 的格式排好，生成前核对后写进 remake/prompts.json）：

```text
integrated_multimodal_description: Generate the shots below in order in one go, hard cuts between them; each shot takes composition, size and camera from its source frame image. Vertical 9:16; backlit / background brighter than subject, medium-soft, cool tones, background clearly blurred.
[Shot 1] (no description: write one in the image review) (composition: <Picture 1>)
overall_soundscape: Only the natural sounds of the actions on screen.
non_diegetic_music: N/A
```

</details>

<details><summary>G2 · 镜头 #2 · 32.1s</summary>

- 参考图：原片镜头 #2 的画面（擦掉字幕）

提示词草稿（已按 MiniMax H3 / H3 Max 的格式排好，生成前核对后写进 remake/prompts.json）：

```text
integrated_multimodal_description: Generate the shots below in order in one go, hard cuts between them; each shot takes composition, size and camera from its source frame image. Vertical 9:16; backlit / background brighter than subject, medium-soft, cool tones, background clearly blurred.
[Shot 1] (no description: write one in the image review) (composition: <Picture 1>)
overall_soundscape: Only the natural sounds of the actions on screen.
non_diegetic_music: N/A
```

</details>

<details><summary>MiniMax H3 / H3 Max 的提示词写法</summary>

- **结构**：分字段写：integrated_multimodal_description:（画面和动作）→ overall_soundscape:（环境声和音效，1–4 句）→ non_diegetic_music:（配乐的乐器和速度，1–3 句，没有写 N/A）。两个声音字段不要留空，留空容易出多余的人声
- **语言**：提示词用英文；台词和画面文字保留原语言
- **长度**：7000 字符以内
- **多镜头和时间**：「[Shot 1] …」不带时间；后面的镜头写「[Shot 2] At 00:03.500, the camera cuts to...」，用单个递增的时间点，不用时间段。叠化和淡入淡出只在需要时写
- **参考素材怎么指代**：标记 <Subject N>、<Picture N>、<Video N>、<Audio N>；参考生成的提示词分六段：subject_definitions、summary、retention_analysis、detailed_description、overall_soundscape、non_diegetic_music，并标明保留程度（fully_preserved / partially_preserved / attribute_transfer / weak_reference）。托管 API 也收白话写法（"following the motion in reference video 1"）
- **台词和声音**：说话人编号 (S1)、(S2)，台词放在 <d>[English] I get off at the next station.</d> 里，语气和动作写在标签外；旁白写 "says in an off-screen voiceover" 并说明嘴闭着。英文双引号在这里表示画面上的文字，不是台词。台词里不要用省略号
- **不想要的内容**：没有负面字段；列禁止项会把这些概念带进画面，用正面描述
- **运镜**：自然语言
- **首帧 / 首尾帧模式下写什么**：第一行写对齐句，再空一行：图生视频 "For the target video, at 0.00 seconds into the target video, <Picture 1> (from [Shot 1]) is fully referenced."；首尾帧把 <Picture N> 对到具体秒数。帧模式和参考模式不能混用
- **帧图和参考图**：图片边长 256–5760 px，宽高比 0.4–2.5，30 MB 以内；参考最多 9 图、3 段视频（共 15 秒）、3 段音频
- **自动改写**：只有 H3 Max 有 prompt_expansion_mode（disabled / balanced / quality），要精确控制就设 disabled
- **注意**：
  - 带音频参考时容易说错人，把台词绑到看得见的动作上

</details>

### 剪辑

- 按「分镜表」的顺序和时长剪
- 节奏：平均 19.5 秒一刀；转场 缩放转场×1

**转场**

| 时间 | 进入镜头 | 转场 |
|---|---|---|
| 6.0–7.9s | #2 | 缩放转场，1.9 秒 |

## 附录

### 逐镜取证

每个镜头分两块：画面里看得到的，和工具推断的制作方式（附判断依据）；最后是复刻提示词。默认折叠，点开看。

<details class="ref"><summary>#1 00:00.000–00:06.966 · 3D 渲染 + 代码/剪辑叠加（字幕）</summary>

![shot_001](shots/shot_001.jpg)

**画面里看得到的**（可以对照截图核实）
- 构图/光影：中景；居中；运镜推；主光正面（光从镜头方向来，主体两侧亮度接近）；中等柔度；色调偏冷
- 文字轨（字幕/middle）：Everyone stops / in the open / to take / feels steadier

**工具推断的制作方式**（是推断，不是看到的）
- 推断：3D 渲染 56%，代码/模板渲染 15%，AI 生成视频 12%（deterministic）
- 素材来源：制作方渲染
- 判断依据（工具测量，肉眼不一定看得出）：
  - 纹理呈渲染特征：平坦色块 51%、95% 像素仅用 61 种颜色、横竖直边 29%
  - 经过平台二次转码（YouTube），传感器噪声被压没了：噪声类证据失效，实拍还是 AI 主要看帧率和画面内容

- 复刻：3D 渲染：可以用视频模型近似（见复刻方案的生成单元）；需要精确多角度时走 3D 建模 + Blender 渲染

</details>

<details class="ref"><summary>#2 00:06.966–00:39.065 · 3D 渲染 + 代码/剪辑叠加（字幕）</summary>

![shot_002](shots/shot_002.jpg)

**画面里看得到的**（可以对照截图核实）
- 构图/光影：中景；居中；运镜拉；主光正面（光从镜头方向来，主体两侧亮度接近）；中等柔度；色调偏冷
- 文字轨（字幕/middle）：to that crate / and there's / ONE enemy behind / the sandbags
- 镜头内动效节拍：37.40s

**工具推断的制作方式**（是推断，不是看到的）
- 推断：3D 渲染 57%，代码/模板渲染 15%，AI 生成视频 12%（deterministic）
- 素材来源：制作方渲染
- 判断依据（工具测量，肉眼不一定看得出）：
  - 纹理呈渲染特征：平坦色块 56%、95% 像素仅用 52 种颜色、横竖直边 24%
  - 经过平台二次转码（YouTube），传感器噪声被压没了：噪声类证据失效，实拍还是 AI 主要看帧率和画面内容

- 复刻：3D 渲染：可以用视频模型近似（见复刻方案的生成单元）；需要精确多角度时走 3D 建模 + Blender 渲染

</details>

### 元数据线索

- 编码器：`Lavf60.16.101`
- platform：YouTube

### 说明

- 确定性取证对「是否在动、是否整图推拉、是否渲染纹理、是否 24→30 帧率转换」很可靠；对实拍 / AI / 3D 的区分要靠看图（看图模型或 AI 助手复核），最好再自己对照截图看一眼。
- 元数据经平台转码常被清除，缺失不代表没有。
- 完整数据在 `breakdown.json`；给模型读的拆片包从 `VIDEO.md` 开始。

---

由 [REA-VIDEO](https://github.com/JuneYaooo/rea-video) 生成 · https://github.com/JuneYaooo/rea-video
