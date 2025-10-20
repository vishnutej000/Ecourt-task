import streamlit as st
import pandas as pd
import os
import json
from datetime import datetime
from ecourts_scraper import ECourtsScraper, FileManager

st.set_page_config(page_title="eCourts", page_icon="🏛️", layout="wide")

# Initialize session state
if 'scraper' not in st.session_state:
    st.session_state.scraper = ECourtsScraper()
if 'search_history' not in st.session_state:
    st.session_state.search_history = []
if 'last_result' not in st.session_state:
    st.session_state.last_result = None

def main():
    st.title("🏛️ eCourts")
    tab1, tab2, tab3, tab4 = st.tabs(["Search", "Cause List", "History", "Help"])
    
    with tab1:
        search_page()
    with tab2:
        causelist_page()
    with tab3:
        history_page()
    with tab4:
        help_page()

def search_page():
    search_type = st.radio("Search by:", ["CNR", "Case Details"], horizontal=True)
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        if search_type == "CNR":
            cnr = st.text_input("CNR", placeholder="DLCT01-123456-2024")
            if st.button("Search", type="primary") and cnr:
                search_cnr(cnr)
        else:
            col_a, col_b, col_c = st.columns(3)
            with col_a:
                case_type = st.text_input("Type", placeholder="CRL")
            with col_b:
                case_number = st.text_input("Number", placeholder="12345")
            with col_c:
                year = st.text_input("Year", placeholder="2024")
            
            if st.button("Search", type="primary") and all([case_type, case_number, year]):
                search_case(case_type, case_number, year)
    
    with col2:
        st.info("CNR: STATE-DISTRICT-CASE-YEAR\nTypes: CRL, CIV, MAT")

def search_cnr(cnr):
    with st.spinner("Searching..."):
        result = st.session_state.scraper.search_by_cnr(cnr)
        # Add to history
        add_to_history("CNR", cnr, result)
        show_results(result)

def search_case(case_type, case_number, year):
    with st.spinner("Searching..."):
        result = st.session_state.scraper.search_by_case_details(case_type, case_number, year)
        # Add to history
        query = f"{case_type} {case_number} {year}"
        add_to_history("Case Details", query, result)
        show_results(result)

def add_to_history(search_type, query, result):
    """Add search to history"""
    history_entry = {
        "timestamp": datetime.now().isoformat(),
        "search_type": search_type,
        "query": query,
        "case_id": result.get('case_id', 'Unknown'),
        "court_name": result.get('court_name', 'Unknown'),
        "status": result.get('case_status', 'Unknown'),
        "listed_today": result.get('listed_today', False),
        "listed_tomorrow": result.get('listed_tomorrow', False),
        "serial_number": result.get('serial_number', None),
        "success": "error" not in result
    }
    st.session_state.search_history.insert(0, history_entry)  # Add to beginning
    # Keep only last 50 searches
    if len(st.session_state.search_history) > 50:
        st.session_state.search_history = st.session_state.search_history[:50]

def show_results(result):
    if "error" in result:
        st.error(result['error'])
        return
    
    st.success("Case Found")
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.write(f"**Case:** {result.get('case_id', 'Unknown')}")
        st.write(f"**Court:** {result.get('court_name', 'Unknown')}")
        st.write(f"**Status:** {result.get('case_status', 'Unknown')}")
        
        if result.get('listed_today'):
            st.success(f"Listed TODAY - #{result.get('serial_number', 'N/A')}")
        elif result.get('listed_tomorrow'):
            st.info(f"Listed TOMORROW - #{result.get('serial_number', 'N/A')}")
        else:
            st.warning("Not listed")
    
    with col2:
        if st.button("Save"):
            # Ensure output directory exists
            os.makedirs('output', exist_ok=True)
            filename = f"output/case_{result.get('case_id', 'unknown').replace('/', '_').replace(' ', '_')}"
            if FileManager.save_results(result, filename, 'json'):
                st.success(f"✅ Saved to {filename}.json")
                # Also save to session state
                st.session_state.last_result = result
            else:
                st.error("❌ Save failed")

