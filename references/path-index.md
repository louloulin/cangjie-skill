# Cangjie 精确路径索引

用这个文件拿“精确路径”，避免模型凭印象猜错目录和文件名。

## 使用原则

1. 先用 `references/pattern-index.md` 定位任务类别。
2. 再从本文件取得最小范围的精确原文路径。
3. 不要先 `Glob` 整个 `references/`。

## 常见任务

### `cjpm` 项目与入口函数

- `references/dev-guide/source_zh_cn/first_understanding/hello_world.md`
- `references/dev-guide/source_zh_cn/package/entry.md`
- `references/dev-guide/source_zh_cn/package/package_overview.md`
- `references/dev-guide/source_zh_cn/package/package_name.md`
- `references/dev-guide/source_zh_cn/package/import.md`
- `references/dev-guide/source_zh_cn/package/toplevel_access.md`
- `references/dev-guide/source_zh_cn/compile_and_build/cjpm_usage.md`
- `references/tools/source_zh_cn/cmd-tools/cjpm_manual.md`

### HTTP 并发与 `stdx`

- `references/dev-guide/source_zh_cn/Net/net_http.md`
- `references/dev-guide/source_zh_cn/Net/net_overview.md`
- `references/dev-guide/source_zh_cn/concurrency/concurrency_overview.md`
- `references/dev-guide/source_zh_cn/concurrency/create_thread.md`
- `references/dev-guide/source_zh_cn/concurrency/sync.md`

### `main` 签名修复

- `references/dev-guide/source_zh_cn/package/entry.md`

### 宏分包编译

- `references/dev-guide/source_zh_cn/Macro/macro_introduction.md`
- `references/dev-guide/source_zh_cn/Macro/defining_and_importing_macro_package.md`
- `references/dev-guide/source_zh_cn/Macro/compiling_error_reporting_and_debugging.md`

### FFI / `foreign` / `unsafe`

- `references/dev-guide/source_zh_cn/FFI/cangjie-c.md`

## 常见错误路径

不要猜成这些不存在或不稳定的名字：

- `references/dev-guide/package/package_overview.md`
- `references/dev-guide/compile_and_build/cjpm_guide.md`
- `references/dev-guide/first_program/hello_world.md`
- `references/dev-guide/ffi/foreign_func_interface.md`
- `references/dev-guide/macro/macro_overview.md`
