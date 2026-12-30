import pandas as pd, json
from transform import ranks, period


def verify(c, w, t, mode):
    m = json.load(open("public/data/manifest.json"))
    x = pd.read_json(f"public/data/{m['asset']}-2021.json")
    x.columns = m["columns"]
    x.week = pd.to_datetime(x.week)
    y = ranks(
        pd.read_json("public/data/countries.json"),
        period(x, "2021-01-01", "2021-12-31"),
    )
    assert not w.duplicated(["code", "week"]).any()
    assert set(t.index) == set(y.index)
    if mode == "sql":
        s = (
            pd.read_csv("data/processed/sql.csv")
            .set_index("code")
            .rename(columns={"totalRank": "deathsRank"})
        )
        assert set(s.index) == set(t.index)
    for k in ["cases", "deaths", "rate", "deathsRank", "rateRank"]:
        for z in ([y, s] if mode == "sql" else [y]):
            assert (t[k] - z.loc[t.index, k]).abs().max() <= (
                0.000001 if k == "rate" else 0
            ), k
    check = t.loc[["IND", "USA", "BRA"]].copy()
    check["Python"] = "passed"
    check["SQL"] = "passed" if mode == "sql" else "pending"
    check["Web JSON"] = "passed"
    check["Power BI"] = "pending Desktop"
    check.to_csv("docs/reconciliation.csv")
