# 包设计与多模块 workspace 最小模式

适用场景：

- 设计包结构
- 规划 `workspace`
- 多模块依赖
- `import` / 可见性 / 顶层声明

## 单模块最小结构

```text
demo/
├── cjpm.toml
└── src/
    └── main.cj
```

```toml
[package]
  cjc-version = "1.0.0"
  name = "demo"
  version = "1.0.0"
  output-type = "executable"
```

```cangjie
package demo

main(): Int64 {
    return 0
}
```

## 多模块 workspace 最小结构

```text
workspace-demo/
├── cjpm.toml
├── app/
│   ├── cjpm.toml
│   └── src/
│       └── main.cj
└── core/
    ├── cjpm.toml
    └── src/
        └── utils.cj
```

根 `cjpm.toml`：

```toml
[workspace]
  members = ["app", "core"]
  build-members = ["app", "core"]
```

`core/cjpm.toml`：

```toml
[package]
  cjc-version = "1.0.0"
  name = "core"
  version = "1.0.0"
  output-type = "static"
```

`app/cjpm.toml`：

```toml
[package]
  cjc-version = "1.0.0"
  name = "app"
  version = "1.0.0"
  output-type = "executable"

[dependencies]
  core = { path = "../core" }
```

`core/src/utils.cj`：

```cangjie
package core

public func greet(name: String): String {
    return "你好，${name}"
}
```

`app/src/main.cj`：

```cangjie
package app

import core.*

main(): Int64 {
    println(greet("仓颉"))
    return 0
}
```

## 设计原则

- 包名与源码上下文一致
- 入口 `main` 只放在可执行模块
- 可复用逻辑放入独立模块
- `public` 只暴露需要跨模块使用的声明
- 用 `path` 依赖表达本地模块关系
- 根 `cjpm.toml` 中 `[workspace]` 与 `[package]` 不能同时存在
- 根 workspace 的公共依赖可供成员模块直接使用
- 若子模块配置了 `organization`，包声明和导入需要使用 `org::pkg` 形式
- `cjpm.toml` 的 `output-type` 优先使用 `static / dynamic / executable`
- 工作空间成员之间只要有 `import` 关系，就要在对应子模块里显式写 `[dependencies]`

## 默认命令

```bash
cjpm build
cjpm run
```
