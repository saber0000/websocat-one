@echo off
REM Websocat 多端口服务器快速启动脚本 (Windows)

setlocal enabledelayedexpansion

set SCRIPT_DIR=%~dp0
set EXAMPLES_DIR=%SCRIPT_DIR%examples

REM 检查websocat是否可用
where websocat >nul 2>nul
if %ERRORLEVEL% neq 0 (
    echo 错误: websocat 未安装或不在PATH中
    echo.
    echo 请先安装websocat:
    echo   1. 从源码编译: cargo build --release
    echo   2. 或下载预编译版本: https://github.com/vi/websocat/releases
    exit /b 1
)

REM 解析参数
if "%1"=="" goto help
if "%1"=="help" goto help
if "%1"=="-h" goto help
if "%1"=="--help" goto help
if "%1"=="tcp-tcp" goto tcp_tcp
if "%1"=="tcp-ws" goto tcp_ws
if "%1"=="ws-tcp" goto ws_tcp
if "%1"=="http-http" goto http_http
if "%1"=="all" goto all
if "%1"=="simple" goto simple
if "%1"=="custom" goto custom

echo 错误: 未知选项 '%1'
echo.
goto help

:help
echo Websocat 多端口服务器启动脚本
echo.
echo 用法: %~nx0 [选项]
echo.
echo 选项:
echo   tcp-tcp      启动TCP到TCP代理示例
echo   tcp-ws       启动TCP到WebSocket代理示例
echo   ws-tcp       启动WebSocket到TCP代理示例
echo   http-http    启动HTTP/WebSocket服务示例
echo   all          启动综合配置示例（包含所有类型）
echo   simple       启动简单配置示例
echo   custom       启动自定义配置文件
echo   help         显示此帮助信息
echo.
echo 示例:
echo   %~nx0 tcp-tcp              # 启动TCP到TCP代理
echo   %~nx0 custom myconfig.cfg  # 使用自定义配置文件
echo.
exit /b 0

:tcp_tcp
set CONFIG_FILE=%EXAMPLES_DIR%\tcp-to-tcp.cfg
set CONFIG_NAME=TCP到TCP代理
goto start

:tcp_ws
set CONFIG_FILE=%EXAMPLES_DIR%\tcp-to-ws.cfg
set CONFIG_NAME=TCP到WebSocket代理
goto start

:ws_tcp
set CONFIG_FILE=%EXAMPLES_DIR%\ws-to-tcp.cfg
set CONFIG_NAME=WebSocket到TCP代理
goto start

:http_http
set CONFIG_FILE=%EXAMPLES_DIR%\http-to-http.cfg
set CONFIG_NAME=HTTP/WebSocket服务
goto start

:all
set CONFIG_FILE=%EXAMPLES_DIR%\comprehensive.cfg
set CONFIG_NAME=综合配置
goto start

:simple
set CONFIG_FILE=%SCRIPT_DIR%simple.cfg
set CONFIG_NAME=简单配置
goto start

:custom
if "%2"=="" (
    echo 错误: 请指定配置文件路径
    echo 用法: %~nx0 custom ^<config-file^>
    exit /b 1
)
set CONFIG_FILE=%2
set CONFIG_NAME=自定义配置
goto start

:start
if not exist "%CONFIG_FILE%" (
    echo 错误: 配置文件不存在: %CONFIG_FILE%
    exit /b 1
)

echo ======================================
echo 启动配置: %CONFIG_NAME%
echo 配置文件: %CONFIG_FILE%
echo ======================================
echo.

REM 显示配置内容
echo 配置内容:
type "%CONFIG_FILE%"
echo.
echo 按 Ctrl+C 停止服务器
echo.

REM 启动服务器
set RUST_LOG=info
websocat -f "%CONFIG_FILE%"

exit /b 0
