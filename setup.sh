#!/bin/bash

echo "Setting up Audio Splitter Python..."

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

# Create virtual environment
echo "Creating virtual environment..."
python3 -m venv .venv

# Activate virtual environment
echo "Activating virtual environment..."
source .venv/bin/activate

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip

# Install requirements
echo "Installing dependencies..."
pip install -r requirements.txt

echo ""
echo "Setup complete! 🎉"
echo ""
echo "To use the audio splitter:"
echo "1. Activate the virtual environment: source .venv/bin/activate"
echo "2. Run: python separate.py your_audio_file.mp3 [quality_mode]"
echo ""
echo "Quality modes: fast, good, best"
echo "Example: python separate.py song.mp3 best"
