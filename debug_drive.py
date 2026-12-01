from app.errors.drive_reader import read_excel_from_drive
import pandas as pd

# Force pandas to show all columns
pd.set_option('display.max_columns', None)

all_sheets = read_excel_from_drive("Wanbang.xlsx")
if all_sheets:
    for sheet_name, df in all_sheets.items():
        print(f"--- Sheet: {sheet_name} ---")
        print("Columns:", df.columns.tolist())
        print("First 3 rows of Model & Error columns:")
        print(df[['Brand & Model', 'Error Code / Dashboard Message']].head(3))
else:
    print("File not found or empty.")