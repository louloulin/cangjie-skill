# `main` 签名修复最小模式

适用场景：

- `main(): String`
- 入口返回类型不合法
- 最小可运行修复

## 关键结论

- `main` 返回类型只能是 `Unit` 或整数类型
- 参数只能省略或使用 `Array<String>`

## 默认修复

```cangjie
main(): Int64 {
    println("oops")
    return 0
}
```

或：

```cangjie
main(): Unit {
    println("oops")
}
```

## 默认命令

```bash
cjc main.cj -o main
./main
```
