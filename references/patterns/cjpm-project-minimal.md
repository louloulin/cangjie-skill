# `cjpm` 项目最小模式

适用场景：

- 生成最小 `cjpm` 项目
- 命令行参数读取
- 入口函数 `main`
- `cjpm build` / `cjpm run`

## 默认结构

```text
project_name/
├── cjpm.toml
└── src/
    └── main.cj
```

## 默认 `cjpm.toml`

```toml
[package]
  cjc-version = "1.0.0"
  name = "project_name"
  version = "1.0.0"
  output-type = "executable"
```

## 默认 `src/main.cj`

```cangjie
package project_name

// 程序入口：读取命令行参数
main(args: Array<String>): Int64 {
    // args[0] 是程序名，args[1] 才是第一个实际参数
    if (args.size < 2) {
        println("使用方法: cjpm run -- <名字>")
        return 1
    }

    let name = args[1]
    println("你好，${name}")
    return 0
}
```

## 默认命令

```bash
cjpm build
cjpm run -- 张三
```

## 注意

- `main` 返回类型只能是 `Unit` 或整数类型
- `package` 名称要和模块上下文一致
- 如果只是最小示例，优先直接输出这套结构，不要扩展成多文件工程
