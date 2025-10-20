@echo off
echo 🏛️ eCourts Scraper - Web Interface
echo =================================
echo Starting Streamlit web interface...
echo Open your browser to: http://localhost:8501
echo Press Ctrl+C to stop
echo.

call venv\Scripts\activate
streamlit run src/streamlit_app.py