from pathlib import Path

import pandas as pd

from openpyxl import Workbook
from openpyxl.chart import LineChart, BarChart, DoughnutChart, Reference
from openpyxl.chart.label import DataLabelList
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.formatting.rule import ColorScaleRule
from openpyxl.utils import get_column_letter


# ============================================================
# LOAD DATA
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]
raw_file = PROJECT_ROOT / "data" / "raw" / "transactions.csv"
clean_file = PROJECT_ROOT / "data" / "processed" / "clean.csv"
output_dir = PROJECT_ROOT / "excel"

if not raw_file.exists() or not clean_file.exists():
    raise FileNotFoundError(
        "Required data files are missing. Run "
        "'python src/generate_data.py' and then "
        "'python src/data_cleaning.py' from the project root first."
    )

raw = pd.read_csv(raw_file)
clean = pd.read_csv(clean_file)

output_dir.mkdir(parents=True, exist_ok=True)

wb = Workbook()
summary = wb.active
summary.title = "Summary"

currency_format = '"₹"#,##0.00'
percentage_format = "0.0%"

DARK_BLUE = "17365D"
MEDIUM_BLUE = "4472C4"
LIGHT_BLUE = "D9EAF7"
WHITE = "FFFFFF"
LIGHT_GREY = "F2F2F2"
GREEN = "E2F0D9"

# ============================================================
# CREATE DATA SHEETS
# ============================================================

def dump(name, df):

    ws = wb.create_sheet(name)

    ws.append(list(df.columns))

    for row in df.astype(object).where(
        df.notna(), None
    ).values.tolist():

        ws.append(row)

    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions

    return ws


dump("Raw", raw)
clean_ws = dump("Clean", clean)

n = len(clean) + 1


# ============================================================
# FINANCIAL CALCULATIONS
# ============================================================

clean_ws["L1"] = "revenue"
clean_ws["M1"] = "gross_profit"
clean_ws["N1"] = "operating_profit"

for i in range(2, n + 1):

    clean_ws[f"L{i}"] = f"=E{i}*F{i}"

    clean_ws[f"M{i}"] = f"=L{i}-E{i}*G{i}"

    clean_ws[f"N{i}"] = f"=M{i}-H{i}-I{i}"


def rng(col):

    return f"Clean!${col}$2:${col}${n}"


# ============================================================
# SUMMARY DASHBOARD
# ============================================================

summary.merge_cells("A1:L1")

summary["A1"] = "FINANCIAL PERFORMANCE DASHBOARD"

summary["A1"].font = Font(
    bold=True,
    size=20,
    color=WHITE
)

summary["A1"].fill = PatternFill(
    "solid",
    fgColor=DARK_BLUE
)

summary["A1"].alignment = Alignment(
    horizontal="center",
    vertical="center"
)

summary.row_dimensions[1].height = 38


# KPI CARDS

kpis = [
    ("A3:C3", "A4:C5", "TOTAL REVENUE", f"=SUM({rng('L')})", currency_format),
    ("E3:G3", "E4:G5", "GROSS PROFIT", f"=SUM({rng('M')})", currency_format),
    ("I3:K3", "I4:K5", "OPERATING PROFIT", f"=SUM({rng('N')})", currency_format),
    ("A7:C7", "A8:C9", "GROSS MARGIN", "=E4/A4", percentage_format),
    ("E7:G7", "E8:G9", "OPERATING MARGIN", "=I4/A4", percentage_format),
]

for label_range, value_range, label, formula, number_format in kpis:

    summary.merge_cells(label_range)
    summary.merge_cells(value_range)

    label_cell = summary[label_range.split(":")[0]]
    value_cell = summary[value_range.split(":")[0]]

    label_cell.value = label
    value_cell.value = formula

    label_cell.font = Font(
        bold=True,
        color=WHITE,
        size=11
    )

    label_cell.fill = PatternFill(
        "solid",
        fgColor=MEDIUM_BLUE
    )

    label_cell.alignment = Alignment(
        horizontal="center",
        vertical="center"
    )

    value_cell.font = Font(
        bold=True,
        color=DARK_BLUE,
        size=18
    )

    value_cell.fill = PatternFill(
        "solid",
        fgColor=LIGHT_BLUE
    )

    value_cell.alignment = Alignment(
        horizontal="center",
        vertical="center"
    )

    value_cell.number_format = number_format


