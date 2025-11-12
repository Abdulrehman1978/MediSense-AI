#!/bin/bash

echo "============================================"
echo "Disease Symptom Checker - Web Interface"
echo "============================================"
echo
echo "Starting web interface in your browser..."
echo
echo "The app will open automatically at:"
echo "http://localhost:8501"
echo
echo "To stop the server, press Ctrl+C in this terminal"
echo
echo "============================================"
echo

# Disable TensorFlow (not needed, we use PyTorch only)
export TRANSFORMERS_NO_TF=1
export TF_ENABLE_ONEDNN_OPTS=0

# Activate virtual environment if it exists
if [ -f "venv/bin/activate" ]; then
    source venv/bin/activate
fi

# Start Streamlit
streamlit run app.py
