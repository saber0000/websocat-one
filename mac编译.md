# macOS 本地编译

## 快速使用

```bash
./build.sh mac
```

## 环境要求

- macOS 10.15+
- Xcode Command Line Tools
- Rust 工具链

## 安装依赖

### 1. 安装 Xcode Command Line Tools

```bash
xcode-select --install
```

### 2. 安装 Rust

```bash
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh
source ~/.cargo/env
```

### 3. 安装 OpenSSL (可选，用于 SSL 功能)

```bash
brew install openssl
```

## 编译命令

### Debug 版本 (开发测试)

```bash
cargo build
```

产物位置: `target/debug/websocat`

### Release 版本 (生产部署)

```bash
cargo build --release
```

产物位置: `target/release/websocat`

### 带 SSL 功能编译

```bash
cargo build --release --features ssl
```

### 静态链接 OpenSSL

```bash
cargo build --release --features vendored_openssl
```

## 编译产物

```bash
# 查看产物信息
file target/release/websocat

# 查看大小
ls -lh target/release/websocat

# 查看依赖
otool -L target/release/websocat
```

## 创建发布包

```bash
mkdir -p release
cp target/release/websocat release/websocat-macos-$(uname -m)
gzip -c release/websocat-macos-$(uname -m) > release/websocat-macos-$(uname -m).gz
```

## 运行测试

```bash
# 编译
cargo build

# 运行基础测试
bash run-test.sh

# 运行所有测试
bash run-test.sh all
```

## 常见问题

### Q: 找不到 cargo 命令？

```bash
source ~/.cargo/env
```

或添加到 shell 配置：
```bash
echo 'source ~/.cargo/env' >> ~/.zshrc
```

### Q: OpenSSL 链接错误？

方案1: 使用 vendored_openssl 自动编译
```bash
cargo build --release --features vendored_openssl
```

方案2: 指定 OpenSSL 路径
```bash
export OPENSSL_DIR=/opt/homebrew/opt/openssl
cargo build --release --features ssl
```

### Q: 编译速度慢？

使用更多 CPU 核心：
```bash
CARGO_BUILD_JOBS=8 cargo build --release
```

### Q: 如何查看编译详情？

```bash
cargo build --release -v
```

### Q: 如何清理编译缓存？

```bash
cargo clean
```

## 开发调试

### 启用日志

```bash
RUST_LOG=debug cargo run -- --config test-simple-ws.cfg
```

### 检查代码

```bash
cargo clippy
```

### 运行单元测试

```bash
cargo test
```

## 完整编译脚本

```bash
#!/bin/bash
set -e

echo "=== macOS 本地编译 ==="

# 检查依赖
if ! command -v cargo &> /dev/null; then
    echo "错误: 未安装 Rust"
    echo "运行: curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh"
    exit 1
fi

# 编译
echo "开始编译..."
cargo build --release --features vendored_openssl

# 创建发布包
echo "创建发布包..."
mkdir -p release
ARCH=$(uname -m)
cp target/release/websocat release/websocat-macos-${ARCH}
gzip -c release/websocat-macos-${ARCH} > release/websocat-macos-${ARCH}.gz

echo "=== 编译完成 ==="
ls -lh release/

# 显示产物信息
echo ""
echo "产物信息:"
file release/websocat-macos-${ARCH}
```

## 产物对比

| 版本 | 大小 | 说明 |
|------|------|------|
| debug | ~50MB | 包含调试信息，体积大 |
| release | ~10MB | 优化后，体积小 |
| release + strip | ~8MB | 去除符号表 |

## 压缩产物

```bash
# 去除符号表 (减小体积)
strip target/release/websocat

# 或使用 UPX 压缩 (需要安装 upx)
brew install upx
upx --best target/release/websocat
```
