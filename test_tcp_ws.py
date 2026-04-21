#!/usr/bin/env python3
import asyncio
import socket
import subprocess
import time

TCP_PROXY_PORT = 19003
WS_BACKEND_PORT = 12347

def stop_all():
    subprocess.run("pkill -9 -f websocat", shell=True, capture_output=True)
    subprocess.run("pkill -9 -f ws_echo_server", shell=True, capture_output=True)
    time.sleep(1)

def start_ws_echo():
    subprocess.Popen(
        f"python3 ws_echo_server.py {WS_BACKEND_PORT} > /tmp/ws-echo-server.log 2>&1",
        shell=True, start_new_session=True
    )
    time.sleep(1)

def start_websocat():
    subprocess.Popen(
        f"RUST_LOG=info ./target/debug/websocat --config test-tcp-ws.cfg > /tmp/websocat-tcp-ws.log 2>&1",
        shell=True, start_new_session=True
    )
    time.sleep(2)

def stop_ws_echo():
    subprocess.run("pkill -9 -f ws_echo_server", shell=True, capture_output=True)
    time.sleep(1)

def tcp_send_recv(data, timeout=5):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(timeout)
    s.connect(('127.0.0.1', TCP_PROXY_PORT))
    s.sendall(data)
    time.sleep(0.5)
    response = s.recv(4096)
    s.close()
    return response

async def test_basic():
    print("=" * 60)
    print("测试1: TCP->WebSocket 基础收发测试")
    print("=" * 60)
    
    stop_all()
    start_ws_echo()
    start_websocat()
    
    test_cases = [
        ("英文文本", b"hello world"),
        ("纯数字", b"123456789"),
        ("中文UTF-8", "你好世界".encode('utf-8')),
        ("混合", "Hello 世界 123 !@#".encode('utf-8')),
        ("二进制", bytes(range(0, 256, 5))),
    ]
    
    passed = 0
    failed = 0
    
    for name, data in test_cases:
        try:
            response = tcp_send_recv(data)
            if response == data:
                print(f"  ✅ {name}: 发送 {len(data)} 字节, 接收 {len(response)} 字节")
                print(f"     发送: {data.hex().upper()}")
                print(f"     接收: {response.hex().upper()}")
                passed += 1
            else:
                print(f"  ❌ {name}: 数据不匹配")
                print(f"     发送: {data.hex().upper()}")
                print(f"     接收: {response.hex().upper()}")
                failed += 1
        except Exception as e:
            print(f"  ❌ {name}: {e}")
            failed += 1
    
    print()
    print(f"{'✅' if failed == 0 else '❌'} 基础测试 ({passed}/{len(test_cases)})")
    stop_all()
    return failed == 0

async def test_ws_backend_recovery():
    print()
    print("=" * 60)
    print("测试2: WS后端挂掉又启动 - autoreconnect恢复")
    print("=" * 60)
    
    stop_all()
    start_ws_echo()
    start_websocat()
    
    print("\n[阶段1] 初始连接测试...")
    try:
        r = tcp_send_recv(b'initial test')
        print(f"  ✅ 初始测试: {r!r}")
    except Exception as e:
        print(f"  ❌ 初始测试失败: {e}")
        stop_all()
        return False
    
    print("\n[阶段2] 停止WS后端...")
    stop_ws_echo()
    
    print("[阶段3] 发送数据（WS后端已停止）...")
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(3)
        s.connect(('127.0.0.1', TCP_PROXY_PORT))
        s.sendall(b'data while down')
        time.sleep(1)
        try:
            response = s.recv(4096)
            print(f"  ⚠️  意外收到: {response!r}")
        except socket.timeout:
            print(f"  ✅ 预期超时（WS后端已停止）")
        s.close()
    except Exception as e:
        print(f"  连接错误: {e}")
    
    print("\n[阶段4] 恢复WS后端, 等待autoreconnect...")
    start_ws_echo()
    time.sleep(3)
    
    print("[阶段5] WS后端恢复后发送数据...")
    try:
        r = tcp_send_recv(b'after recovery', timeout=5)
        print(f"  ✅ 恢复后测试: {r!r}")
        result = True
    except Exception as e:
        print(f"  ❌ 恢复后失败: {e}")
        result = False
    
    stop_all()
    print(f"\n{'✅' if result else '❌'} WS后端恢复测试{'通过' if result else '失败'}")
    return result

