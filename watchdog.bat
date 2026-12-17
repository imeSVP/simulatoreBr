@echo off
chcp 437 >nul

cd C:\e\simulatoreBr

:: 使用WMIC获取标准日期时间
for /f "tokens=2 delims==" %%I in ('wmic os get localdatetime /value') do set datetime=%%I

:: 提取并格式化为yyyy-MM-dd
@echo off
for /f %%i in ('powershell -NoProfile -Command "((Get-Date).Date.AddDays(-1 * (([int](Get-Date).DayOfWeek - 4 + 7) %% 7))).ToString('yyyy-MM-dd')"') do set FRIDAY_DATE=%%i

set today=%datetime:~0,4%-%datetime:~4,2%-%datetime:~6,2%

set workGroup=1
set date_z=%FRIDAY_DATE%
set heartbeat_file=heartbeat_%workGroup%.txt
set max_idle=240
set check_interval=5
set max_retries=6
set retry_count=0
python main_simularoti.py %workGroup% %date_z%
python main_simularoti.py %workGroup% %date_z%
python main_simularoti.py %workGroup% %date_z%
python main_simularoti.py %workGroup% %date_z%
python main_simularoti.py %workGroup% %date_z%
python main_simularoti.py %workGroup% %date_z%
python main_simularoti.py %workGroup% %date_z%
