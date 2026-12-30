from openpyxl import load_workbook
import os

path = "excel/financial_analysis.xlsx"

print("\n========== WORKBOOK INSPECTION ==========")
print("File exists:", os.path.exists(path))

wb = load_workbook(path, data_only=False)

for ws in wb.worksheets:
    print(f"\nSHEET: {ws.title}")
    print("Dimensions:", ws.max_row, "rows x", ws.max_column, "columns")
    print("Charts:", len(ws._charts))
    print("Tables:", list(ws.tables.keys()))
    print("Freeze panes:", ws.freeze_panes)

    print("First 5 rows:")
    for row in ws.iter_rows(min_row=1, max_row=min(5, ws.max_row), values_only=True):
        print(row)

    formulas = []
    for row in ws.iter_rows():
        for cell in row:
            if isinstance(cell.value, str) and cell.value.startswith("="):
                formulas.append(cell.coordinate)

    print("Formula count:", len(formulas))

print("\n========== INSPECTION COMPLETE ==========")
