#!/bin/bash

set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

print_header() {
    echo -e "${BLUE}========================================${NC}"
    echo -e "${BLUE}$1${NC}"
    echo -e "${BLUE}========================================${NC}"
}

print_success() {
    echo -e "${GREEN}✓ $1${NC}"
}

print_error() {
    echo -e "${RED}✗ $1${NC}"
}

print_info() {
    echo -e "${YELLOW}→ $1${NC}"
}

build_macos() {
    print_header "macOS 本地编译"
    
    if ! command -v cargo &> /dev/null; then
        print_error "未安装 Rust"
        print_info "运行: curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh"
        exit 1
    fi
    
    print_info "开始编译..."
    cargo build --release --features vendored_openssl
    
    mkdir -p release
    ARCH=$(uname -m)
    cp target/release/websocat release/websocat-macos-${ARCH}
    gzip -c release/websocat-macos-${ARCH} > release/websocat-macos-${ARCH}.gz
    
    print_success "编译完成"
    ls -lh release/websocat-macos-${ARCH}*
    echo ""
    file release/websocat-macos-${ARCH}
}

build_linux_docker() {
    print_header "Docker 编译 Linux 版本 (带SSL)"
    
    if ! command -v docker &> /dev/null; then
        print_error "未安装 Docker"
        print_info "请先安装 Docker Desktop"
        exit 1
    fi
    
    if ! docker info &> /dev/null; then
        print_error "Docker 未运行"
        print_info "请启动 Docker Desktop"
        exit 1
    fi
    
    if ! command -v cross &> /dev/null; then
        print_info "安装 cross..."
        cargo install cross --git https://github.com/cross-rs/cross
    fi
    
    print_info "添加编译目标..."
    rustup target add x86_64-unknown-linux-musl
    
    ARCH=$(uname -m)
    if [ "$ARCH" = "arm64" ]; then
        print_info "Apple Silicon: 拉取 amd64 Docker 镜像..."
        docker pull --platform linux/amd64 ghcr.io/cross-rs/x86_64-unknown-linux-musl:main
        export CROSS_CONTAINER_OPTS="--platform linux/amd64"
    else
        print_info "Intel Mac: 拉取 Docker 镜像..."
        docker pull ghcr.io/cross-rs/x86_64-unknown-linux-musl:main
    fi
    
    print_info "开始编译..."
    if [ "$ARCH" = "arm64" ]; then
        export CROSS_CONTAINER_OPTS="--platform linux/amd64"
    fi
    cross build --release --target x86_64-unknown-linux-musl --features vendored_openssl
    
    mkdir -p release
    cp target/x86_64-unknown-linux-musl/release/websocat release/websocat-linux-x86_64
    gzip -c release/websocat-linux-x86_64 > release/websocat-linux-x86_64.gz
    
    print_success "编译完成"
    ls -lh release/websocat-linux-x86_64*
    echo ""
    file release/websocat-linux-x86_64
}

build_linux_zigbuild() {
    print_header "Zigbuild 编译 Linux 版本 (无SSL)"
    
    if ! command -v zig &> /dev/null; then
        print_info "安装 zig..."
        brew install zig
    fi
    
    if ! command -v cargo-zigbuild &> /dev/null; then
        print_info "安装 cargo-zigbuild..."
        cargo install cargo-zigbuild
    fi
    
    print_info "添加编译目标..."
    rustup target add x86_64-unknown-linux-musl
    
    print_info "开始编译..."
    cargo zigbuild --release --target x86_64-unknown-linux-musl --no-default-features
    
    mkdir -p release
    cp target/x86_64-unknown-linux-musl/release/websocat release/websocat-linux-x86_64-nossl
    gzip -c release/websocat-linux-x86_64-nossl > release/websocat-linux-x86_64-nossl.gz
    
    print_success "编译完成"
    ls -lh release/websocat-linux-x86_64-nossl*
    echo ""
    file release/websocat-linux-x86_64-nossl
}

build_all() {
    print_header "编译所有版本"
    
    echo ""
    build_macos
    echo ""
    
    build_linux_docker
    echo ""
    
    build_linux_zigbuild
    echo ""
    
    print_header "编译完成 - 所有产物"
    ls -lh release/
}

show_help() {
    echo "用法: $0 <命令>"
    echo ""
    echo "命令:"
    echo "  mac       macOS 本地编译 (带SSL)"
    echo "  docker    Docker 编译 Linux 版本 (带SSL)"
    echo "  zig       Zigbuild 编译 Linux 版本 (无SSL)"
    echo "  all       编译所有版本"
    echo "  help      显示帮助信息"
    echo ""
    echo "示例:"
    echo "  $0 mac       # 编译 macOS 版本"
    echo "  $0 docker    # 编译 Linux 带SSL版本"
    echo "  $0 zig       # 编译 Linux 无SSL版本"
    echo "  $0 all       # 编译所有版本"
}

case "${1:-}" in
    mac|macos)
        build_macos
        ;;
    docker|linux)
        build_linux_docker
        ;;
    zig|zigbuild)
        build_linux_zigbuild
        ;;
    all)
        build_all
        ;;
    help|--help|-h)
        show_help
        ;;
    *)
        show_help
        exit 1
        ;;
esac
