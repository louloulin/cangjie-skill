# 仓库原始文档优先级

这个文件的作用不是重复文档内容，而是明确说明：`cangjie` skill 的原始知识源有两层，优先读工作区文档；如果工作区没有，再读技能自带的 bundled 文档。

## 总原则

生成或修复仓颉代码时，优先级如下：

1. 当前工作区中的原始文档
2. 本技能 `references/dev-guide/` 与 `references/tools/` 下的 bundled 文档
3. 本 skill 的摘要参考
4. 模型已有记忆

这样做的原因很简单：仓颉语言和工具链仍在演进，原始文档比摘要更接近真实约束，摘要只负责加速定位和压缩上下文。把开发指南和工具指南直接放进 `references/`，可以让技能在没有外部 `docs/` 的环境里仍然可用。

## 优先阅读路径

### A. 语言与工程主文档

优先读这些位置之一：

- 工作区：`docs/dev-guide/source_zh_cn/`
- 工作区：`docs/dev-guide/source_en/`
- bundled：`references/dev-guide/source_zh_cn/`
- bundled：`references/dev-guide/source_en/`

推荐先看中文，再在这些情况下回退到英文：

- 中文章节缺少某个细节
- 示例在英文版更完整
- 工具参数或术语在英文版更准确

### B. 工具链文档

优先读这些位置之一：

- 工作区：`docs/tools/source_zh_cn/`
- 工作区：`docs/tools/source_en/`
- bundled：`references/tools/source_zh_cn/`
- bundled：`references/tools/source_en/`

适用场景：

- `cjpm` 项目初始化、构建、依赖配置
- `cjfmt` 格式化
- `cjdb` 调试
- `cjlint`、`cjcov`
- LSP、HLE、CHIR、堆栈还原

## 按任务映射到文档

### 基础代码生成

先看：

- `docs/dev-guide/source_zh_cn/first_understanding/`
- `docs/dev-guide/source_zh_cn/basic_programming_concepts/`
- `docs/dev-guide/source_zh_cn/basic_data_type/`
- `docs/dev-guide/source_zh_cn/function/`

### 项目结构与构建

先看：

- `docs/dev-guide/source_zh_cn/package/`
- `docs/dev-guide/source_zh_cn/compile_and_build/`
- `docs/dev-guide/source_zh_cn/deploy_and_run/`
- `docs/tools/source_zh_cn/cmd-tools/cjpm_manual.md`

### 并发 / 网络 / 宏 / FFI / 多平台

先看：

- `docs/dev-guide/source_zh_cn/concurrency/`
- `docs/dev-guide/source_zh_cn/Net/`
- `docs/dev-guide/source_zh_cn/Macro/`
- `docs/dev-guide/source_zh_cn/FFI/`
- `docs/dev-guide/source_zh_cn/multiplatform/`

### 工具与排错

先看：

- `docs/tools/source_zh_cn/cmd-tools/cjfmt_manual.md`
- `docs/tools/source_zh_cn/cmd-tools/cjdb_manual.md`
- `docs/tools/source_zh_cn/cangjie-language-server/LSPServer_manual.md`

## 使用方式

当任务到来时，不要泛泛地“研究 docs”。先判断请求属于哪一类，再只读最相关的目录或文件。

推荐顺序：

1. 用本 skill 的摘要参考快速定位领域
2. 优先进入工作区 `docs/`；如果没有，再进入 bundled `references/dev-guide` 或 `references/tools`
3. 按原文约束生成代码
4. 输出时引用命令、包结构、限制和依赖前提

## 明确禁止的偷懒方式

- 不要只靠记忆直接编造仓颉 API
- 不要把摘要文件当成比原始文档更高优先级
- 不要在网络、宏、FFI、工具链场景中跳过原始文档
