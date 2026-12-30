import pandas as pd
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.formatting.rule import CellIsRule
from openpyxl.utils import get_column_letter


def workbook(raw, d, geo, errors, m):
    b = Workbook()
    b.remove(b.active)

    def sheet(name, headers, rows):
        s = b.create_sheet(name)
        s.append(headers)
        for row in rows:
            s.append([None if pd.isna(x) else x for x in row])
        s.freeze_panes = "B2"
        s.auto_filter.ref = s.dimensions
        s.sheet_view.showGridLines = False
        s.sheet_properties.pageSetUpPr.fitToPage = True
        s.sheet_properties.tabColor = "007A75"
        for j, col in enumerate(s.columns, 1):
            s.column_dimensions[get_column_letter(j)].width = min(
                46,
                max(
                    16,
                    max(len(str(x.value)) if x.data_type != "f" else 18 for x in col)
                    + 3,
                ),
            )
            for x in col:
                head = x.row == 1
                x.font = Font(
                    name="Calibri",
                    size=11,
                    bold=head,
                    color=(
                        "FFFFFF"
                        if head
                        else ("10635F" if x.data_type == "f" else "173354")
                    ),
                )
                x.fill = PatternFill(
                    "solid",
                    fgColor=(
                        "142F48" if head else ("EDF6F4" if x.row % 2 == 0 else "FBFAF5")
                    ),
                )
                x.alignment = Alignment(vertical="center")
                if head:
                    s.row_dimensions[1].height = 28
        return s

    codes = ["IND", "BRA", "USA", "ZAF", "FRA", "AUS"]
    selected = d[d.code.isin(codes)]
    sample = selected.groupby(["code", selected.date.dt.year]).head(8)
    gaps = selected[selected.hosp_patients.isna()].groupby("code").tail(2)
    sample = (
        pd.concat([sample, gaps, d[d.row_id.isin(errors.row_id)].head(60)])
        .drop_duplicates("row_id")
        .sort_values(["code", "date"])
    )
    cols = [
        "row_id",
        "country",
        "date",
        "code",
        "new_cases",
        "new_deaths",
        "hosp_patients",
    ]
    src = raw.loc[sample.index, cols]
    src.to_csv("excel/sample.csv", index=False)
    read = sheet(
        "Read_Me",
        ["COVID-19 Atlas", "Audit notes · Kartik Gore"],
        [
            ["Source rows", len(raw)],
            ["Accepted records", len(d)],
            ["Sample rows", len(src)],
            [
                "Selection",
                "First 8 rows per year in six countries, last two hospital gaps per country and up to 60 retained flagged rows.",
            ],
            ["Country codes", ", ".join(codes)],
            [
                "Row ID",
                "CSV line number with header on line 1. Stable within this snapshot.",
            ],
            [
                "Check",
                "Compare Clean_Sample with Raw_Sample. Blank counts are missing. Gap flags are not parsing errors.",
            ],
            [
                "Reconciliation",
                "Sample totals only. Excel recalculates on open. Python processes the full snapshot.",
            ],
            [
                "Summary",
                "Formula summary. For a native pivot, select Clean_Sample, Insert > PivotTable > New worksheet.",
            ],
            [
                "Pivot fields",
                "Rows = Country, Columns = Year, Values = Sum of Deaths. Filter Status to Observed.",
            ],
            ["Source", m["url"]],
            [
                "Attribution",
                "WHO and Our World in Data · CC BY 4.0 · see docs/manifest.json",
            ],
            ["Retrieved UTC", m["retrievalUTC"]],
        ],
    )
    read.column_dimensions["B"].width = 115
    for row in read.iter_rows(min_row=2):
        row[1].alignment = Alignment(wrap_text=True, vertical="center")
        read.row_dimensions[row[1].row].height = 34
    sheet("Raw_Sample", cols, src.itertuples(index=False, name=None))
    n = len(src) + 1
    rows = []
    for i in range(2, n + 1):
        r = f"Raw_Sample!"
        rows.append(
            [
                f"={r}A{i}",
                f"=TRIM(CLEAN({r}B{i}))",
                f'=IFERROR(DATE(LEFT({r}C{i},4),MID({r}C{i},6,2),RIGHT({r}C{i},2)),"Check date")',
                f'=IFERROR(INDEX(Country_Map!B:B,MATCH(B{i},Country_Map!A:A,0)),"Unmapped")',
                *[
                    f'=IF({r}{j}{i}="","",IFERROR(VALUE({r}{j}{i}),"Check number"))'
                    for j in "EFG"
                ],
                f"=COUNTIFS(B$2:B${n},B{i},C$2:C${n},C{i})>1",
                f'=IF(ISNUMBER(F{i}),"Observed","Gap")',
                f"=YEAR(C{i})",
                f'=IF(ISNUMBER(G{i}),"Observed","Gap")',
            ]
        )
    s = sheet(
        "Clean_Sample",
        [
            "ID",
            "Country",
            "Date",
            "Code",
            "Cases",
            "Deaths",
            "Hospital",
            "Duplicate",
            "Status",
            "Year",
            "Hospital status",
        ],
        rows,
    )
    for x in s["C"][1:]:
        x.number_format = "yyyy-mm-dd"
    amber = PatternFill("solid", fgColor="FFE4AF")
    for k in "IK":
        s.conditional_formatting.add(
            f"{k}2:{k}{n}", CellIsRule(operator="equal", formula=['"Gap"'], fill=amber)
        )
    sheet("Country_Map", list(geo), geo.itertuples(index=False, name=None))
    sheet(
        "Exceptions",
        ["Row ID", "Reason"],
        list(errors[["row_id", "reason"]].head(500).itertuples(index=False, name=None))
        + [
            (int(i), "Missing hospital snapshot · sample")
            for i in sample[sample.hosp_patients.isna()].row_id
        ],
    )
    g = d.groupby(["country", d.date.dt.year])
    cov = (
        g[["new_cases", "new_deaths", "people_fully_vaccinated", "hosp_patients"]]
        .count()
        .div(g.size(), axis=0)
        .reset_index()
    )
    s = sheet(
        "Coverage",
        ["Entity", "Year", "Cases %", "Deaths %", "Protocol %", "Hospital %"],
        cov.itertuples(index=False, name=None),
    )
    for row in s.iter_rows(min_row=2, min_col=3):
        for x in row:
            x.number_format = "0.0%"
    pivot = []
    rec = []
    for (code, year), z in sample.groupby(["code", sample.date.dt.year]):
        i = len(pivot) + 2
        criteria = f'Clean_Sample!D$2:D${n},A{i},Clean_Sample!J$2:J${n},B{i},Clean_Sample!I$2:I${n},"Observed"'
        pivot.append(
            [
                code,
                year,
                f"=COUNTIFS({criteria})",
                f'=IF(C{i}=0,"Missing",SUMIFS(Clean_Sample!F$2:F${n},{criteria}))',
            ]
        )
        if year == 2021:
            j = len(rec) + 2
            rec.append(
                [
                    code,
                    year,
                    int(z.new_deaths.sum()),
                    f"=Pivot_Summary!D{i}",
                    f'=IFERROR(D{j}-C{j},"Check input")',
                ]
            )
    sheet(
        "Pivot_Summary",
        ["Code", "Year", "Death observations", "Deaths · formula"],
        pivot,
    )
    s = sheet(
        "Reconciliation",
        ["Code", "Year", "Python deaths", "Excel deaths", "Difference"],
        rec,
    )
    s.conditional_formatting.add(
        "E2:E7", CellIsRule(operator="notEqual", formula=["0"], fill=amber)
    )
    path = "excel/COVID_Data_Audit.xlsx"
    b.save(path)
    check = load_workbook(path)
    assert (
        len(check.sheetnames) == 8
        and check["Raw_Sample"].max_row == n
        and check["Clean_Sample"]["C2"].data_type == "f"
    )
    check.close()
