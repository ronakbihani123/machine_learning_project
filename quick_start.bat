@echo off
REM Quick Start Script for Multi-Disease Prediction System with Admin Panel
REM This script automates the setup process for Windows

echo ==================================
echo 🚀 Multi-Disease Prediction System
echo    Admin Panel Setup
echo ==================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python is not installed. Please install Python 3.8+ first.
    pause
    exit /b 1
)

echo ✅ Python found
python --version
echo.

REM Check if pip is installed
pip --version >nul 2>&1
if errorlevel 1 (
    echo ❌ pip is not installed. Please install pip first.
    pause
    exit /b 1
)

echo ✅ pip found
echo.

REM Create virtual environment
echo 📦 Creating virtual environment...
if not exist "venv" (
    python -m venv venv
    echo ✅ Virtual environment created
) else (
    echo ⚠️  Virtual environment already exists
)
echo.

REM Activate virtual environment
echo 🔄 Activating virtual environment...
call venv\Scripts\activate.bat
echo ✅ Virtual environment activated
echo.

REM Install requirements
echo 📥 Installing dependencies...
if exist "requirements.txt" (
    pip install -r requirements.txt
    echo ✅ Dependencies installed
) else (
    echo ❌ requirements.txt not found!
    pause
    exit /b 1
)
echo.

REM Create templates directories
echo 📁 Creating template directories...
if not exist "templates\auth" mkdir templates\auth
if not exist "templates\admin" mkdir templates\admin
if not exist "static\css" mkdir static\css
if not exist "static\js" mkdir static\js
echo ✅ Directories created
echo.

REM Initialize database
echo 🗄️  Initializing database...
if exist "database.py" (
    python database.py
    echo ✅ Database initialized
) else (
    echo ❌ database.py not found!
    pause
    exit /b 1
)
echo.

REM Check if app.py exists
if not exist "app.py" (
    echo ❌ app.py not found!
    pause
    exit /b 1
)

echo ==================================
echo ✅ Setup Complete!
echo ==================================
echo.
echo 📝 Important Next Steps:
echo.
echo 1. Configure Email in app.py:
echo    - Set MAIL_USERNAME to your Gmail
echo    - Set MAIL_PASSWORD to your Gmail App Password
echo    - Get App Password: https://myaccount.google.com/apppasswords
echo.
echo 2. Create HTML Templates:
echo    - templates\auth\ (login, register, profile, etc.)
echo    - templates\admin\ (dashboard, users, etc.)
echo.
echo 3. Default Superuser Credentials:
echo    Email: admin@example.com
echo    Password: Admin@123
echo    ⚠️  CHANGE THESE AFTER FIRST LOGIN!
echo.
echo 4. Start the application:
echo    python app.py
echo.
echo 5. Access the application:
echo    Homepage: http://127.0.0.1:5000/
echo    Login: http://127.0.0.1:5000/auth/login
echo    Admin: http://127.0.0.1:5000/admin/dashboard
echo.
echo ==================================
echo 📚 Documentation:
echo    - SETUP_GUIDE.md - Detailed setup instructions
echo    - IMPLEMENTATION_SUMMARY.md - Quick reference
echo ==================================
echo.
echo 🎉 Happy coding!
echo.
pause