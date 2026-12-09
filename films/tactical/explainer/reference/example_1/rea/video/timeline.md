---
videomd: 1
part: timeline
shots: 2
tokens: 244
---

# 时间线

每行一个镜头：`#编号 起-止(秒) | 键 值 | …`。键后带 `~` 的是工具推断，不带的是画面里看得到或直接测得的。
`story` 在叙事里的作用和讲的点 · `seen` 画面里看到的 · `act` 表演（情绪、强度、表情）· `camera` 运镜 · `overlay` 叠加层 · `made~` 制作方式（推断）· `material~` 素材来源（推断）· `remake` 复刻路线 · `flag` 需要复核
某一镜的全部细节在 `video/shots/编号.md`（如 `video/shots/07.md`）。

```videomd-timeline
#01 0.0-7.0 | camera 平滑运镜 | overlay 字幕 | made~ 3D 渲染 56% · 次选 代码/模板渲染 15% | material~ 制作方渲染 | remake AI 生成 / 3D 渲染 · G1 | flag 低置信
#02 7.0-39.1 | camera 平滑运镜 | transition 缩放转场 1.9s | overlay 字幕 | made~ 3D 渲染 57% · 次选 代码/模板渲染 15% | material~ 制作方渲染 | remake AI 生成 / 3D 渲染 · G2 | flag 低置信
```
