@echo off
REM Quick Start Script for AI Regression Reporter

echo ==============================================
echo AI Regression Reporter
echo ==============================================
echo.

REM Set your OpenAI API key here or in .env file
set OPENAI_API_KEY=your_api_key_here

REM Example: Generate report from Robot Framework output.xml
python .windsurf\skills\ai-regression-reporter\resources\generate_report.py ^
 --output-xml examples\sample_output.xml ^
 --output-dir reports ^
 --report-title "Sierra Regression Report" ^
 --project-name "Sierra SQA"

echo.
echo ==============================================
echo Report generated! Check reports folder
echo ==============================================
pause