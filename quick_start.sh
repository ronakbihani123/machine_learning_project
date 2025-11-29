
#!/bin/bash

# Quick Start Script for Multi-Disease Prediction System with Admin Panel
# This script automates the setup process

echo "=================================="
echo "🚀 Multi-Disease Prediction System"
echo "   Admin Panel Setup"
echo "=================================="
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8+ first."
    exit 1
fi

echo "✅ Python 3 found: $(python3 --version)"
echo ""

# Check if pip is installed
if ! command -v pip3 &> /dev/null; then
    echo "❌ pip3 is not installed. Please install pip first."
    exit 1
fi

echo "✅ pip3 found"
echo ""

# Create virtual environment
echo "📦 Creating virtual environment..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "✅ Virtual environment created"
else
    echo "⚠️  Virtual environment already exists"
fi
echo ""

# Activate virtual environment
echo "🔄 Activating virtual environment..."
source venv/bin/activate || . venv/Scripts/activate
echo "✅ Virtual environment activated"
echo ""

# Install requirements
echo "📥 Installing dependencies..."
if [ -f "requirements.txt" ]; then
    pip install -r requirements.txt
    echo "✅ Dependencies installed"
else
    echo "❌ requirements.txt not found!"
    exit 1
fi
echo ""

# Create templates directories
echo "📁 Creating template directories..."
mkdir -p templates/auth
mkdir -p templates/admin
mkdir -p static/css
mkdir -p static/js
echo "✅ Directories created"
echo ""

# Initialize database
echo "🗄️  Initializing database..."
if [ -f "database.py" ]; then
    python3 database.py
    echo "✅ Database initialized"
else
    echo "❌ database.py not found!"
    exit 1
fi
echo ""

# Check if app.py exists
if [ ! -f "app.py" ]; then
    echo "❌ app.py not found!"
    exit 1
fi

echo "=================================="
echo "✅ Setup Complete!"
echo "=================================="
echo ""
echo "📝 Important Next Steps:"
echo ""
echo "1. Configure Email in app.py:"
echo "   - Set MAIL_USERNAME to your Gmail"
echo "   - Set MAIL_PASSWORD to your Gmail App Password"
echo "   - Get App Password: https://myaccount.google.com/apppasswords"
echo ""
echo "2. Create HTML Templates:"
echo "   - templates/auth/ (login, register, profile, etc.)"
echo "   - templates/admin/ (dashboard, users, etc.)"
echo ""
echo "3. Default Superuser Credentials:"
echo "   Email: admin@example.com"
echo "   Password: Admin@123"
echo "   ⚠️  CHANGE THESE AFTER FIRST LOGIN!"
echo ""
echo "4. Start the application:"
echo "   python3 app.py"
echo ""
echo "5. Access the application:"
echo "   Homepage: http://127.0.0.1:5000/"
echo "   Login: http://127.0.0.1:5000/auth/login"
echo "   Admin: http://127.0.0.1:5000/admin/dashboard"
echo ""
echo "=================================="
echo "📚 Documentation:"
echo "   - SETUP_GUIDE.md - Detailed setup instructions"
echo "   - IMPLEMENTATION_SUMMARY.md - Quick reference"
echo "=================================="
echo ""
echo "🎉 Happy coding!"
echo ""