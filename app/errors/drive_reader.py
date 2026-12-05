import io
import pandas as pd
import os
import json
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload




SCOPES = ['https://www.googleapis.com/auth/drive.readonly']

def get_drive_service():
    # 1. Try to read from Environment Variable (For Render/AWS)
    creds_json = os.getenv("GOOGLE_CREDENTIALS")
    
    if creds_json:
        creds_dict = json.loads(creds_json)
        creds = service_account.Credentials.from_service_account_info(
            creds_dict, scopes=SCOPES)
    else:
        # 2. Fallback to local file (For your laptop)
        creds = service_account.Credentials.from_service_account_file(
            'credentials.json', scopes=SCOPES)
            
    return build('drive', 'v3', credentials=creds)


def find_file_id(file_name: str):
    service = get_drive_service()
    results = service.files().list(
        q=f"name='{file_name}' and trashed=false",
        spaces='drive',
        fields='files(id, name)').execute()
    items = results.get('files', [])
    return items[0]['id'] if items else None

def read_excel_from_drive(file_name: str):
    file_id = find_file_id(file_name)
    if not file_id:
        return None

    service = get_drive_service()
    request = service.files().get_media(fileId=file_id)
    
    fh = io.BytesIO()
    downloader = MediaIoBaseDownload(fh, request)
    done = False
    while done is False:
        status, done = downloader.next_chunk()
    
    fh.seek(0)
    
    # Read ALL sheets, but we will search ROWS, not sheet names.
        # header=2 tells pandas to start reading from the 3rd row (0-indexed: 0, 1, 2)
    all_sheets = pd.read_excel(fh, sheet_name=None, header=2)
    return all_sheets

def search_error_code(brand_file: str, model_name: str, symptom: str):
    """
    model_name: e.g., "Star Charge Fast 720"
    symptom: e.g., "Grounding Error"
    """
    all_sheets = read_excel_from_drive(brand_file)
    if not all_sheets:
        return {"error": f"File {brand_file} not found in Drive."}

    for sheet_name, df in all_sheets.items():
        # Clean up column names
        df.columns = df.columns.str.strip()
        
        # Skip sheets that don't have the required columns
        if 'Brand & Model' not in df.columns:
            continue

                # Find the row that matches BOTH the model and the symptom
        # We use .str.strip() to remove any hidden spaces
        model_match = df['Brand & Model'].astype(str).str.strip().str.contains(model_name, case=False, na=False)
        symptom_match = df['Error Code / Dashboard Message'].astype(str).str.strip().str.contains(symptom, case=False, na=False)
        
        match = df[model_match & symptom_match]
        
        if not match.empty:
            row = match.iloc[0]
            return {
                "found": True,
                "model": row['Brand & Model'],
                "error_code": row['Error Code / Dashboard Message'],
                "severity": row['Severity'],
                "system_affected": row['System Affected'],
                "step_1_question": row['Step 1: Agent Question'],
                "step_1_yes": row['Step 1: If YES (Action / Next Step)'],
                "step_1_no": row['Step 1: If NO (Action / Next Step)'],
                "step_2_question": row['Step 2: Agent Question (If needed)'],
                "step_2_yes": row['Step 2: If YES (Action)'],
                "step_2_no": row['Step 2: If NO (Action)'],
                "final_driver_instruction": row['Final Driver Instruction (Read Aloud)'],
                "final_helpdesk_action": row['Final Helpdesk / ROC Action'],
                "field_escalation": row['Field Escalation?'],
            }
            
    return {"found": False, "message": f"No matching error found for {model_name} with symptom {symptom}."}