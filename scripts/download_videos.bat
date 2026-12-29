@echo off
chcp 65001 >nul
cd /d "%~dp0"

set "YTDLP=yt-dlp"
where yt-dlp >nul 2>nul
if errorlevel 1 (
  if exist "%LOCALAPPDATA%\Microsoft\WinGet\Packages\yt-dlp.yt-dlp_Microsoft.Winget.Source_8wekyb3d8bbwe\yt-dlp.exe" (
    set "YTDLP=%LOCALAPPDATA%\Microsoft\WinGet\Packages\yt-dlp.yt-dlp_Microsoft.Winget.Source_8wekyb3d8bbwe\yt-dlp.exe"
  ) else (
    echo [提示] 找不到 yt-dlp，请先在 PowerShell 运行: winget install yt-dlp.yt-dlp
    pause
    exit /b 1
  )
)

set "JSARG="
if exist "C:\Program Files\nodejs\node.exe" (
  set "JSARG=--js-runtimes node:C:\Program Files\nodejs\node.exe"
)

rem 如需代理，运行前可设置环境变量 HTTP_PROXY，例如：set HTTP_PROXY=http://127.0.0.1:7890
set "PROXY_ARG="
if defined HTTP_PROXY (
  set "PROXY_ARG=--proxy %HTTP_PROXY%"
)

if not exist videos mkdir videos

echo 正在批量下载 urls.txt 中的视频到 videos 文件夹...
"%YTDLP%" %PROXY_ARG% %JSARG% -a urls.txt -f "b[ext=mp4]/b" -o "videos/%%(autonumber)02d_%%(title).40s.%%(ext)s"

echo.
echo 下载完成！视频都在当前目录的 videos 文件夹里。
pause
