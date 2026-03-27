# FFI `rand` 最小模式

适用场景：

- `foreign`
- `unsafe`
- C `rand`
- 最小示例

## 默认示例

```cangjie
foreign func rand(): Int32

main() {
    let r = unsafe { rand() }
    println("生成的随机数: ${r}")
}
```

## 为什么要 `unsafe`

- C 侧函数可能产生不安全操作
- 仓颉编译器无法验证 C 代码的内存安全
- 因此 `foreign` 函数调用必须放在 `unsafe` 块中

## 默认命令

```bash
cjc rand_demo.cj -o rand_demo
./rand_demo
```
