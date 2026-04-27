@echo off
title 小鱼干股票交易系统
echo ========================================
echo   小鱼干股票交易系统 - 启动中...
echo ========================================
echo.

echo 启动后端服务器 (FastAPI)...
start "Backend Server" cmd /k "cd /d %~dp0backend && python -m uvicorn app.main:app --host 127.0.0.1 --port 8000"

echo 等待后端启动...
timeout /t 3 /nobreak >nul

echo.
echo 启动前端服务器 (Vite)...
start "Frontend Server" cmd /k "cd /d %~dp0frontend && npm run dev"

echo.
echo ========================================
echo   系统启动完成!
echo ========================================
echo.
echo 后端地址: http://127.0.0.1:8000
echo 前端地址: http://127.0.0.1:5173
echo.
echo 请在浏览器中访问前端地址
echo.
echo 按任意键打开浏览器...
pause >nul

start http://127.0.0.1:5173
