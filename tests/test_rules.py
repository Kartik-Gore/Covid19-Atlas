"""Synthetic unit inputs only. No fixtures are exported."""

import sys, json
from pathlib import Path

sys.path.insert(0, "python")
import pandas as pd
from clean import split, kind
from transform import period, ranks, weighted, asof, build
from openpyxl import load_workbook


def test_duplicates():
    d = pd.DataFrame(
        dict(country=["A", "A", "B", "B", "B"], date=[1] * 5, record=[3, 3, 4, 4, 5])
    )
    e, c = split(d)
    assert list(e) == [False, True, False, False, False] and c.sum() == 3


def test_entities():
    assert kind("OWID_WRL", "World", None) == "World"
    assert kind("GUM", "Guam", "Oceania") == "Territory"
    assert kind("IND", "India", "Asia") == "Country"
    assert kind("ZZZ", "Unknown", "Europe") == "Unmapped"


def test_week_boundary():
    x = pd.DataFrame({"week": pd.date_range("2021-01-01", "2021-12-31", freq="W-SUN")})
    t = period(x, "2021-01-01", "2021-12-31")
    assert len(t) == 51 and t.week.min().day == 10 and t.week.max().day == 26


def test_stale():
    assert (
        asof(5, 28, 28) == 5
        and asof(5, 29, 28) is None
        and asof(0, 6, 6) == 0
        and asof(7, 7, 6) is None
    )


def test_revisions_and_gaps():
    d = pd.DataFrame(
        dict(
            date=pd.date_range("2021-01-04", periods=14),
            code="IND",
            new_cases=1,
            new_deaths=[-1] + [1] * 12 + [None],
            population=100,
            people_fully_vaccinated=7,
            hosp_patients=8,
        )
    )
    g = pd.DataFrame(
        [["IND", "India", "Asia", 356, "Country"]],
        columns="code country continent numeric kind".split(),
    )
    _, w = build(d, g)
    assert (
        w.deaths.iloc[0] == 5
        and w.revisions.sum() == 1
        and pd.isna(w.deaths.iloc[1])
        and w.paired.sum() == 1
    )


def test_universe():
    c = pd.DataFrame(
        dict(
            code=list("ABCDEF"),
            country=list("ABCDEF"),
            population=[100, 200, 0, 100, 500, 300],
        )
    )
    w = pd.DataFrame(
        dict(
            code=list("ABCDEF"),
            deaths=[2, 2, 5, 7, 3, 0],
            cases=10,
            known=[1, 1, 1, 0, 1, 1],
            paired=[1, 1, 1, 1, 0, 1],
        )
    )
    t = ranks(c, w)
    assert (
        set(t.index) == set("ABF")
        and t.loc["F", "deathsRank"] == 2
        and t.loc["B", "shift"] == -1
    )
    assert weighted(t) == 4e6 / 600 and weighted(t.iloc[:0]) is None


def test_report_bindings():
    m = json.load(open("powerbi/Atlas.SemanticModel/model.bim", encoding="utf8"))[
        "model"
    ]
    fields = {
        t["name"]: {x["name"] for x in t["columns"] + t.get("measures", [])}
        for t in m["tables"]
    }
    files = list(Path("powerbi").rglob("visual.json"))
    assert len(files) >= 25 and len(m["relationships"]) == 2
    for path in files:
        for role in (
            json.loads(path.read_text("utf8"))["visual"]
            .get("query", {"queryState": {}})["queryState"]
            .values()
        ):
            for p in role["projections"]:
                a = next(iter(p["field"].values()))
                assert a["Property"] in fields[a["Expression"]["SourceRef"]["Entity"]]


def test_workbook():
    b = load_workbook("excel/COVID_Data_Audit.xlsx")
    assert len(b.sheetnames) == 8
    assert b["Reconciliation"].max_row == 7
    assert all(s.freeze_panes and s.auto_filter.ref for s in b)
    a = pd.read_csv("excel/sample.csv")
    for code, year, value, *_ in list(b["Reconciliation"].values)[1:]:
        assert (
            a[(a.code == code) & a.date.str.startswith(str(year))].new_deaths.sum()
            == value
        )


def test_export_check():
    x = pd.read_csv("docs/reconciliation.csv")
    assert set(x.code) == {"IND", "USA", "BRA"} and (x["Web JSON"] == "passed").all()
