#!/bin/bash

echo "停止已运行的程序..."
pkill -9 -f websocat 2>/dev/null
pkill -9 -f binary_echo 2>/dev/null
pkill -9 -f ws_echo_server 2>/dev/null
sleep 1

MODE=${1:-"ws-tcp"}

case "$MODE" in
    "ws-tcp")
        echo "=== WebSocket -> TCP 测试 ==="
        echo "启动TCP Echo服务器..."
        python3 binary_echo_server.py 12346 > /tmp/echo-server.log 2>&1 &
        sleep 1
        echo "启动WebSocket代理 (ws-l:19002 -> tcp:12346)..."
        RUST_LOG=info ./target/debug/websocat --config test-simple-ws.cfg > /tmp/websocat.log 2>&1 &
        sleep 2
        echo "服务已启动:"
        echo "  - TCP Echo服务器: 127.0.0.1:12346"
        echo "  - WebSocket代理: 127.0.0.1:19002"
        echo ""
        python3 test.py
        ;;
    "ws-tcp-stability")
        echo "=== WebSocket -> TCP 稳定性测试 ==="
        python3 test_stability.py
        ;;
    "tcp-ws")
        echo "=== TCP -> WebSocket 测试 ==="
        echo "启动WebSocket Echo服务器..."
        python3 ws_echo_server.py 12347 > /tmp/ws-echo-server.log 2>&1 &
        sleep 1
        echo "启动TCP代理 (tcp-l:19003 -> ws:12347)..."
        RUST_LOG=info ./target/debug/websocat --config test-tcp-ws.cfg > /tmp/websocat-tcp-ws.log 2>&1 &
        sleep 2
        echo "服务已启动:"
        echo "  - WebSocket Echo服务器: 127.0.0.1:12347"
        echo "  - TCP代理: 127.0.0.1:19003"
        echo ""
        python3 test_tcp_ws.py
        ;;
    "all")
        echo "=== 运行所有测试 ==="
        echo ""
        echo "--- 1. WebSocket -> TCP 基础测试 ---"
        python3 binary_echo_server.py 12346 > /tmp/echo-server.log 2>&1 &
        sleep 1
        RUST_LOG=info ./target/debug/websocat --config test-simple-ws.cfg > /tmp/websocat.log 2>&1 &
        sleep 2
        python3 test.py
        pkill -9 -f websocat 2>/dev/null
        pkill -9 -f binary_echo 2>/dev/null
        sleep 1

        echo ""
        echo "--- 2. WebSocket -> TCP 稳定性测试 ---"
        python3 test_stability.py

        echo ""
        echo "--- 3. TCP -> WebSocket 测试 ---"
        python3 test_tcp_ws.py
        ;;
    *)
        echo "用法: bash run-test.sh [模式]"
        echo ""
        echo "可用模式:"
        echo "  ws-tcp            WebSocket -> TCP 基础测试 (默认)"
        echo "  ws-tcp-stability  WebSocket -> TCP 稳定性测试"
        echo "  tcp-ws            TCP -> WebSocket 测试"
        echo "  all               运行所有测试"
        ;;
esac