def causelist_page():
    col1, col2 = st.columns([2, 1])
    
    with col1:
        if st.button("Download Cause List", type="primary"):
            download_causelist()
    
    with col2:
        st.info("Today's cases with serial numbers and court halls")

def download_causelist():
    with st.spinner("Loading..."):
        result = st.session_state.scraper.download_cause_list()
        
        if "error" in result:
            st.error(result['error'])
            return
        
        st.success(f"Found {result['total_cases']} cases")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Cases", result['total_cases'])
        with col2:
            st.metric("Date", result.get('date', 'Today'))
        with col3:
            st.metric("Time", result.get('download_time', 'Now')[-8:])
        
        if result.get('cases'):
            df = pd.DataFrame(result['cases'])
            st.dataframe(df, use_container_width=True, hide_index=True)
            
            col1, col2 = st.columns(2)
            with col1:
                if st.button("Save JSON"):
                    os.makedirs('output', exist_ok=True)
                    filename = f"output/causelist_{result['date'].replace('-', '')}"
                    if FileManager.save_results(result, filename, 'json'):
                        st.success(f"✅ Saved to {filename}.json")
                    else:
                        st.error("❌ Save failed")
            with col2:
                if st.button("Save CSV"):
                    os.makedirs('output', exist_ok=True)
                    filename = f"output/causelist_{result['date'].replace('-', '')}.csv"
                    df.to_csv(filename, index=False)
                    st.success(f"✅ Saved to {filename}")

def history_page():
    st.header("Search History")
    
    if not st.session_state.search_history:
        st.info("No search history yet. Start searching to see your history here.")
        return
    
    # Show statistics
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Searches", len(st.session_state.search_history))
    with col2:
        successful = sum(1 for h in st.session_state.search_history if h['success'])
        st.metric("Successful", successful)
    with col3:
        listed_today = sum(1 for h in st.session_state.search_history if h['listed_today'])
        st.metric("Listed Today", listed_today)
    
    # Clear history button
    if st.button("Clear History", type="secondary"):
        st.session_state.search_history = []
        st.rerun()
    
    # Show history table
    st.subheader("Recent Searches")
    
    # Convert history to DataFrame for better display
    if st.session_state.search_history:
        history_df = pd.DataFrame(st.session_state.search_history)
        
        # Format timestamp
        history_df['Time'] = pd.to_datetime(history_df['timestamp']).dt.strftime('%Y-%m-%d %H:%M')
        
        # Create display columns
        display_df = history_df[['Time', 'search_type', 'query', 'case_id', 'court_name', 'status']].copy()
        display_df.columns = ['Time', 'Type', 'Query', 'Case ID', 'Court', 'Status']
        
        # Add status indicators
        for idx, row in history_df.iterrows():
            if row['listed_today']:
                display_df.loc[idx, 'Status'] += " 📅 TODAY"
            elif row['listed_tomorrow']:
                display_df.loc[idx, 'Status'] += " 📅 TOMORROW"
        
        st.dataframe(display_df, use_container_width=True, hide_index=True)
        
        # Export history option
        if st.button("Export History as JSON"):
            os.makedirs('output', exist_ok=True)
            filename = f"output/search_history_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(st.session_state.search_history, f, indent=2, ensure_ascii=False)
            st.success(f"✅ History exported to {filename}")

def help_page():
    st.markdown("""
    **CNR Format:** STATE-DISTRICT-CASE-YEAR  
    **Example:** DLCT01-123456-2024
    
    **Case Types:** CRL (Criminal), CIV (Civil), MAT (Matrimonial)
    
    **Features:**
    - Search by CNR or case details
    - Check today/tomorrow listings
    - Download cause lists
    - Save as JSON/CSV
    - Track search history
    
    **Files:**
    - All results saved to `output/` folder
    - JSON format for structured data
    - CSV format for spreadsheet use
    
    *Demo version with sample data*
    """)

if __name__ == "__main__":
    main()