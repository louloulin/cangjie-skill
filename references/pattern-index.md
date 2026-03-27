# Cangjie 常见任务入口

先用这个索引定位最短路径，不要一上来就遍历整份参考文档。

## 使用顺序

1. 先判断用户属于哪类常见任务。
2. 先读对应的 `patterns/*.md`。
3. 如果只是基础代码形状，再补读 `references/syntax-essentials.md`。
4. 只有当 pattern 不足时，再从 `references/path-index.md` 里拿精确原文路径。
5. 不要为了常见任务去全局 `Glob` 整个 `references/`。

## 常见任务到 pattern 的映射

- `cjpm` 项目骨架、命令行参数、`main` 入口：
  - `references/patterns/cjpm-project-minimal.md`
- 并发 HTTP / `stdx.net.http` / 客户端服务端最小例子：
  - `references/patterns/http-stdx-minimal.md`
- `main(): String` / 入口签名错误 / 最小修复：
  - `references/patterns/main-signature-fix.md`
- `path/git/version` 冲突 / organization / workspace 配置修复：
  - `references/patterns/version-config-fix.md`
- 包设计 / 多模块 workspace / 本地 path 依赖：
  - `references/patterns/package-workspace-design.md`
- 大型多模块工程 / layer 分析 / package-configuration：
  - `references/patterns/large-multimodule-analysis.md`
- 真实大仓里新增模块 / 直接给新文件骨架：
  - `references/patterns/existing-large-repo-module-codegen.md`
- 版本差异 / 中心仓 `version` / 组织名 / Common-Specific：
  - `references/version-notes.md`
- 本地未命中后的官方文档 / 中心仓搜索：
  - `references/online-fallback.md`
- 宏分包定义 / `--compile-macro` / `--import-path`：
  - `references/patterns/macro-split-package.md`
- FFI / `foreign` / `unsafe` / `rand` 示例：
  - `references/patterns/ffi-rand-minimal.md`
- 通用语法骨架：
  - `references/syntax-essentials.md`
- 精确原文路径：
  - `references/path-index.md`

## 回退原则

只有在以下情况下才回退到完整原文：

- 用户明确要求更深入解释
- 你需要确认一个 pattern 中未涵盖的 API 细节
- 你怀疑当前版本文档在该点上有差异

优先读最小范围的原文文件，不要同时打开很多总览文件。
