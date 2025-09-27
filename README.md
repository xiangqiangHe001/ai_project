# AI Project - Greedy Snake

这个仓库包含一个基于 `pygame` 的贪吃蛇游戏，已实现以下特性：

- 支持在失败界面点击按钮或按键（`Enter`/`Space`/`R`）进行重开。
- 优化方向控制，使用“下一步方向”缓冲，避免按键未生效问题。
- 渲染与移动解耦：固定 60 FPS 刷新，移动按定时器推进，输入响应更顺畅。
- 开始界面与失败界面均显示 Top 10 排行榜，分数持久化到 `scores.json`。
- 按钮与文本布局已调整，避免重叠。

## 运行

1. 安装依赖：
   - Python 3.8+
   - `pip install pygame`
2. 启动游戏：
   - `python Greedy-Snake/snake_game.py`

## 玩法与操作

- 方向键或 `WASD` 控制移动；禁止 180° 直接掉头。
- 游戏失败后：
  - 点击“Restart”按钮或按 `Enter`/`Space`/`R` 重开。
- 排行榜：
  - 仅保留 Top 10；本地文件 `scores.json` 存储，默认不提交到仓库（见 `.gitignore`）。

## 代码结构

- `Greedy-Snake/snake_game.py`：主程序与渲染、输入、排行榜逻辑。
- `scores.json`：运行后自动生成（若不存在）。

## 后续计划（可选）

- 增加设置菜单（速度、网格大小、是否允许即时掉头）。
- 增加皮肤与音效。

---

如需取消忽略本地分数（提交 `scores.json`），可删除 `.gitignore` 中对应条目。