for row in [3, 7]:
    summary.row_dimensions[row].height = 25

for row in [4, 5, 8, 9]:
    summary.row_dimensions[row].height = 24


# ============================================================
# PRODUCT, REGION AND MONTHLY ANALYSIS
# ============================================================

for title, column, group_column in [
    ("Products", "B", "product"),
    ("Regions", "D", "region"),
    ("Monthly", "A", "date"),
]:

    sheet = wb.create_sheet(title)

    sheet.append([
        group_column,
        "revenue",
        "gross_profit",
        "operating_profit",
        "operating_margin"
    ])

    values = sorted(clean[group_column].dropna().unique())

    for i, value in enumerate(values, 2):

        sheet.cell(i, 1, value)

        for output_col, source_col in zip(
            ["B", "C", "D"],
            ["L", "M", "N"]
        ):

            sheet[f"{output_col}{i}"] = (
                f"=SUMIFS({rng(source_col)},"
                f"{rng(column)},A{i})"
            )

        sheet[f"E{i}"] = f"=IFERROR(D{i}/B{i},0)"

        sheet[f"E{i}"].number_format = percentage_format

    sheet.freeze_panes = "A2"
    sheet.auto_filter.ref = sheet.dimensions


# ============================================================
# CHART 1: MONTHLY REVENUE AND OPERATING PROFIT
# ============================================================

monthly = wb["Monthly"]

revenue_chart = LineChart()

revenue_chart.title = "Monthly Revenue and Operating Profit"
revenue_chart.style = 13

revenue_chart.y_axis.title = "Revenue (₹)"
revenue_chart.x_axis.title = "Month"

revenue_chart.height = 9
revenue_chart.width = 17

revenue_data = Reference(
    monthly,
    min_col=2,
    min_row=1,
    max_row=monthly.max_row
)

revenue_chart.add_data(
    revenue_data,
    titles_from_data=True
)

categories = Reference(
    monthly,
    min_col=1,
    min_row=2,
    max_row=monthly.max_row
)

revenue_chart.set_categories(categories)

profit_chart = LineChart()

profit_data = Reference(
    monthly,
    min_col=4,
    min_row=1,
    max_row=monthly.max_row
)

profit_chart.add_data(
    profit_data,
    titles_from_data=True
)

profit_chart.set_categories(categories)

profit_chart.y_axis.axId = 200
profit_chart.y_axis.title = "Operating Profit (₹)"
profit_chart.y_axis.crosses = "max"

revenue_chart += profit_chart

summary.add_chart(revenue_chart, "A11")


# ============================================================
# CHART 2: REVENUE BY PRODUCT
# ============================================================

products = wb["Products"]

product_chart = BarChart()

product_chart.type = "bar"
product_chart.style = 10

product_chart.title = "Revenue by Product"
product_chart.x_axis.title = "Revenue (₹)"
product_chart.y_axis.title = "Product"

product_chart.height = 9
product_chart.width = 16

product_data = Reference(
    products,
    min_col=2,
    min_row=1,
    max_row=products.max_row
)

product_categories = Reference(
    products,
    min_col=1,
    min_row=2,
    max_row=products.max_row
)

product_chart.add_data(
    product_data,
    titles_from_data=True
)

product_chart.set_categories(product_categories)

summary.add_chart(product_chart, "G11")


# ============================================================
# CHART 3: REGIONAL REVENUE DISTRIBUTION
# ============================================================

regions = wb["Regions"]

region_chart = DoughnutChart()

region_chart.title = "Revenue Distribution by Region"
region_chart.style = 10

region_chart.height = 9
region_chart.width = 16

region_data = Reference(
    regions,
    min_col=2,
    min_row=1,
    max_row=regions.max_row
)

region_categories = Reference(
    regions,
    min_col=1,
    min_row=2,
    max_row=regions.max_row
)

