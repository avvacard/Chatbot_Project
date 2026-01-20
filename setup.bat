@echo off
REM Setup script for HR Policy RAG Chatbot (Windows)

echo 🚀 Setting up HR Policy RAG Chatbot...

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Python is not installed. Please install Python 3.8+ first.
    pause
    exit /b 1
)

REM Check if Node.js is installed
node --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Node.js is not installed. Please install Node.js 16+ first.
    pause
    exit /b 1
)

echo ✅ Prerequisites check passed

REM Setup backend
echo 📦 Setting up backend...
cd backend

REM Create virtual environment
python -m venv venv
call venv\Scripts\activate

REM Install dependencies
echo 📥 Installing Python dependencies...
pip install -r requirements.txt

REM Create .env file if it doesn't exist
if not exist .env (
    copy .env.example .env
    echo ⚠️  Please add your OpenAI API key to backend\.env file
    echo    Edit the file and replace 'your_openai_api_key_here' with your actual API key
)

cd ..

REM Setup frontend
echo 📦 Setting up frontend...
cd frontend

REM Install dependencies
echo 📥 Installing Node.js dependencies...
npm install

cd ..

echo ✅ Setup complete!
echo.
echo 📋 Next steps:
echo 1. Add your OpenAI API key to backend\.env
echo 2. Start the backend: cd backend ^&^& venv\Scripts\activate ^&^& python main.py
echo 3. In a new terminal, start the frontend: cd frontend ^&^& npm start
echo 4. Open http://localhost:3000 in your browser
echo.
echo 🎉 Enjoy your HR Policy Chatbot!
pause
