@echo off
echo 🏛️ eCourts Scraper - Chat Interface
echo ==================================
echo Starting Chainlit chat interface...
echo Open your browser to: http://localhost:8000
echo Press Ctrl+C to stop
echo.

call venv\Scripts\activate
chainlit run src/chainlit_app.py