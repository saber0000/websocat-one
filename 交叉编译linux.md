# 使用 cargo-zigbuild 交叉编译 Linux 版本

## 快速使用

```bash
./build.sh zig
```

## 适用场景

- macOS 交叉编译 Linux 可执行文件
- 不需要 Docker，使用 zig 作为链接器
- 编译速度快

## 环境要求

- macOS 10.15+
- Rust 工具链
- zig 0.11+

## 安装步骤

### 1. 安装 zig

```bash
brew install zig
```

### 2. 安装 cargo-zigbuild

```bash
cargo install cargo-zigbuild
```

### 3. 添加编译目标

```bash
rustup target add x86_64-unknown-linux-musl
```

## 编译命令

### 无 SSL 版本（推荐，体积小）

```bash
cargo zigbuild --release --target x86_64-unknown-linux-musl --no-default-features
```

### 带 SSL 版本

**注意**: cargo-zigbuild 编译 OpenSSL 可能失败，建议使用 Docker 方式编译带 SSL 版本。

如果需要 SSL 功能，请参考 `使用docker编译linux.md`。

## 编译产物

```
target/x86_64-unknown-linux-musl/release/websocat
```

## 版本对比

| 版本 | 大小 | 功能 |
|------|------|------|
| 无SSL | ~3.2MB | WebSocket/TCP 代理，无加密 |
| 带SSL | ~11MB | WebSocket/TCP 代理，支持 wss:// |

## 验证编译结果

```bash
file target/x86_64-unknown-linux-musl/release/websocat
```

输出应包含 `statically linked`，表示静态链接成功。

## 创建发布包

```bash
mkdir -p release
cp target/x86_64-unknown-linux-musl/release/websocat release/websocat-linux-x86_64-nossl
gzip -c release/websocat-linux-x86_64-nossl > release/websocat-linux-x86_64-nossl.gz
```

## 常见问题

### Q: OpenSSL 编译失败？

OpenSSL 使用 vendored 方式在 zigbuild 下可能失败。解决方案：

1. 使用无 SSL 版本（如果不需要 wss://）
2. 使用 Docker 方式编译（参考 `使用docker编译linux.md`）

### Q: zig 命令找不到？

```bash
brew install zig
```

### Q: 编译目标不支持？

```bash
rustup target add x86_64-unknown-linux-musl
```

### Q: 如何编译其他架构？

```bash
# ARM64 (树莓派等)
rustup target add aarch64-unknown-linux-musl
cargo zigbuild --release --target aarch64-unknown-linux-musl --no-default-features
```

## 完整编译脚本

```bash
#!/bin/bash
set -e

echo "=== 使用 zigbuild 编译 Linux 版本 ==="

# 检查依赖
if ! command -v zig &> /dev/null; then
    echo "安装 zig..."
    brew install zig
fi

if ! command -v cargo-zigbuild &> /dev/null; then
    echo "安装 cargo-zigbuild..."
    cargo install cargo-zigbuild
fi

# 添加目标
echo "添加编译目标..."
rustup target add x86_64-unknown-linux-musl

# 编译
echo "开始编译..."
cargo zigbuild --release --target x86_64-unknown-linux-musl --no-default-features

# 创建发布包
echo "创建发布包..."
mkdir -p release
cp target/x86_64-unknown-linux-musl/release/websocat release/websocat-linux-x86_64-nossl
gzip -c release/websocat-linux-x86_64-nossl > release/websocat-linux-x86_64-nossl.gz

echo "=== 编译完成 ==="
ls -lh release/

# 显示产物信息
echo ""
echo "产物信息:"
file release/websocat-linux-x86_64-nossl
```

## 部署到 Linux

```bash
# 上传并解压
scp release/websocat-linux-x86_64-nossl.gz user@server:/tmp/
ssh user@server
cd /tmp
gunzip websocat-linux-x86_64-nossl.gz
chmod +x websocat-linux-x86_64-nossl
sudo mv websocat-linux-x86_64-nossl /usr/local/bin/websocat

# 验证
websocat --version
```

## 注意事项

1. **无SSL版本**: 不支持 `wss://` 协议，仅支持 `ws://`
2. **静态链接**: 无需任何动态库依赖，可在任何 x86_64 Linux 运行
3. **体积小**: 相比带SSL版本，体积减少约70%
