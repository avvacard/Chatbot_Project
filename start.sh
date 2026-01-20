#!/bin/bash

# Start script for HR Policy RAG Chatbot

echo "🚀 Starting HR Policy RAG Chatbot..."

# Check if .env exists
if [ ! -f backend/.env ]; then
    echo "❌ Please create backend/.env file with your OpenAI API key first"
    echo "   Copy backend/.env.example to backend/.env and add your API key"
    exit 1
fi

# Function to start backend
start_backend() {
    echo "📡 Starting backend server..."
    cd backend
    source venv/bin/activate
    python main.py &
    BACKEND_PID=$!
    echo "Backend started with PID: $BACKEND_PID"
    cd ..
}

# Function to start frontend
start_frontend() {
    echo "🌐 Starting frontend server..."
    cd frontend
    npm start &
    FRONTEND_PID=$!
    echo "Frontend started with PID: $FRONTEND_PID"
    cd ..
}

# Function to cleanup on exit
cleanup() {
    echo ""
    echo "🛑 Shutting down servers..."
    if [ ! -z "$BACKEND_PID" ]; then
        kill $BACKEND_PID 2>/dev/null
        echo "Backend server stopped"
    fi
    if [ ! -z "$FRONTEND_PID" ]; then
        kill $FRONTEND_PID 2>/dev/null
        echo "Frontend server stopped"
    fi
    exit 0
}

# Set trap to cleanup on script exit
trap cleanup SIGINT SIGTERM EXIT

# Start both servers
start_backend
sleep 3
start_frontend

echo ""
echo "✅ Both servers are starting up..."
echo "📡 Backend API: http://localhost:8000"
echo "🌐 Frontend App: http://localhost:3000"
echo ""
echo "Press Ctrl+C to stop both servers"

# Wait for servers to run
wait
