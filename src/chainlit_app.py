import chainlit as cl
import sys
import os
sys.path.append(os.path.dirname(__file__))

from ecourts_scraper import ECourtsScraper, FileManager
from datetime import datetime

scraper = ECourtsScraper()

@cl.on_chat_start
async def start():
    await cl.Message(
        content="""# 🏛️ eCourts

**Search options:**
- CNR: `DLCT01-123456-2024`
- Case details: `CRL 12345 2024`
- Cause list: `causelist`

What would you like to search?"""
    ).send()

@cl.on_message
async def main(message: cl.Message):
    user_input = message.content.strip()
    msg = cl.Message(content="Searching...")
    await msg.send()
    
    try:
        if user_input.lower() in ['causelist', 'cause list', 'list']:
            result = scraper.download_cause_list()
            await handle_causelist(result, msg)
        elif '-' in user_input and len(user_input) > 10:
            result = scraper.search_by_cnr(user_input)
            await handle_case_result(result, msg)
        elif len(user_input.split()) == 3:
            parts = user_input.split()
            result = scraper.search_by_case_details(parts[0], parts[1], parts[2])
            await handle_case_result(result, msg)
        else:
            await msg.update(content="Try: CNR `DLCT01-123456-2024` or `CRL 12345 2024` or `causelist`")
    except Exception as e:
        await msg.update(content=f"Error: {str(e)}")

async def handle_case_result(result, msg):
    if "error" in result:
        await msg.update(content=f"Search failed: {result['error']}")
        return
    
    content = f"""**Case Found**

Case: {result.get('case_id', 'Unknown')}
Court: {result.get('court_name', 'Unknown')}
Status: {result.get('case_status', 'Unknown')}

"""
    
    if result.get('listed_today'):
        content += f"Listed TODAY - #{result.get('serial_number', 'N/A')}\n"
    elif result.get('listed_tomorrow'):
        content += f"Listed TOMORROW - #{result.get('serial_number', 'N/A')}\n"
    else:
        content += "Not listed today or tomorrow\n"
    
    if result.get('pdf_available'):
        content += "PDF: Available\n"
    
    await msg.update(content=content)
    
    filename = f"case_{result.get('case_id', 'unknown').replace('/', '_').replace(' ', '_')}"
    FileManager.save_results(result, f"output/{filename}", "json")

async def handle_causelist(result, msg):
    if "error" in result:
        await msg.update(content=f"Download failed: {result['error']}")
        return
    
    total = result.get('total_cases', 0)
    date = result.get('date', 'Unknown')
    
    content = f"""**Cause List**

Date: {date}
Cases: {total}
Court: {result.get('court_name', 'Unknown')}

First 5 cases:
"""
    
    cases = result.get('cases', [])[:5]
    for i, case in enumerate(cases, 1):
        content += f"{i}. #{case.get('serial_number')} - {case.get('case_number')} - {case.get('parties')[:30]}...\n"
    
    if total > 5:
        content += f"\n... and {total - 5} more cases"
    
    await msg.update(content=content)
    
    filename = f"causelist_{datetime.now().strftime('%Y%m%d')}"
    FileManager.save_results(result, f"output/{filename}", "json")

if __name__ == "__main__":
    pass