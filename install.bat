@echo off
echo ========================================
echo   小鱼干股票交易系统 - 安装依赖
echo ========================================
echo.

echo [1/2] 安装后端 Python 依赖...
cd backend
pip install -r requirements.txt
if errorlevel 1 (
    echo.
    echo [错误] 后端依赖安装失败!
    pause
    exit /b 1
)
echo [成功] 后端依赖安装完成
echo.

echo [2/2] 安装前端 Node.js 依赖...
cd ..\frontend
call npm install
if errorlevel 1 (
    echo.
    echo [错误] 前端依赖安装失败!
    pause
    exit /b 1
)
echo [成功] 前端依赖安装完成
echo.

echo ========================================
echo   所有依赖安装完成!
echo ========================================
echo.
echo 请运行 start.bat 启动系统
echo.
pause
