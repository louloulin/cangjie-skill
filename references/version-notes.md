# 仓颉版本差异速记

这个文件只记录当前 skill 最常遇到、最影响工程回答的版本差异点。它不是完整 release notes。

## 1. `1.1.0-beta.20`（2026-02-27）

重点：

- `cjpm` 新增中心仓依赖的 `version` 字段
- `path`、`git`、`version` 三类依赖来源不能同时配置在同一条依赖里
- 出现下面这类报错时，应优先想到依赖来源互斥：
  - `only one of 'git' or 'path' or 'version' fields can exist`
- `cjpm` 新增流水线并行编译

回答建议：

- 如果用户是本地依赖，优先保留 `path`
- 如果用户是中心仓依赖，使用 `version`
- 不要把 `path` 和 `version` 混写

## 2. `1.1.0-beta.23`

重点：

- 支持中心仓
- 支持 Common/Specific（实验特性）
- 支持组织名语法
- 支持 Android / iOS 交叉编译
- `version` 字段从“不校验”变为“用于中心仓校验”

回答建议：

- 用户提到组织名时，提醒 `package` / `import` 要使用 `org::demo` 形式
- 用户提到 Common/Specific 时，说明属于版本相关语法
- 用户提到交叉编译时，说明命令和平台目标可能受该版本能力影响

## 3. `1.1.0-beta.24`

重点：

- 无新增特性，主要是修复
- `TrustALL` 默认不再开启，由用户控制
- `cangjie-repo.toml` 增加默认 `url`
- 修复 macOS 交叉编译 iOS 的 LTO 问题
- 修复 `cjfmt` 属性格式化问题

回答建议：

- 用户提到仓库连接、TLS 或中心仓配置时，提醒 `TrustALL` 默认关闭
- 用户提到 iOS 交叉编译异常时，可以提示先确认是否受旧版本 LTO 问题影响

## 4. 什么时候必须看版本说明

遇到这些关键词时，优先查看 release notes：

- 中心仓
- `version` 依赖
- `git/path/version` 冲突
- 组织名
- Common/Specific
- Android / iOS
- `TrustALL`

## 5. 默认表达方式

如果用户没有给出精确版本，优先这样说：

- “下面按当前文档主线处理”
- “这一点在 `1.1.0-beta.20` / `1.1.0-beta.23` 之后要特别注意”
- “如果你的环境更旧，具体字段行为可能不同”

## 6. `cjpm.toml` 与 `cjc` 输出类型不要混用

在当前工作区工具链里，`cjpm.toml` 更适合使用：

- `executable`
- `static`
- `dynamic`

而 `cjc` 文档与命令示例里常出现：

- `staticlib`
- `dylib`
- `exe`

回答建议：

- 用户要的是 `cjpm.toml` 时，优先按 `static / dynamic / executable` 写
- 用户要的是 `cjc` 命令时，才使用命令行文档里的 `--output-type=...`
