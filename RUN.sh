#!/bin/bash

echo "============================================================"
echo "Waste Operations Platform - Setup and Run"
echo "============================================================"
echo ""

echo "Step 1: Installing dependencies..."
pip install -r requirements.txt
echo ""

echo "Step 2: Initializing database and seeding sample data..."
python seed_data.py
echo ""

echo "Step 3: Starting Flask server..."
echo ""
echo "Server will start on http://localhost:5000"
echo "Press Ctrl+C to stop the server"
echo ""
python app.py
