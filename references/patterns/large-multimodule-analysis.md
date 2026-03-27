# 大型多模块仓颉工程分析模式

适用场景：

- 用户给出真实仓颉工程路径
- 需要分析 `cjpm.toml`、`package.package-configuration` 或 `workspace`
- 需要总结层次、模块职责、依赖方向
- 需要在现有大工程中新增模块

## 分析顺序

严格按下面顺序做：

1. 先读根 `cjpm.toml`
2. 再看 `src/` 一级和二级目录
3. 先统计真实可见层次和命名模式
4. 再确认 `package.package-configuration`、`workspace`、`output-type`
5. 只有必要时才打开少量代表性源码文件
6. 最后才给新增模块建议

## 工具选择

- 优先使用 `Read`、`Glob`、`Grep` 这类结构化工具获取目录和文件信息
- 只有这些工具不足时才使用 shell
- 简单目录枚举不要默认用 `ls` / `find`

## 重点检查

- 是否使用 `package.package-configuration."..."` 管理单仓多包
- 是否使用 `[workspace]` 管理多模块
- 根模块本身的 `output-type`
- 哪些包是 `static`
- 哪些包是 `dynamic`
- 哪些包是 `executable`
- 哪些目录存在但尚未在根配置中声明
- 是否存在明确层次，如 `foundation / core / runtime / api / integration / examples / distribution / patterns`
- 是否已经存在与新增模块意图相近的包，例如 `monitoring`、`events`、`logging`

## 推荐输出格式

```markdown
## 工程概览
## 模块分层
## 依赖方向
## 库 / 动态 / 可执行模块
## 新模块建议
## 配置片段
```

## 设计建议

- 先复述当前结构，不要先重构
- 新模块优先放进现有层，而不是随便新增顶层目录
- 先说明“为什么放这里”，再给配置和源码骨架
- 如果根配置和目录树不完全一致，要显式指出“目录存在但根配置未声明”

## Token 控制

- 默认不要先读很多 `.cj` 文件
- 代表性源码文件优先选择：
  - 顶层 `pkg.cj`
  - 用户明确点名的模块
  - 可执行模块的 `main.cj`
- 还没确认当前结构前，不要直接输出大段新代码
