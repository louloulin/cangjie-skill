# Cangjie Skill

[![Install with skills.sh](https://img.shields.io/badge/Install%20with-skills.sh-blue)](https://skills.sh/)
[![Supported Agents](https://img.shields.io/badge/Supports-20%2B%20Agents-green)](https://skills.sh/)

面向 AI 编码代理的仓颉语言 skill 仓库，目标是让模型在生成、修复和分析仓颉代码时，尽量基于本地官方文档与模式样例作答，减少臆造 API、错误工程结构和无效长篇输出。

这个仓库当前包含三部分核心内容：

- `SKILL.md`
  代理实际加载的 skill 说明，定义触发条件、知识源优先级、任务分流和交付风格。
- `references/`
  本地参考语料，包含仓颉开发指南、工具手册、中英文摘要、模式索引和常见任务模板。
- `evals/` 与 `scripts/`
  用于评估 skill 效果、对比”使用 skill / 不使用 skill”表现、聚合结果并生成 benchmark 报告的脚本工具链。

**[📖 快速开始 - 安装说明](#安装)** | **[🚀 适用场景](#适用场景)** | **[📊 评测集说明](#评测集说明)**

## 适用场景

这个 skill 主要覆盖下面几类任务：

- 仓颉函数、类型、模块、类、接口、泛型、模式匹配、异常处理代码生成
- `cjpm` 单模块项目、多模块 workspace、包边界与目录结构设计
- `main` 入口签名、`package/import`、`cjpm.toml` 依赖来源等常见结构性错误修复
- 并发、网络、宏、FFI、多平台等专题示例
- 真实仓颉大仓库的模块分层、依赖方向、`package.package-configuration` 分析
- `cjpm`、`cjfmt`、`cjdb`、LSP、版本差异和组织名等工具链问题

## 仓库结构

```text
.
├── SKILL.md
├── README.md
├── evals/
│   └── evals.json
├── references/
│   ├── codegen-guidelines.md
│   ├── doc-map.md
│   ├── online-fallback.md
│   ├── path-index.md
│   ├── pattern-index.md
│   ├── repo-doc-priority.md
│   ├── syntax-essentials.md
│   ├── version-notes.md
│   ├── patterns/
│   ├── dev-guide/
│   └── tools/
└── scripts/
    ├── aggregate_benchmark.py
    ├── real_verify_iteration.py
    ├── run_production_verification.py
    ├── search_cangjie_sources.py
    └── test_run_production_verification.py
```

当前仓库大致规模：

- `references/` 下有 261 份 Markdown 资料
- `evals/evals.json` 内置 9 个评测样例
- `scripts/` 下有 5 个主脚本

## 设计思路

`SKILL.md` 的核心策略不是“把模型训练成仓颉百科”，而是给模型一个稳定、低幻觉率的最短路径：

1. 优先读取本地中文官方文档
2. 中文不够再回退英文原文
3. 常见任务先命中 `patterns/` 和索引摘要
4. 本地资料不足时才回退在线官方文档
5. 输出以“正确结构 + 最小必要解释”为优先

这套设计特别适合以下两类场景：

- 代理直接生成答案时，需要降低语法和工程结构错误率
- 代理做真实仓库分析时，需要先做结构化盘点，再给配置片段或代码骨架

## 参考资料说明

`references/` 不是单纯的文档镜像，还额外补了适合代理消费的导航层：

- `pattern-index.md`
  常见任务到模式文件的入口索引
- `syntax-essentials.md`
  高频语法速查
- `doc-map.md` / `path-index.md`
  文档定位辅助
- `codegen-guidelines.md`
  生成代码时的约束和风格规则
- `version-notes.md`
  与版本差异、组织名、中心仓等相关的补充说明
- `patterns/*.md`
  最小项目、workspace、宏分包、FFI、HTTP、入口签名修复、大仓库分析等模式样例

## 评测集说明

`evals/evals.json` 当前覆盖 9 类任务：

1. 最小 `cjpm` 项目
2. `stdx` HTTP 并发示例
3. `main(): String` 入口签名修复
4. 宏定义与调用分包
5. FFI + `unsafe`
6. workspace / `path` 依赖设计
7. 真实大仓库结构分析
8. `path/git/version` 依赖来源与 organization 写法
9. 基于真实仓库风格的新模块代码生成

每个评测项都包含：

- `prompt`
- `expected_output`
- 人类可读的 `expectations`
- 机器可执行的 `checks`

这些 `checks` 会被验证脚本转换成 pass/fail 结果，用于算每个 case 的通过率。

## 脚本说明

### `scripts/run_production_verification.py`

主验证脚本。会对每个 eval 分别跑两套配置：

- `with_skill`
  通过 `/cangjie` slash command 调用 skill
- `without_skill`
  禁用 slash command 和 `Skill` 工具，做无 skill 对照组

它会输出：

- 原始事件流 `raw.jsonl`
- 模型回答 `response.md`
- 评分结果 `grading.json`
- token / 耗时统计 `timing.json`
- 工具使用证据 `tool_evidence.json`
- 汇总文件 `verification-summary.json`

### `scripts/real_verify_iteration.py`

对已经存在的某轮验证目录做二次整理，补写：

- `response.md`
- `timing.json`
- `tool_evidence.json`
- `grading.json`
- `verification-summary.json`

适合拿历史运行结果做补处理，而不是重新发起整轮验证。

### `scripts/aggregate_benchmark.py`

把验证目录聚合成：

- `benchmark.json`
- `benchmark.md`

并计算：

- 总体 pass rate
- 平均耗时
- token 消耗
- 每个 eval 的 `with_skill / without_skill` 对比和 delta

### `scripts/search_cangjie_sources.py`

本地优先的资料检索工具：

- 先用 `rg` 搜索本地 `docs`、`release-notes` 和 `references`
- 本地无命中时，再检索官方文档域名和中心仓

适合在 agent workflow 外，手动快速定位某个仓颉语法点或工具说明。

### `scripts/test_run_production_verification.py`

当前单元测试主要覆盖：

- `tool_evidence` 提取逻辑
- skill 上下文识别
- 某些 eval check 的兼容性判断

## 安装

### 通过 skills.sh 安装（推荐）

[skills.sh](https://skills.sh/) 是一个开放的 Agent Skills 生态系统，提供一键安装和管理 skills 的能力。

使用 `npx skills` 命令安装：

```bash
# 从 skills.sh Registry 安装（如果已发布）
npx skills add  https://github.com/louloulin/cangjie-skill

# 或者安装特定版本
npx skills add https://github.com/louloulin/cangjie-skill@latest
```

安装完成后，skill 会自动对 Claude Code 和其他支持的 AI agents 生效。

**支持的 Agents：**
- Claude Code
- Cursor
- Windsurf
- Cline
- GitHub Copilot
- Goose
- 等 [20+ agents](https://skills.sh/)

### 通过 Claude Code CLI 安装

使用 Claude Code 内置的 skills 管理：

```bash
# 从本地路径安装
claude skills install /path/to/cangjie-skill

# 从 Git URL 安装
claude skills install https://github.com/louloulin/cangjie-skill.git
```

### 手动安装

将此仓库克隆到本地 skills 目录：

```bash
# 克隆仓库
mkdir -p ~/.claude/skills
cd ~/.claude/skills
git clone https://github.com/louloulin/cangjie-skill.git cangjie

# 或者复制现有仓库
cp -r /path/to/cangjie-skill ~/.claude/skills/cangjie
```

### 发布到 skills.sh

如果你是仓库维护者，可以通过以下步骤将 skill 发布到 skills.sh：

1. 确保仓库包含 `SKILL.md` 文件
2. 将仓库推送到 GitHub
3. 访问 [skills.sh](https://skills.sh/) 提交你的 skill
4. 用户即可通过 `npx skills add louloulin/cangjie-skill` 安装

详细发布指南请参考 [skills.sh 文档](https://skills.sh/docs)。

### 验证安装

安装完成后，可以通过以下方式验证：

**通过 skills CLI：**
```bash
# 列出所有已安装的 skills
npx skills list

# 查看 cangjie skill 详情
npx skills show louloulin/cangjie-skill
```

**通过 Claude Code：**
```bash
# 列出所有已安装的 skills
claude skills list

# 查看 cangjie skill 详情
claude skills show cangjie
```

### 使用 Skill

安装成功后，在 Claude Code 或其他支持的 AI agent 中，可以通过以下方式触发 cangjie skill：

- 提到"仓颉"、"Cangjie"、".cj"、"cjpm"、"cjc" 等关键词
- 要求生成、修复或分析仓颉代码
- 询问仓颉工程结构、workspace、模块设计等问题

示例：
```
/cangjie 帮我创建一个最小仓颉项目
/cangjie 修复这个 main 函数的入口签名
分析这个仓颉大仓库的模块层次
```

### 更新 Skill

```bash
# 通过 skills.sh 更新
npx skills update louloulin/cangjie-skill

# 手动更新
cd ~/.claude/skills/cangjie
git pull
```

### 卸载 Skill

```bash
# 通过 skills CLI 卸载
npx skills remove louloulin/cangjie-skill

# 手动卸载
rm -rf ~/.claude/skills/cangjie
```

## 本地使用

### 1. 运行当前测试

```bash
python3 -m unittest scripts/test_run_production_verification.py
```

### 2. 搜索本地资料

```bash
python3 scripts/search_cangjie_sources.py "main" --limit 5 --json
```

### 3. 聚合某轮 benchmark

```bash
python3 scripts/aggregate_benchmark.py /path/to/iteration-dir --skill-name cangjie --skill-path /path/to/skills/cangjie
```

### 4. 重整某轮已有验证结果

```bash
python3 scripts/real_verify_iteration.py /path/to/iteration-dir
```

## 运行前提

如果要完整跑验证链路，通常需要：

- Python 3
- `rg` 可执行文件
- `claude` CLI
- 一个包含 `skills/cangjie`、`docs/`、`release-notes/` 的上层仓库布局

其中 `run_production_verification.py` 和 `real_verify_iteration.py` 当前是按“嵌入到更大仓库中的 `skills/cangjie` 子目录”来推断路径的；它们不是完全独立仓库优先的实现。单独使用这个仓库时，最稳的是把它放回预期目录结构，或先按你的环境调整脚本里的路径推断逻辑。

`search_cangjie_sources.py` 额外支持：

```bash
export CANGJIE_DOCS_ROOT=/path/to/repo-root
```

用于显式指定文档根目录。

## 输出与评估思路

这套评测脚本不只看“回答文本像不像”，还会同时看三类信号：

- 内容是否命中预期结构
- 代理是否真的读取了 docs / skill bundle
- 使用 skill 后是否改善了通过率、耗时或 token 成本

因此它适合回答这类问题：

- 这个 skill 有没有真正被调用
- skill 有没有带来更高的正确率
- 哪些 eval 仍然容易失败
- 是资料命中不足，还是输出模板不稳
