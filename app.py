"""Main entry point for EventOps AI Streamlit application."""

import warnings
warnings.filterwarnings("ignore", message="Accessing `__path__`")

from src.ui.streamlit_app import main

if __name__ == "__main__":
    main()
