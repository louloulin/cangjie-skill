# Cangjie 语法速记

常见场景先读这个文件，不要每次都翻整份文档。

## 入口函数

```cangjie
main(): Unit {
    println("hello")
}
```

```cangjie
main(): Int64 {
    println("hello")
    return 0
}
```

```cangjie
main(args: Array<String>): Unit {
    for (arg in args) {
        println(arg)
    }
}
```

规则：

- 参数只能省略或使用 `Array<String>`
- 返回类型只能是 `Unit` 或整数类型

## `cjpm` 主文件

```cangjie
package demo

main(): Int64 {
    println("hello world")
    return 0
}
```

## `package` / `import`

```cangjie
package app

import core.*
```

```cangjie
package core

public func greet(name: String): String {
    return "你好，${name}"
}
```

## `struct`

```cangjie
struct Point {
    var x: Int64
    var y: Int64
}
```

```cangjie
let p = Point(1, 2)
println("${p.x}, ${p.y}")
```

## `enum` 和 `match`

```cangjie
enum Result<T> {
    Ok(T)
    Err(String)
}
```

```cangjie
func printResult(r: Result<Int64>): Unit {
    match (r) {
        case Result.Ok(value) => println("ok: ${value}")
        case Result.Err(message) => println("err: ${message}")
    }
}
```

## `Option`

```cangjie
func firstOrNone(values: Array<Int64>): Option<Int64> {
    if (values.size == 0) {
        return None
    }
    return Some(values[0])
}
```

## `class` 和 `interface`

```cangjie
interface Greeter {
    func greet(): Unit
}
```

```cangjie
class Person <: Greeter {
    let name: String

    init(name: String) {
        this.name = name
    }

    public func greet(): Unit {
        println("你好，${name}")
    }
}
```

## 泛型

```cangjie
func identity<T>(value: T): T {
    return value
}
```

```cangjie
struct Box<T> {
    let value: T
}
```

## 扩展

```cangjie
extend String {
    func shout(): String {
        return this + "!"
    }
}
```

## 异常

```cangjie
class MyError <: Exception {
    init(message: String) {
        super(message)
    }
}
```

```cangjie
func mayFail(flag: Bool): Unit {
    if (flag) {
        throw MyError("failed")
    }
}
```

```cangjie
main(): Int64 {
    try {
        mayFail(true)
    } catch (e: MyError) {
        println(e.message)
        return 1
    }
    return 0
}
```

## 集合遍历

```cangjie
let values = Array<Int64>(3, item: 0)
for (i in 0..values.size) {
    println(i)
}
```

```cangjie
for (value in values) {
    println(value)
}
```

## FFI 最小形状

```cangjie
foreign func rand(): Int32

main() {
    let r = unsafe { rand() }
    println(r)
}
```

## 宏最小形状

```cangjie
macro package define
import std.ast.*

public macro Inner(input: Tokens) {
    return input
}
```

```cangjie
import define.*

@Inner
class Demo {}
```

## 并发最小形状

```cangjie
main(): Unit {
    spawn {
        println("child")
    }
    println("main")
}
```

## HTTP 最小形状

```cangjie
import stdx.net.http.*
import std.time.*
import std.sync.*
import stdx.log.*
```
