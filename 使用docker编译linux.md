# 使用 Docker 编译 Linux 版本

## 快速使用

```bash
./build.sh docker
```

## 适用场景

- macOS (包括 Apple Silicon M1/M2/M3/M4) 交叉编译 Linux 可执行文件
- 生成静态链接的可执行文件，兼容所有 Linux 发行版

## 环境要求

- Docker Desktop
- Rust 工具链

## 安装步骤

### 1. 安装 cross 工具

```bash
cargo install cross --git https://github.com/cross-rs/cross
```

### 2. 添加编译目标

```bash
rustup target add x86_64-unknown-linux-musl
```

### 3. 拉取 Docker 镜像

**Apple Silicon (M1/M2/M3/M4) 需要指定平台：**

```bash
docker pull --platform linux/amd64 ghcr.io/cross-rs/x86_64-unknown-linux-musl:main
```

**Intel Mac 可以直接拉取：**

```bash
docker pull ghcr.io/cross-rs/x86_64-unknown-linux-musl:main
```

## 编译命令

### Apple Silicon (M1/M2/M3/M4)

```bash
export CROSS_CONTAINER_OPTS="--platform linux/amd64"
cross build --release --target x86_64-unknown-linux-musl --features vendored_openssl
```

### Intel Mac

```bash
cross build --release --target x86_64-unknown-linux-musl --features vendored_openssl
```

## 编译产物

```
target/x86_64-unknown-linux-musl/release/websocat
```

## 验证编译结果

```bash
file target/x86_64-unknown-linux-musl/release/websocat
```

输出应包含 `static-pie linked`，表示静态链接成功。

## 创建发布包

```bash
mkdir -p release
cp target/x86_64-unknown-linux-musl/release/websocat release/websocat-linux-x86_64
gzip -c release/websocat-linux-x86_64 > release/websocat-linux-x86_64.gz
```

## 常见问题

### Q: Docker 镜像拉取失败？

检查 Docker Desktop 是否运行：
```bash
docker info
```

### Q: 编译卡住不动？

Docker 容器首次启动较慢，特别是 Apple Silicon 需要模拟 x86_64。耐心等待。

### Q: OpenSSL 编译失败？

确保使用 `--features vendored_openssl` 参数，这会自动编译 OpenSSL。

### Q: 如何编译其他架构？

```bash
# ARM64 (树莓派等)
rustup target add aarch64-unknown-linux-musl
docker pull --platform linux/arm64 ghcr.io/cross-rs/aarch64-unknown-linux-musl:main
cross build --release --target aarch64-unknown-linux-musl --features vendored_openssl
```

## 完整脚本

```bash
#!/bin/bash
set -e

echo "=== 编译 Linux x86_64 版本 ==="

# 安装 cross
if ! command -v cross &> /dev/null; then
    echo "安装 cross..."
    cargo install cross --git https://github.com/cross-rs/cross
fi

# 添加目标
echo "添加编译目标..."
rustup target add x86_64-unknown-linux-musl

# 拉取镜像 (Apple Silicon)
echo "拉取 Docker 镜像..."
docker pull --platform linux/amd64 ghcr.io/cross-rs/x86_64-unknown-linux-musl:main

# 编译
echo "开始编译..."
export CROSS_CONTAINER_OPTS="--platform linux/amd64"
cross build --release --target x86_64-unknown-linux-musl --features vendored_openssl

# 创建发布包
echo "创建发布包..."
mkdir -p release
cp target/x86_64-unknown-linux-musl/release/websocat release/websocat-linux-x86_64
gzip -c release/websocat-linux-x86_64 > release/websocat-linux-x86_64.gz

echo "=== 编译完成 ==="
ls -lh release/
```
