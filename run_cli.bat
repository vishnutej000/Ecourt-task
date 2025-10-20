@echo off
echo 🏛️ eCourts Scraper - Command Line Interface
echo ==========================================
echo.
echo Examples:
echo   Search by CNR:        python src/ecourts_scraper.py --cnr "DLCT01-123456-2024"
echo   Search by details:    python src/ecourts_scraper.py --case-type "CRL" --case-number "12345" --year "2024"
echo   Download cause list:  python src/ecourts_scraper.py --causelist
echo   Save results:         python src/ecourts_scraper.py --cnr "TEST123" --save-json
echo.
echo Type your command or press Ctrl+C to exit:
echo.

cmd /k "venv\Scripts\activate"