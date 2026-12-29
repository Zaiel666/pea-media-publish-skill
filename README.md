# 自媒体文章与视频发布 Skill（Pea Media Publish Skill）

一套面向个人创作者的 **AI 自媒体极简发布工作流 Skill**，主打 **内容为主、新手教程风（配图带清晰红框/箭头/序号指示）、步骤极简、开箱即用**。

内置：
- **IP 一致性母版**：纯白底「豌豆」素颜四视图母版（`resources/pea-ip-base-4view.png`）+ 换装/戴帽防走样规则；
- **全平台 12 张封面自动生成器**：`scripts/generate_covers.py` 支持 `right` / `left` / `top-center` / `behind`（字在人物后）4 种自适应版式，一次导出 `2.35:1`、`16:9`、`4:3`、`3:4`、`9:16`、`1:1` 的纯图与海报两套封面；
- **简洁互联网风「豌豆绿」网页版生成器**：`scripts/build_pea_html.py` 将 `文章终稿.md` 一键转为带 **标题切换 + 一键复制带样式正文** 的离线 HTML（同步配套 `resources/pea-green-theme.css`，适配 `md.doocs.org` 公众号排版）；
- **两种指定教程视频风格**：① Remotion 科技 HUD 动效风 ② 信息图矢量科普口播风；
- **底部苹果风轻问候 + 合规社群引流规范**。

---

## 目录结构

```text
pea-media-publish-skill/
├── SKILL.md                        # 核心 Skill 指令文档
├── 调用指令速查.md                  # 发给各类 AI 智能体的直接复制指令
├── resources/
│   ├── pea-green-theme.css         # 公众号/网页「豌豆绿」极简互联网样式
│   ├── pea-ip-base-4view.png       # 豌豆素颜四视图永久母版
│   └── pea-ip-reference.png        # 潮玩穿搭与材质参考图
└── scripts/
    ├── generate_covers.py          # 4 种版式 × 6 种比例全平台封面生成器
    ├── build_pea_html.py           # Markdown -> 带标题切换的豌豆绿 HTML
    └── download_videos.bat         # Windows 批量素材视频下载脚本（yt-dlp）
```

---

## 快速使用

### 1. 克隆到本地 Skill 目录
```bash
git clone https://github.com/Zaiel666/pea-media-publish-skill.git
```
将克隆后的目录放入你所用 AI 工具的全局 Skills 目录（例如 `~/.gemini/config/skills/`、`~/.codex/skills/` 或 `~/.claude/skills/`），或在对话中直接把 `SKILL.md` 路径发给 AI 智能体即可。

### 2. 环境依赖（仅本地运行封面/视频脚本时需要）
```bash
pip install pillow playwright edge-tts
```

### 3. 日常调用示例
直接参考仓库内的 [调用指令速查.md](./调用指令速查.md) 复制发给 Antigravity / Codex / Claude Code / Cursor / GPT 即可。
