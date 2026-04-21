#!/usr/bin/env python3
import asyncio
import websockets

async def test():
    print("=" * 60)
    print("WebSocket <-> TCP 二进制模式测试")
    print("=" * 60)
    
    test_cases = [
        ("文本数据", "hello 123456 你好"),
        ("纯数字", "123456789"),
        ("中文", "你好世界"),
        ("混合", "Hello 世界 123 !@#"),
    ]
    
    try:
        async with websockets.connect('ws://127.0.0.1:19002') as ws:
            passed = 0
            failed = 0
            
            for name, data in test_cases:
                bytes_data = data.encode('utf-8')
                await ws.send(bytes_data)
                response = await asyncio.wait_for(ws.recv(), timeout=5)
                
                if response == bytes_data:
                    print(f"  ✅ {name}: {data!r}")
                    print(f"     发送: {bytes_data.hex().upper()}")
                    print(f"     接收: {response.hex().upper()}")
                    passed += 1
                else:
                    print(f"  ❌ {name}: 发送 {len(bytes_data)} 字节, 接收 {len(response)} 字节")
                    failed += 1
            
            print()
            print("=" * 60)
            print(f"测试结果: 通过 {passed}/{len(test_cases)}")
            print("=" * 60)
            
            return failed == 0
    except Exception as e:
        import traceback
        print(f"❌ 测试失败: {e}")
        traceback.print_exc()
        return False

if __name__ == '__main__':
    asyncio.run(test())
