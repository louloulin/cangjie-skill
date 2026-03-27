# Cangjie Skill

面向 AI 编码代理的仓颉语言 skill 仓库，目标是让模型在生成、修复和分析仓颉代码时，尽量基于本地官方文档与模式样例作答，减少臆造 API、错误工程结构和无效长篇输出。

这个仓库当前包含三部分核心内容：

- `SKILL.md`
  代理实际加载的 skill 说明，定义触发条件、知识源优先级、任务分流和交付风格。
- `references/`
  本地参考语料，包含仓颉开发指南、工具手册、中英文摘要、模式索引和常见任务模板。
- `evals/` 与 `scripts/`
  用于评估 skill 效果、对比“使用 skill / 不使用 skill”表现、聚合结果并生成 benchmark 报告的脚本工具链。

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

## 当前已知限制

- 仓库里目前包含 `scripts/__pycache__/` 生成物
- 验证脚本的路径假设偏向大仓库嵌入式布局
- benchmark 元数据里的 `executor_model` 和 `analyzer_model` 还是占位值
- 目前测试覆盖集中在评分与工具证据提取，还没有把整条验证链路端到端跑进自动化测试

## 后续可改进方向

- 让验证脚本同时支持独立 skill 仓库和大仓库嵌入式两种布局
- 为 benchmark 增加真实模型名与运行环境信息
- 增加端到端 smoke test
- 把 `__pycache__` 和其他生成物从仓库中移除并加入忽略规则

## 提交历史

当前仓库的两次主要提交正好对应两层功能：

- `feat: add cangjie skill and reference corpus`
- `feat: add cangjie evaluation and verification tooling`

这也基本反映了本仓库的结构边界：先有 skill 与语料，再有评测与验证工具。
