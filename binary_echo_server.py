#!/usr/bin/env python3
import socket
import sys

def binary_echo_server(port):
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind(('127.0.0.1', port))
    server.listen(1)
    print(f'Binary TCP Echo Server listening on port {port}')
    sys.stdout.flush()
    
    while True:
        client, addr = server.accept()
        print(f'Connection from {addr}')
        sys.stdout.flush()
        
        while True:
            data = client.recv(4096)
            if not data:
                break
            
            # 打印接收到的原始字节数据
            print(f'Received {len(data)} bytes (raw): {data}')
            #print(f'Received {len(data)} bytes (hex): {data.hex()}')
            sys.stdout.flush()
            
            # 直接回显原始字节数据，不做任何编码转换
            client.sendall(data)
            print(f'Echoed back {len(data)} bytes')
            sys.stdout.flush()
        
        client.close()
        print(f'Connection from {addr} closed')
        sys.stdout.flush()

if __name__ == '__main__':
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 12346
    binary_echo_server(port)
