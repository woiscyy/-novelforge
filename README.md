# NovelForge - AI 多 Agent 小说创作系统

> 基于多 Agent 协作的 AI 长篇小说创作系统，解决长篇写作中的一致性、效率和反馈难题。

## 核心痛点

### 1. 长篇小说的一致性难题
人工写作长篇小说（10万字以上）时，随着篇幅增长，**角色性格矛盾、世界观设定冲突、前后伏笔遗忘**等问题几乎不可避免。作者需要记忆大量细节，人脑的"上下文窗口"远不如 AI。

### 2. 创作效率瓶颈
从灵感 → 大纲 → 分章 → 扩写 → 润色 → 校对，传统创作流程中每个环节都可能卡住。一个 20 章的中篇小说，人工写作可能需要数月。

### 3. 孤立创作缺乏反馈
传统写作是"孤独的事业"，缺少即时的多维度质量评估——角色行为是否合理？情节节奏是否得当？伏笔回收是否完整？

## 解决方案：多 Agent 协作架构

NovelForge 采用 **6 个专业化 Agent 协作** 的架构，每个 Agent 专注于创作流程的一个环节：

```
用户输入（题材/灵感/关键词）
    │
    ▼
┌─────────────────────────────────────────────────────┐
│  阶段1: 世界观构建 (WorldBuilder Agent)              │
│  - 生成世界设定、规则体系、背景故事                    │
│  - 输出: world_bible.json                            │
└─────────────────────┬───────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────┐
│  阶段2: 角色设计 (CharacterArchitect Agent)          │
│  - 基于世界观创建角色档案、性格模型、关系网络          │
│  - 输出: characters.json                             │
└─────────────────────┬───────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────┐
│  阶段3: 情节架构 (PlotDesigner Agent)                │
│  - 基于世界观+角色设计多幕结构、主线/支线、伏笔       │
│  - 输出: plot_outline.json                           │
└─────────────────────┬───────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────┐
│  阶段4: 章节循环写作 (ChapterWriter Agent)            │
│  - 逐章扩写，每章注入完整上下文                        │
│  - 长链推理：维护章节间状态传递                        │
│  - 输出: chapters/chapter_N.md                       │
└─────────────────────┬───────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────┐
│  阶段5: 一致性检查 (ConsistencyGuard Agent)          │
│  - 跨章节扫描：角色行为、设定冲突、时间线              │
│  - 输出: consistency_report.md                       │
└─────────────────────┬───────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────┐
│  阶段6: 编辑润色 (Editor Agent)                      │
│  - 文笔优化、节奏调整、对话打磨                        │
│  - 输出: final/ 目录下的终稿                          │
└─────────────────────────────────────────────────────┘
```

## 长链推理设计

NovelForge 的核心创新在于**长链推理**机制，确保长篇小说的连贯性：

### 1. 全局上下文注入
每章写作时，自动注入：
- 世界观设定（WorldBuilder 输出）
- 角色档案（CharacterArchitect 输出）
- 前后章节概要（PlotDesigner 输出）
- 活跃伏笔清单

### 2. 状态传递链
```
Chapter 1 输出摘要 → Chapter 2 输入上下文
Chapter 2 输出摘要 → Chapter 3 输入上下文
...
Chapter N-1 输出摘要 → Chapter N 输入上下文
```
每一章的写作都基于前文的实际内容，而非仅靠大纲。

### 3. 一致性回溯
ConsistencyGuard Agent 可以回溯任意章节进行冲突检测，发现跨章节的角色行为矛盾、设定冲突等问题。

### 4. 迭代修正
检测到一致性问题时，可以触发相关章节的重写，形成"写作 → 检查 → 修正"的闭环。

## 技术架构

```
novelforge/
├── agents/                    # 6 个专业化 Agent
│   ├── base.py               # Agent 基类
│   ├── world_builder.py      # 世界观构建 Agent
│   ├── character_architect.py # 角色设计 Agent
│   ├── plot_designer.py      # 情节架构 Agent
│   ├── chapter_writer.py     # 章节写作 Agent
│   ├── editor.py             # 编辑润色 Agent
│   └── consistency_guard.py  # 一致性守护 Agent
├── models/                    # Pydantic 数据模型
│   ├── world.py              # 世界观模型
│   ├── character.py          # 角色模型
│   └── plot.py               # 情节模型
├── pipeline/                  # 流程编排
│   ├── orchestrator.py       # 流程编排器（协调多 Agent）
│   └── context_manager.py    # 上下文管理器（长链推理核心）
├── utils/                     # 工具函数
│   ├── prompts.py            # Prompt 模板管理
│   └── file_io.py            # 文件读写工具
├── cli.py                     # CLI 入口（Typer）
├── config.py                  # 配置管理
└── llm.py                     # OpenAI 兼容 API 封装
```

## 快速开始

### 安装

```bash
# 克隆项目
git clone https://github.com/your-username/novelforge.git
cd novelforge

# 安装依赖
pip install -e .
```

### 配置 API

编辑 `config.yaml`，配置你的 API：

```yaml
api:
  base_url: "https://api.openai.com/v1"  # 可替换为其他兼容 OpenAI 格式的 API
  api_key: "your-api-key-here"
  model: "gpt-4o"  # 可替换为其他模型
```

### 使用方式

#### 一键全流程创作

```bash
novelforge create --title "星辰大海" --genre "科幻" --chapters 10
```

#### 分步执行

```bash
# 1. 初始化项目
novelforge init --title "星辰大海" --genre "科幻"

# 2. 构建世界观
novelforge world --keywords "太空探索 人工智能"

# 3. 设计角色
novelforge chars --count 5

# 4. 设计情节
novelforge plot --chapters 15

# 5. 写作章节
novelforge write --from 1 --to 10 --words 3000

# 6. 一致性检查
novelforge check

# 7. 编辑润色
novelforge polish

# 查看项目状态
novelforge status
```

## 输出示例

运行完成后，`output/` 目录结构：

```
output/
├── world_bible.json          # 世界观设定
├── characters.json           # 角色档案
├── plot_outline.json         # 情节大纲
├── consistency_report.md     # 一致性检查报告
├── chapters/                 # 原始章节
│   ├── chapter_001.md
│   ├── chapter_002.md
│   └── ...
└── final/                    # 润色后终稿
    ├── chapter_001.md
    ├── chapter_002.md
    └── ...
```

## Agent 设计细节

| Agent | 核心能力 | 温度设置 | 特殊设计 |
|-------|----------|----------|----------|
| WorldBuilder | 世界观生成 | 0.9（高创造性） | 支持奇幻/科幻/现实等多种类型 |
| CharacterArchitect | 角色设计 | 0.85 | 角色关系网络 + 成长弧线 |
| PlotDesigner | 情节架构 | 0.8 | 三幕式结构 + 伏笔规划 |
| ChapterWriter | 章节扩写 | 0.85 | 长链上下文注入 |
| Editor | 文笔润色 | 0.7（稳定输出） | 保持原文风格 |
| ConsistencyGuard | 一致性检查 | 0.3（严格检查） | 跨章节回溯扫描 |

## 兼容性

NovelForge 使用 OpenAI 兼容格式，支持：
- OpenAI GPT-4o / GPT-4
- Anthropic Claude（通过兼容层）
- 本地部署的 LLM（如 Ollama）
- 其他兼容 OpenAI 格式的 API

## License

MIT
