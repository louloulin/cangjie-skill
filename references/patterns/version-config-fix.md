# 版本差异与配置修复最小模式

适用场景：

- `path / git / version` 依赖冲突
- `only one of 'git' or 'path' or 'version' fields can exist`
- `organization` 包声明与导入
- workspace 根配置约束

## 最短读取路径

1. 先看用户给出的 `cjpm.toml` 片段
2. 再读：
   - `references/version-notes.md`
   - `docs/tools/source_zh_cn/cmd-tools/cjpm_manual.md` 的相关片段
3. 不要为这种题去扫整个 `docs/`

## 默认回答顺序

1. 先指出报错根因
2. 再给修正后的配置片段
3. 再给 `package` / `import` 正确写法
4. 最后补 2 到 4 行 workspace 注意事项

## 高频规则

### 依赖来源互斥

- 本地依赖：`path`
- git 依赖：`git`
- 中心仓依赖：`version`

三者同一条依赖里只能出现一种。

### organization

如果配置了：

```toml
organization = "acme"
```

那么源码中应写成：

```cangjie
package acme::demo
import acme::demo.*
```

### workspace

- 根 `cjpm.toml` 的 `[workspace]` 和 `[package]` 不能共存
- workspace 根公共依赖可供成员模块直接使用

## Token 控制

- 默认不展开“完整工程课”
- 用户没问时，不要顺带讲中心仓发布流程
- 用户没问时，不要补很多无关字段
