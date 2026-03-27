# 仓颉文档地图

这个文件只负责回答一件事：当前任务最该读哪一类原始文档。它是路由表，不是原文替代品。

## 原始文档入口

优先读当前工作区文档：

- `docs/dev-guide/source_zh_cn/`
- `docs/tools/source_zh_cn/`
- `release-notes/`

必要时回退：

- `docs/dev-guide/source_en/`
- `docs/tools/source_en/`

如果工作区没有这些目录，再读 bundled：

- `references/dev-guide/source_zh_cn/`
- `references/tools/source_zh_cn/`
- `references/dev-guide/source_en/`
- `references/tools/source_en/`

## 任务到文档的映射

### 1. 基础语法与小示例

先看：

- `first_understanding/`
- `basic_programming_concepts/`
- `basic_data_type/`
- `function/`
- `struct/`
- `enum_and_pattern_match/`
- `class_and_interface/`
- `generic/`
- `extension/`
- `error_handle/`

适用：

- 函数、结构体、类、接口、泛型、模式匹配、异常

### 2. 项目结构与构建

先看：

- `package/`
- `compile_and_build/`
- `deploy_and_run/`
- `docs/tools/source_zh_cn/cmd-tools/cjpm_manual.md`

适用：

- `cjpm` 项目
- 入口函数
- 包声明、导入
- 多文件工程
- 构建运行命令

### 3. 包设计与多模块

先看：

- `docs/tools/source_zh_cn/cmd-tools/cjpm_manual.md`
- `package/`
- `compile_and_build/cjpm_usage.md`

重点关注：

- `[workspace]`
- `[package]`
- `[dependencies]`
- `organization`
- `package.package-configuration`
- `output-type`

适用：

- `workspace`
- 本地 `path` 依赖
- 组织名
- 单仓多包 / 多层模块设计

### 4. 常用专题能力

按主题进入：

- `collections/`
- `Basic_IO/`
- `concurrency/`
- `Net/`
- `reflect_and_annotation/`
- `Macro/`
- `FFI/`
- `multiplatform/`

适用：

- 并发
- HTTP / WebSocket / Socket
- 注解、反射
- 宏
- C 互操作
- 多平台

### 5. 工具链与排错

先看：

- `docs/tools/source_zh_cn/cmd-tools/cjpm_manual.md`
- `docs/tools/source_zh_cn/cmd-tools/cjfmt_manual.md`
- `docs/tools/source_zh_cn/cmd-tools/cjdb_manual.md`
- `docs/tools/source_zh_cn/cmd-tools/cjlint_manual.md`
- `docs/tools/source_zh_cn/cmd-tools/cjcov_manual.md`
- `docs/tools/source_zh_cn/cangjie-language-server/LSPServer_manual.md`

适用：

- 构建、运行、测试、依赖树
- 格式化
- 调试
- IDE / LSP

### 6. 版本差异

先看：

- `release-notes/cangjie-1.1.0-beta.20-release-notes.md`
- `release-notes/cangjie-1.1.0-beta.23-release-notes.md`
- `release-notes/cangjie-1.1.0-beta.24-release-notes.md`
- `references/version-notes.md`

适用：

- 中心仓 `version` 字段
- `path / git / version` 互斥
- 组织名语法
- Common/Specific
- `TrustALL`
- 交叉编译和工具行为变化

### 7. 官方在线文档与中心仓

先看：

- `references/online-fallback.md`

再回退到：

- `https://cangjie-lang.cn/docs`
- `https://docs.cangjie-lang.cn/`
- `https://pkg.cangjie-lang.cn/index`

适用：

- 本地资料未命中
- 本地资料缺少新版工具说明
- 查某个仓颉生态库是否已进入中心仓

## 推荐顺序

1. 先判断任务类别
2. 先读对应 pattern
3. 再读最相关的原文 1 到 2 个
4. 只有仍不够时才扩大范围

## 不要这样做

- 不要为了一个小问题全局遍历 `docs/`
- 不要把摘要文件当成高于原文的依据
- 不要在大型仓库分析里先读很多 `.cj` 文件
- 不要在版本问题上跳过 `release-notes`
- 不要在本地资料已足够时先联网搜索
