# WebSocket <-> TCP 代理测试说明

## 文件说明

| 文件 | 说明 |
|------|------|
| `test-simple-ws.cfg` | WebSocket->TCP代理配置（二进制+自动重连） |
| `test-tcp-ws.cfg` | TCP->WebSocket代理配置（二进制+自动重连） |
| `binary_echo_server.py` | TCP Echo服务器（原样返回数据） |
| `ws_echo_server.py` | WebSocket Echo服务器（原样返回数据） |
| `test-client.html` | HTML测试客户端（浏览器打开） |
| `test.py` | WS->TCP 基础测试脚本 |
| `test_stability.py` | WS->TCP 稳定性测试脚本 |
| `test_tcp_ws.py` | TCP->WS 测试脚本（含稳定性） |
| `run-test.sh` | 一键启动测试脚本 |

## 快速测试

```bash
# 编译项目
cargo build

# WebSocket -> TCP 基础测试
bash run-test.sh ws-tcp

# WebSocket -> TCP 稳定性测试
bash run-test.sh ws-tcp-stability

# TCP -> WebSocket 测试
bash run-test.sh tcp-ws

# 运行所有测试
bash run-test.sh all
```

## 场景1: WebSocket -> TCP

### 架构

```
HTML/WS客户端 ---> [ws-l:19002] ---> websocat ---> [tcp:12346] ---> TCP Echo服务器
```

### 配置 (test-simple-ws.cfg)

```ini
frontend ws_binary
    bind 127.0.0.1:19002
    mode websocket
    default_backend tcp_echo
    option binary true
    option autoreconnect true
    option autoreconnect_delay 1000

backend tcp_echo
    mode tcp
    server echo tcp:127.0.0.1:12346
```

### 手动测试步骤

```bash
# 1. 启动TCP Echo服务器
python3 binary_echo_server.py 12346 &

# 2. 启动WebSocket代理
./target/debug/websocat --config test-simple-ws.cfg

# 3. 测试
python3 test.py              # 基础测试
python3 test_stability.py    # 稳定性测试
```

### 测试内容

| 测试 | 说明 |
|------|------|
| 基础收发 | 文本、数字、中文、混合数据 |
| TCP后端恢复 | TCP后端挂掉又启动，同一连接autoreconnect恢复 |
| Websocat恢复 | Websocat挂掉再恢复，新连接正常 |
| HTML客户端场景 | TCP后端挂掉后重连恢复 |
| 长连接稳定性 | 连续发送10条消息 |
| 会话中恢复 | 会话中TCP后端挂掉再恢复 |

## 场景2: TCP -> WebSocket

### 架构

```
TCP客户端 ---> [tcp-l:19003] ---> websocat ---> [ws:12347] ---> WS Echo服务器
```

### 配置 (test-tcp-ws.cfg)

```ini
frontend tcp_to_ws
    bind 127.0.0.1:19003
    mode tcp
    default_backend ws_echo
    option binary true
    option autoreconnect true
    option autoreconnect_delay 1000

backend ws_echo
    mode websocket
    server echo ws://127.0.0.1:12347
```

### 手动测试步骤

```bash
# 1. 启动WebSocket Echo服务器
python3 ws_echo_server.py 12347 &

# 2. 启动TCP代理
./target/debug/websocat --config test-tcp-ws.cfg

# 3. 测试
python3 test_tcp_ws.py
```

### 测试内容

| 测试 | 说明 |
|------|------|
| 基础收发 | 英文、数字、中文、混合、二进制数据 |
| WS后端恢复 | WS后端挂掉又启动，autoreconnect恢复 |
| Websocat恢复 | Websocat挂掉再恢复，新连接正常 |
| 长连接稳定性 | 连续发送10条消息 |
| 会话中恢复 | 会话中WS后端挂掉再恢复 |

## 配置选项说明

| 选项 | 值 | 说明 |
|------|-----|------|
| `option binary true` | true/false | 启用二进制模式，原样传输不添加字符 |
| `option autoreconnect true` | true/false | 启用自动重连，后端恢复后自动恢复 |
| `option autoreconnect_delay` | 毫秒数 | 重连间隔，默认1000毫秒 |

autoreconnect选项可以配置在frontend或backend中，frontend优先。

### autoreconnect工作原理

当启用autoreconnect时：
1. 客户端连接后，代理自动尝试连接后端
2. 如果后端不可用，代理每隔`autoreconnect_delay`毫秒重试
3. 后端恢复后，代理自动建立连接，数据恢复正常转发
4. **同一客户端连接**无需断开重连即可恢复通信

## 端口说明

| 端口 | 场景 | 服务 |
|------|------|------|
| 19002 | WS->TCP | WebSocket代理监听端口 |
| 12346 | WS->TCP | TCP Echo服务器 |
| 19003 | TCP->WS | TCP代理监听端口 |
| 12347 | TCP->WS | WebSocket Echo服务器 |

## 常见问题

### Q: 接收数据多了一个字节 0A？

A: 这是文本模式的换行符。在配置中添加 `option binary true` 启用二进制模式。

### Q: 后端挂掉后，客户端连接无响应？

A: 确保配置中添加了 `option autoreconnect true`。启用后，后端恢复时同一连接会自动恢复通信。

### Q: 连接后没有响应？

A: 检查后端服务是否启动：
```bash
lsof -i :12346   # TCP Echo
lsof -i :12347   # WS Echo
```

### Q: 如何查看日志？

A: 启动时添加环境变量：
```bash
RUST_LOG=debug ./target/debug/websocat --config test-simple-ws.cfg
```

### Q: 测试失败怎么办？

A: 确保先停止所有旧进程：
```bash
pkill -9 -f websocat
pkill -9 -f binary_echo
pkill -9 -f ws_echo_server
```
然后重新启动服务。

## 测试结果示例

### WS->TCP 基础测试

```
============================================================
WebSocket <-> TCP 二进制模式测试
============================================================
  ✅ 文本数据: 'hello 123456 你好'
  ✅ 纯数字: '123456789'
  ✅ 中文: '你好世界'
  ✅ 混合: 'Hello 世界 123 !@#'

测试结果: 通过 4/4
```

### WS->TCP 稳定性测试

```
============================================================
WebSocket <-> TCP 连通性稳定性测试 (autoreconnect)
============================================================
  TCP后端恢复(同一连接): ✅ 通过
  Websocat恢复: ✅ 通过
  HTML客户端场景: ✅ 通过
  长连接稳定性: ✅ 通过
  会话中恢复: ✅ 通过

总计: 通过 5/5
```

### TCP->WS 测试

```
============================================================
TCP -> WebSocket 连通性稳定性测试 (autoreconnect)
============================================================
  基础收发: ✅ 通过
  WS后端恢复: ✅ 通过
  Websocat恢复: ✅ 通过
  长连接稳定性: ✅ 通过
  会话中恢复: ✅ 通过

总计: 通过 5/5
```
