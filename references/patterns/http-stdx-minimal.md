# 并发 HTTP 最小模式

适用场景：

- 本地服务端 + 本地客户端
- `spawn` 并发
- `stdx.net.http`
- 提醒 `stdx` 不是基础 SDK 内置

## 默认结构

```text
http_demo/
├── cjpm.toml
└── src/
    └── main.cj
```

## 默认依赖提醒

- `stdx.net.http.*`
- `stdx.log.*`

这两类能力通常需要额外下载 `stdx` 软件包并在 `cjpm.toml` 中配置。

## 默认 `src/main.cj`

```cangjie
import stdx.net.http.*
import std.time.*
import std.sync.*
import stdx.log.*

let server = ServerBuilder()
    .addr("127.0.0.1")
    .port(0)
    .build()

func startServer(): Unit {
    server.distributor.register("/hello", { httpContext =>
        httpContext.responseBuilder.body("Hello Cangjie!")
    })
    server.logger.level = LogLevel.OFF
    server.serve()
}

func startClient(): Unit {
    let client = ClientBuilder().build()
    let response = client.get("http://127.0.0.1:${server.port}/hello")
    let buffer = Array<Byte>(32, repeat: 0)
    let length = response.body.read(buffer)
    println(String.fromUtf8(buffer[..length]))
    client.close()
}

main(): Unit {
    spawn {
        startServer()
    }
    sleep(Duration.second)
    startClient()
}
```

## 默认命令

```bash
cjpm build
cjpm run
```

## 注意

- 优先输出单文件项目版，不要默认拆成多个源码文件
- 如果 API 名字不确定，要显式说明“按本地 SDK 核对”
