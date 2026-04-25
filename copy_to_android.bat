@echo off
echo Copying Locomotive UI files to your Android Studio project...

set "SOURCE_DIR=%~dp0LocomotiveApp\app\src\main"
set "DEST_DIR=C:\Users\hp\AndroidStudioProjects\Locomotiveapp\app\src\main"

if not exist "%DEST_DIR%" (
    echo Error: Android Studio project not found at %DEST_DIR%
    pause
    exit /b
)

:: Copy Layouts
xcopy /s /y "%SOURCE_DIR%\res\layout\*" "%DEST_DIR%\res\layout\"
:: Copy Drawables
xcopy /s /y "%SOURCE_DIR%\res\drawable\*" "%DEST_DIR%\res\drawable\"
:: Copy Colors
xcopy /s /y "%SOURCE_DIR%\res\values\*" "%DEST_DIR%\res\values\"
:: Copy Animations
xcopy /s /y /i "%SOURCE_DIR%\res\anim" "%DEST_DIR%\res\anim\"

:: Copy Kotlin Files
xcopy /s /y "%SOURCE_DIR%\java\com\example\locomotiveapp\*" "%DEST_DIR%\java\com\example\locomotiveapp\"

echo.
echo ========================================================
echo SUCCESS! All files have been magically copied into Android Studio!
echo You can now skip Step 2 and Step 3.
echo ========================================================
pause
