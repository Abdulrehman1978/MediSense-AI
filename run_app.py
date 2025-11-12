"""
Wrapper script to run Streamlit with correct environment variables
This sets environment variables BEFORE importing any modules
"""

import os
import sys

# Set environment variables BEFORE any imports
os.environ['TRANSFORMERS_NO_TF'] = '1'
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'

# Now run streamlit
if __name__ == "__main__":
    from streamlit.web import cli as stcli
    sys.argv = ["streamlit", "run", "app.py"]
    sys.exit(stcli.main())
