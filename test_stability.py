#!/usr/bin/env python3
import asyncio
import websockets
import subprocess
import time

WS_PORT = 19002
TCP_PORT = 12346

def stop_all():
    subprocess.run("pkill -9 -f websocat", shell=True, capture_output=True)
    subprocess.run("pkill -9 -f binary_echo", shell=True, capture_output=True)
    time.sleep(1)

def start_echo():
    subprocess.Popen(
        f"python3 binary_echo_server.py {TCP_PORT} > /tmp/echo-server.log 2>&1",
        shell=True, start_new_session=True
    )
    time.sleep(1)

def start_websocat():
    subprocess.Popen(
        f"RUST_LOG=info ./target/debug/websocat --config test-simple-ws.cfg > /tmp/websocat.log 2>&1",
        shell=True, start_new_session=True
    )
    time.sleep(2)

def stop_echo():
    subprocess.run("pkill -9 -f binary_echo", shell=True, capture_output=True)
    time.sleep(1)

async def send_recv(ws, data, timeout=5):
    await ws.send(data)
    return await asyncio.wait_for(ws.recv(), timeout=timeout)

async def test_tcp_backend_recovery():
    print()
    print("=" * 60)
    print("测试1: TCP后端挂掉又启动 - 同一连接autoreconnect恢复")
    print("=" * 60)
    
    stop_all()
    start_echo()
    start_websocat()
    
    print("\n[阶段1] 初始连接测试...")
    try:
        ws = await websockets.connect(f'ws://127.0.0.1:{WS_PORT}')
        r = await send_recv(ws, b'initial test')
        print(f"  ✅ 初始连接: {r!r}")
    except Exception as e:
        print(f"  ❌ 初始连接失败: {e}")
        stop_all()
        return False
    
    print("\n[阶段2] 停止TCP后端...")
    stop_echo()
    
    print("[阶段3] 发送数据（TCP后端已停止）...")
    try:
        await ws.send(b'data while down')
        r = await asyncio.wait_for(ws.recv(), timeout=3)
        print(f"  ⚠️  意外收到: {r!r}")
    except asyncio.TimeoutError:
        print(f"  ✅ 预期超时")
    except websockets.ConnectionClosed as e:
        print(f"  ⚠️  连接关闭: {e.code}")
    
    print("\n[阶段4] 恢复TCP后端, 等待autoreconnect...")
    start_echo()
    await asyncio.sleep(3)
    
    print("[阶段5] TCP后端恢复后, 同一连接发送数据...")
    try:
        r = await send_recv(ws, b'after recovery', timeout=5)
        print(f"  ✅ 恢复后测试: {r!r}")
        result = True
    except Exception as e:
        print(f"  ❌ 恢复后失败: {e}")
        result = False
    
    try:
        await ws.close()
    except:
        pass
    stop_all()
    
    print(f"\n{'✅' if result else '❌'} TCP后端恢复测试{'通过' if result else '失败'}")
    return result

async def test_websocat_recovery():
    print()
    print("=" * 60)
    print("测试2: Websocat程序挂掉再恢复")
    print("=" * 60)
    
    stop_all()
    start_echo()
    start_websocat()
    
    print("\n[阶段1] 初始连接测试...")
    try:
        ws = await websockets.connect(f'ws://127.0.0.1:{WS_PORT}')
        r = await send_recv(ws, b'initial')
        print(f"  ✅ 初始连接: {r!r}")
        await ws.close()
    except Exception as e:
        print(f"  ❌ 初始连接失败: {e}")
        stop_all()
        return False
    
    print("\n[阶段2] 停止Websocat...")
    subprocess.run("pkill -9 -f websocat", shell=True, capture_output=True)
    time.sleep(1)
    
    print("[阶段3] Websocat停止时连接测试...")
    try:
        ws = await websockets.connect(f'ws://127.0.0.1:{WS_PORT}', close_timeout=1)
        print(f"  ⚠️  意外连接成功")
        await ws.close()
    except Exception:
        print(f"  ✅ 预期连接失败")
    
    print("\n[阶段4] 重启Websocat...")
    start_websocat()
    
    print("[阶段5] Websocat恢复后连接测试...")
    try:
        ws = await websockets.connect(f'ws://127.0.0.1:{WS_PORT}')
        r = await send_recv(ws, b'after websocat recovery')
        print(f"  ✅ 恢复后测试: {r!r}")
        result = True
        await ws.close()
    except Exception as e:
        print(f"  ❌ 恢复后失败: {e}")
        result = False
    
    stop_all()
    print(f"\n{'✅' if result else '❌'} Websocat恢复测试{'通过' if result else '失败'}")
    return result