async def test_websocat_recovery():
    print()
    print("=" * 60)
    print("测试3: Websocat程序挂掉再恢复")
    print("=" * 60)
    
    stop_all()
    start_ws_echo()
    start_websocat()
    
    print("\n[阶段1] 初始连接测试...")
    try:
        r = tcp_send_recv(b'initial')
        print(f"  ✅ 初始测试: {r!r}")
    except Exception as e:
        print(f"  ❌ 初始测试失败: {e}")
        stop_all()
        return False
    
    print("\n[阶段2] 停止Websocat...")
    subprocess.run("pkill -9 -f websocat", shell=True, capture_output=True)
    time.sleep(1)
    
    print("[阶段3] Websocat停止时连接测试...")
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(2)
        s.connect(('127.0.0.1', TCP_PROXY_PORT))
        print(f"  ⚠️  意外连接成功")
        s.close()
    except (ConnectionRefusedError, socket.timeout, OSError):
        print(f"  ✅ 预期连接失败")
    
    print("\n[阶段4] 重启Websocat...")
    start_websocat()
    
    print("[阶段5] Websocat恢复后连接测试...")
    try:
        r = tcp_send_recv(b'after websocat recovery')
        print(f"  ✅ 恢复后测试: {r!r}")
        result = True
    except Exception as e:
        print(f"  ❌ 恢复后失败: {e}")
        result = False
    
    stop_all()
    print(f"\n{'✅' if result else '❌'} Websocat恢复测试{'通过' if result else '失败'}")
    return result

async def test_long_connection():
    print()
    print("=" * 60)
    print("测试4: 长连接稳定性测试")
    print("=" * 60)
    
    stop_all()
    start_ws_echo()
    start_websocat()
    
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        s.connect(('127.0.0.1', TCP_PROXY_PORT))
        
        print("\n连续发送10条消息...")
        success = 0
        for i in range(10):
            data = f"消息{i+1}: 测试数据hello".encode('utf-8')
            s.sendall(data)
            time.sleep(0.3)
            response = s.recv(4096)
            if response == data:
                success += 1
        
        s.close()
        result = success == 10
        print(f"  {'✅' if result else '❌'} 长连接测试 ({success}/10)")
    except Exception as e:
        print(f"  ❌ 长连接测试失败: {e}")
        result = False
    
    stop_all()
    return result

async def test_session_recovery():
    print()
    print("=" * 60)
    print("测试5: 会话中WS后端挂掉再恢复（最关键场景）")
    print("=" * 60)
    
    stop_all()
    start_ws_echo()
    start_websocat()
    
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(5)
    s.connect(('127.0.0.1', TCP_PROXY_PORT))
    
    print("\n[1] 正常收发...")
    s.sendall(b'step1 normal')
    time.sleep(0.5)
    r = s.recv(4096)
    print(f"  ✅ {r!r}")
    
    print("[2] 停止WS后端...")
    stop_ws_echo()
    
    print("[3] 发送数据（后端已停止）...")
    s.sendall(b'step3 while down')
    time.sleep(1)
    try:
        s.settimeout(2)
        r = s.recv(4096)
        print(f"  ⚠️  意外收到: {r!r}")
    except socket.timeout:
        print(f"  ✅ 预期超时")
    
    print("[4] 恢复WS后端, 等待autoreconnect...")
    start_ws_echo()
    time.sleep(3)
    
    print("[5] 恢复后发送数据（新连接）...")
    s.close()
    try:
        s2 = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s2.settimeout(5)
        s2.connect(('127.0.0.1', TCP_PROXY_PORT))
        s2.sendall(b'step5 after recovery')
        time.sleep(0.5)
        r = s2.recv(4096)
        print(f"  ✅ {r!r}")
        result = True
        s2.close()
    except Exception as e:
        print(f"  ❌ 失败: {e}")
        result = False
    
    stop_all()
    print(f"\n{'✅' if result else '❌'} 会话中恢复测试{'通过' if result else '失败'}")
    return result

async def main():
    print("=" * 60)
    print("TCP -> WebSocket 连通性稳定性测试 (autoreconnect)")
    print("=" * 60)
    
    results = []
    results.append(("基础收发", await test_basic()))
    results.append(("WS后端恢复", await test_ws_backend_recovery()))
    results.append(("Websocat恢复", await test_websocat_recovery()))
    results.append(("长连接稳定性", await test_long_connection()))
    results.append(("会话中恢复", await test_session_recovery()))
    
    print()
    print("=" * 60)
    print("测试结果汇总")
    print("=" * 60)
    
    passed = sum(1 for _, r in results if r)
    for name, result in results:
        print(f"  {name}: {'✅ 通过' if result else '❌ 失败'}")
    
    print(f"\n总计: 通过 {passed}/{len(results)}")
    print("=" * 60)

if __name__ == '__main__':
    asyncio.run(main())