region_chart.add_data(
    region_data,
    titles_from_data=True
)

region_chart.set_categories(region_categories)

region_chart.holeSize = 55

region_chart.dataLabels = DataLabelList()
region_chart.dataLabels.showPercent = True
region_chart.dataLabels.showLeaderLines = True

summary.add_chart(region_chart, "A28")


# ============================================================
# CHART 4: OPERATING MARGIN BY PRODUCT
# ============================================================

margin_chart = BarChart()

margin_chart.type = "col"
margin_chart.style = 11

margin_chart.title = "Operating Margin by Product"
margin_chart.y_axis.title = "Operating Margin"
margin_chart.x_axis.title = "Product"

margin_chart.height = 9
margin_chart.width = 16

margin_data = Reference(
    products,
    min_col=5,
    min_row=1,
    max_row=products.max_row
)

margin_categories = Reference(
    products,
    min_col=1,
    min_row=2,
    max_row=products.max_row
)

margin_chart.add_data(
    margin_data,
    titles_from_data=True
)

margin_chart.set_categories(margin_categories)

margin_chart.y_axis.numFmt = "0%"

summary.add_chart(margin_chart, "G28")


# ============================================================
# WORKSHEET FORMATTING
# ============================================================

for sheet in wb.worksheets:

    sheet.sheet_view.showGridLines = False

    if sheet.title != "Summary":
        sheet.freeze_panes = "A2"

    if sheet.title == "Summary":
        continue

    for cell in sheet[1]:

        cell.font = Font(
            bold=True,
            color=WHITE
        )

        cell.fill = PatternFill(
            "solid",
            fgColor=DARK_BLUE
        )

        cell.alignment = Alignment(
            horizontal="center",
            vertical="center"
        )

    sheet.row_dimensions[1].height = 25

    for column_cells in sheet.columns:

        column_letter = get_column_letter(
            column_cells[0].column
        )

        max_length = max(
            len(str(cell.value or ""))
            for cell in column_cells
        )

        sheet.column_dimensions[column_letter].width = min(
            max(max_length + 3, 14),
            28
        )


# ============================================================
# NUMBER FORMATTING
# ============================================================

for sheet_name in ["Products", "Regions", "Monthly"]:

    sheet = wb[sheet_name]

    for row in range(2, sheet.max_row + 1):

        for col in range(2, 5):

            sheet.cell(row, col).number_format = currency_format

        sheet.cell(row, 5).number_format = percentage_format


# Clean sheet financial formatting

for row in range(2, clean_ws.max_row + 1):

    for col in [6, 7, 8, 9, 10, 12, 13, 14]:

        clean_ws.cell(row, col).number_format = currency_format


# ============================================================
# CONDITIONAL FORMATTING
# ============================================================

for sheet_name in ["Products", "Regions"]:

    sheet = wb[sheet_name]

    sheet.conditional_formatting.add(
        f"E2:E{sheet.max_row}",
        ColorScaleRule(
            start_type="min",
            start_color="F8696B",
            mid_type="percentile",
            mid_value=50,
            mid_color="FFEB84",
            end_type="max",
            end_color="63BE7B"
        )
    )


# ============================================================
# COLUMN WIDTHS AND DASHBOARD VIEW
# ============================================================

for col in range(1, 13):

    summary.column_dimensions[
        get_column_letter(col)
    ].width = 15

summary.sheet_view.zoomScale = 85
summary.freeze_panes = "A3"


# ============================================================
# EXCEL RECALCULATION
# ============================================================

try:

    wb.calculation.fullCalcOnLoad = True
    wb.calculation.forceFullCalc = True
    wb.calculation.calcMode = "auto"

except AttributeError:
    pass


# ============================================================
# SAVE WORKBOOK
# ============================================================

output_path = output_dir / "financial_analysis.xlsx"

wb.save(output_path)

print("\nProfessional financial dashboard generated successfully.")
print("Output:", output_path)
print("Sheets:", wb.sheetnames)
print("Dashboard charts:", len(summary._charts))
print("Clean records:", len(clean))
print("Raw records:", len(raw))