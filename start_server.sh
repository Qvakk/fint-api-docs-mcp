#!/bin/bash
echo "Starting FINT API Docs MCP Server..."
echo "====================================="
if ! command -v python3 &> /dev/null; then
    echo "Error: Python is not installed or not in PATH"
    exit 1
fi
echo "Checking dependencies..."
if ! python3 -c "import fastapi" 2>/dev/null; then
    echo "Installing dependencies..."
    pip install -r requirements.txt
fi
echo "Starting server..."
python3 -m app.main
