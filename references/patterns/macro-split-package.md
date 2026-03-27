# 宏分包编译最小模式

适用场景：

- 宏定义和宏调用分离
- `macro package`
- `public macro`
- `--compile-macro`
- `--import-path`

## 默认结构

```text
root_path/
├── macros/
│   └── m.cj
├── src/
│   └── demo.cj
└── target/
```

## 默认宏定义文件

```cangjie
macro package define
import std.ast.*

public macro Inner(input: Tokens) {
    return input
}
```

## 默认宏调用文件

```cangjie
import define.*

@Inner
class Demo {}

main() {
    println("test macro")
}
```

## 默认编译命令

```bash
cjc macros/m.cj --compile-macro --output-dir ./target
cjc src/demo.cj -o demo --import-path ./target --output-dir ./target
./target/demo
```

## 必须明确说明

- 宏定义和宏调用不能在同一包里
- 宏包必须先编译
- 宏定义通常需要 `public`
