#!/usr/bin/env python3
import asyncio
import websockets
import sys

async def ws_echo_server(port):
    print(f'WebSocket Echo Server listening on port {port}')
    sys.stdout.flush()
    
    async def handler(websocket):
        remote = websocket.remote_address
        print(f'Connection from {remote}')
        sys.stdout.flush()
        
        try:
            async for message in websocket:
                if isinstance(message, bytes):
                    print(f'Received {len(message)} bytes (binary): {message.hex().upper()}')
                else:
                    print(f'Received {len(message)} bytes (text): {message!r}')
                sys.stdout.flush()
                
                await websocket.send(message)
                print(f'Echoed back {len(message)} bytes')
                sys.stdout.flush()
        except websockets.ConnectionClosed as e:
            print(f'Connection closed: {e.code} {e.reason}')
            sys.stdout.flush()
    
    async with websockets.serve(handler, '127.0.0.1', port):
        print(f'Server ready')
        sys.stdout.flush()
        await asyncio.Future()

if __name__ == '__main__':
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 12347
    asyncio.run(ws_echo_server(port))
