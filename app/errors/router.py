from fastapi import APIRouter, HTTPException, Query
from app.errors.drive_reader import search_error_code, get_drive_service, read_excel_from_drive

router = APIRouter(
    prefix="/api/errors",
    tags=["Error Code Lookup"]
)

# 1. GET BRANDS (Lists all .xlsx files in the Drive folder)
@router.get("/brands")
def get_brands():
    try:
        service = get_drive_service()
        results = service.files().list(
            q="mimeType='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' and trashed=false",
            spaces='drive',
            fields='files(name)').execute()
        
        files = results.get('files', [])
        brands = [f['name'].replace('.xlsx', '') for f in files]
        return {"brands": brands}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# 2. GET MODELS (Reads a specific file and returns unique models)
@router.get("/models")
def get_models(brand: str = Query(...)):
    try:
        file_name = f"{brand}.xlsx"
        all_sheets = read_excel_from_drive(file_name)
        
        if not all_sheets:
            raise HTTPException(status_code=404, detail="Brand file not found.")
            
        models = set()
        for sheet_name, df in all_sheets.items():
            df.columns = df.columns.str.strip()
            if 'Brand & Model' in df.columns:
                unique_models = df['Brand & Model'].dropna().unique()
                for m in unique_models:
                    models.add(str(m).strip())
                    
        return {"brand": brand, "models": list(models)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# 3. SEARCH
@router.get("/search")
def search_error(
    brand: str = Query(...),
    model: str = Query(...),
    symptom: str = Query(...)
):
    file_name = f"{brand}.xlsx"
    try:
        result = search_error_code(file_name, model, symptom)
        if not result.get("found"):
            raise HTTPException(status_code=404, detail=result.get("message"))
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))