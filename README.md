# 🏛️ eCourts Scraper

Search court cases and download cause lists from Indian eCourts system.

## 🚀 Quick Setup (First Time Only)

### Step 1: Create Virtual Environment
```cmd
python -m venv venv
```
**What this does:** Creates an isolated Python environment for this project

### Step 2: Activate Virtual Environment
```cmd
venv\Scripts\activate
```
**What this does:** Switches to the project environment (you'll see `(venv)` in your command prompt)

### Step 3: Install Required Packages
```cmd
pip install -r requirements.txt
```
**What this does:** Downloads and installs all necessary Python libraries

## 🖥️ How to Run the Application

**First, always activate your virtual environment:**
```cmd
venv\Scripts\activate
```

### Option 1: Web Interface (Recommended for Beginners)
```cmd
streamlit run src/streamlit_app.py
```
**Example:** Type the command in terminal after activating venv
**Result:** Opens a web page at http://localhost:8501 with easy-to-use forms

### Option 2: Chat Interface (AI Assistant)
```cmd
chainlit run src/chainlit_app.py
```
**Example:** Type the command in terminal after activating venv
**Result:** Opens a chat interface at http://localhost:8000 where you can ask questions

### Option 3: Command Line (For Advanced Users)
```cmd
python src/ecourts_scraper.py --help
```
**Example:** Shows all available command options

**Direct CLI Examples:**
```cmd
# Search by CNR number
python src/ecourts_scraper.py --cnr "DLCT01-123456-2024"

# Search by case details
python src/ecourts_scraper.py --case-type "CRL" --case-number "12345" --year "2024"

# Download cause list
python src/ecourts_scraper.py --causelist

# Save results as JSON
python src/ecourts_scraper.py --cnr "TEST123" --save-json
```

## 📝 Usage Examples

### Searching for Cases

**Method 1: Search by CNR Number**
```
Input: DLCT01-123456-2024
Example: DLCT01-789012-2023
What it finds: Specific case with this unique court number
```

**Method 2: Search by Case Details**
```
Input: CRL 12345 2024
Example: CIV 98765 2023
What it finds: Cases matching the case type, number, and year
```

### Downloading Court Lists

**In Chat Interface:**
```
Type: causelist
Example: "Download today's causelist"
Result: Gets today's court schedule as a file
```

**In Web Interface:**
- Click "Download Cause List" button
- Select date (today/tomorrow)
- Click "Download"

## Features
- ✅ CNR & case detail search
- ✅ Today/tomorrow listing check  
- ✅ Cause list download
- ✅ JSON/CSV export
- ✅ Multiple interfaces (Web/Chat/CLI)

## Output
Results automatically saved in `output/` folder as JSON files.

---
*Demo version with mock data for testing purposes*