async def test_html_client_scenario():
    print()
    print("=" * 60)
    print("测试3: HTML客户端场景 - TCP后端挂掉后重连恢复")
    print("=" * 60)
    
    stop_all()
    start_echo()
    start_websocat()
    
    print("\n[阶段1] 初始连接...")
    ws = await websockets.connect(f'ws://127.0.0.1:{WS_PORT}')
    r = await send_recv(ws, b'initial')
    print(f"  ✅ 初始连接: {r!r}")
    await ws.close()
    
    print("\n[阶段2] 停止TCP后端...")
    stop_echo()
    
    print("[阶段3] 重连（模拟HTML客户端自动重连）...")
    ws2 = await websockets.connect(f'ws://127.0.0.1:{WS_PORT}')
    print(f"  WebSocket连接成功")
    
    try:
        await ws2.send(b'data while down')
        r = await asyncio.wait_for(ws2.recv(), timeout=3)
        print(f"  ⚠️  意外收到: {r!r}")
    except asyncio.TimeoutError:
        print(f"  ✅ 预期超时")
    except websockets.ConnectionClosed as e:
        print(f"  连接关闭: {e.code}")
    
    print("\n[阶段4] 恢复TCP后端...")
    start_echo()
    await asyncio.sleep(3)
    
    print("[阶段5] 在重连的连接上发送数据...")
    try:
        r = await send_recv(ws2, b'after recovery', timeout=5)
        print(f"  ✅ 恢复后测试: {r!r}")
        result = True
    except Exception as e:
        print(f"  ❌ 恢复后失败: {e}")
        result = False
    
    try:
        await ws2.close()
    except:
        pass
    stop_all()
    
    print(f"\n{'✅' if result else '❌'} HTML客户端场景{'通过' if result else '失败'}")
    return result

async def test_long_connection():
    print()
    print("=" * 60)
    print("测试4: 长连接稳定性测试")
    print("=" * 60)
    
    stop_all()
    start_echo()
    start_websocat()
    
    try:
        ws = await websockets.connect(f'ws://127.0.0.1:{WS_PORT}')
        
        print("\n连续发送10条消息...")
        success = 0
        for i in range(10):
            data = f"消息{i+1}: 测试数据hello".encode('utf-8')
            if await send_recv(ws, data) == data:
                success += 1
            await asyncio.sleep(0.3)
        
        await ws.close()
        result = success == 10
        print(f"  {'✅' if result else '❌'} 长连接测试 ({success}/10)")
    except Exception as e:
        print(f"  ❌ 长连接测试失败: {e}")
        result = False
    
    stop_all()
    return result

async def test_tcp_down_during_session():
    print()
    print("=" * 60)
    print("测试5: 会话中TCP后端挂掉再恢复（最关键场景）")
    print("=" * 60)
    
    stop_all()
    start_echo()
    start_websocat()
    
    ws = await websockets.connect(f'ws://127.0.0.1:{WS_PORT}')
    
    print("\n[1] 正常收发...")
    r = await send_recv(ws, b'step1 normal')
    print(f"  ✅ {r!r}")
    
    print("[2] 停止TCP后端...")
    stop_echo()
    
    print("[3] 发送数据（后端已停止）...")
    try:
        await ws.send(b'step3 while down')
        await asyncio.wait_for(ws.recv(), timeout=2)
        print(f"  ⚠️  意外收到响应")
    except (asyncio.TimeoutError, websockets.ConnectionClosed):
        print(f"  ✅ 预期超时/断连")
    
    print("[4] 恢复TCP后端, 等待autoreconnect...")
    start_echo()
    await asyncio.sleep(3)
    
    print("[5] 恢复后发送数据...")
    try:
        r = await send_recv(ws, b'step5 after recovery', timeout=5)
        print(f"  ✅ {r!r}")
        result = True
    except Exception as e:
        print(f"  ❌ 失败: {e}")
        result = False
    
    try:
        await ws.close()
    except:
        pass
    stop_all()
    
    print(f"\n{'✅' if result else '❌'} 会话中恢复测试{'通过' if result else '失败'}")
    return result

async def main():
    print("=" * 60)
    print("WebSocket <-> TCP 连通性稳定性测试 (autoreconnect)")
    print("=" * 60)
    
    results = []
    results.append(("TCP后端恢复(同一连接)", await test_tcp_backend_recovery()))
    results.append(("Websocat恢复", await test_websocat_recovery()))
    results.append(("HTML客户端场景", await test_html_client_scenario()))
    results.append(("长连接稳定性", await test_long_connection()))
    results.append(("会话中恢复", await test_tcp_down_during_session()))
    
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
