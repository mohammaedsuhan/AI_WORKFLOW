@echo off
REM Quick Test Script - Verify Everything Works

echo ==============================================
echo AI Test Automation - Quick Test
echo ==============================================
echo.

echo Step 1: Verifying setup...
python verify_setup.py
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo X Setup verification failed!
    echo Please run: pip install -r requirements.txt
    pause
    exit /b 1
)

echo.
echo ==============================================
echo Step 2: Generating test report...
echo ==============================================
echo.

python .windsurf\skills\ai-regression-reporter\resources\generate_report.py ^
  --result-file examples\sample_output.xml ^
  --output-dir reports ^
  --ai-provider fallback ^
  --report-title "Quick Test Report" ^
  --project-name "Test Project"

if %ERRORLEVEL% EQU 0 (
    echo.
    echo ==============================================
    echo SUCCESS! Test Complete!
    echo ==============================================
    echo.
    echo Report generated in: reports\
    echo.
    echo Next steps:
    echo 1. Open the HTML report in reports\ folder
    echo 2. Check TESTING_GUIDE.md for more tests
    echo 3. Try with your own test results
    echo.
) else (
    echo.
    echo X Report generation failed!
    echo Check the error messages above
)
pause