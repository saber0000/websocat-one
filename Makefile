.PHONY: all build release clean install test run help examples

# 默认目标
all: build

# 编译调试版本
build:
	@echo "编译调试版本..."
	cargo build

# 编译发布版本
release:
	@echo "编译发布版本..."
	cargo build --release
	@echo "编译完成: target/release/websocat"

# 清理编译产物
clean:
	@echo "清理编译产物..."
	cargo clean
	@echo "清理完成"

# 安装到系统
install: release
	@echo "安装websocat到/usr/local/bin..."
	sudo cp target/release/websocat /usr/local/bin/
	sudo chmod +x /usr/local/bin/websocat
	@echo "安装完成"

# 运行测试
test:
	@echo "运行测试..."
	cargo test
	@echo "测试完成"

# 运行配置测试
test-config:
	@echo "测试配置文件..."
	@chmod +x test-config.sh
	./test-config.sh

# 运行简单示例
run-simple:
	@echo "启动简单配置..."
	@chmod +x start.sh
	./start.sh simple

# 运行综合示例
run-all:
	@echo "启动综合配置..."
	@chmod +x start.sh
	./start.sh all

# 显示帮助
help:
	@echo "Websocat 多端口服务器 - Makefile"
	@echo ""
	@echo "使用方法: make [目标]"
	@echo ""
	@echo "目标:"
	@echo "  all          默认目标，编译调试版本"
	@echo "  build        编译调试版本"
	@echo "  release      编译发布版本（优化编译）"
	@echo "  clean        清理编译产物"
	@echo "  install      安装到系统（需要sudo权限）"
	@echo "  test         运行单元测试"
	@echo "  test-config  测试配置文件"
	@echo "  run-simple   运行简单配置示例"
	@echo "  run-all      运行综合配置示例"
	@echo "  examples     显示示例配置列表"
	@echo "  help         显示此帮助信息"
	@echo ""
	@echo "示例:"
	@echo "  make release        # 编译发布版本"
	@echo "  make install        # 安装到系统"
	@echo "  make run-simple     # 运行简单示例"
	@echo ""

# 显示示例列表
examples:
	@echo "可用的配置示例:"
	@echo ""
	@echo "  TCP到TCP代理:"
	@echo "    ./start.sh tcp-tcp"
	@echo "    配置文件: examples/tcp-to-tcp.cfg"
	@echo ""
	@echo "  TCP到WebSocket代理:"
	@echo "    ./start.sh tcp-ws"
	@echo "    配置文件: examples/tcp-to-ws.cfg"
	@echo ""
	@echo "  WebSocket到TCP代理:"
	@echo "    ./start.sh ws-tcp"
	@echo "    配置文件: examples/ws-to-tcp.cfg"
	@echo ""
	@echo "  HTTP/WebSocket服务:"
	@echo "    ./start.sh http-http"
	@echo "    配置文件: examples/http-to-http.cfg"
	@echo ""
	@echo "  综合配置:"
	@echo "    ./start.sh all"
	@echo "    配置文件: examples/comprehensive.cfg"
	@echo ""
	@echo "  简单配置:"
	@echo "    ./start.sh simple"
	@echo "    配置文件: simple.cfg"
	@echo ""

# Docker相关目标
docker-build:
	@echo "构建Docker镜像..."
	docker build -t websocat:latest .

docker-run:
	@echo "运行Docker容器..."
	docker run -d \
		--name websocat-server \
		-p 8080:8080 \
		-p 8081:8081 \
		-p 8082:8082 \
		-v $(PWD)/examples:/etc/websocat:ro \
		websocat:latest

docker-stop:
	@echo "停止Docker容器..."
	docker stop websocat-server || true
	docker rm websocat-server || true

docker-logs:
	docker logs -f websocat-server

# 系统服务相关目标（Linux）
service-install:
	@echo "安装systemd服务..."
	sudo cp websocat.service /etc/systemd/system/
	sudo systemctl daemon-reload
	sudo systemctl enable websocat
	@echo "服务已安装，使用 'sudo systemctl start websocat' 启动"

service-start:
	sudo systemctl start websocat

service-stop:
	sudo systemctl stop websocat

service-status:
	sudo systemctl status websocat

service-logs:
	sudo journalctl -u websocat -f
