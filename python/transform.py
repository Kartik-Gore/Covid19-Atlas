import pandas as pd


def build(d, geo):
    countries = geo[geo.kind == "Country"].drop(columns="kind").copy()
    d = d[d.code.isin(countries.code)].sort_values(["code", "date"]).copy()
    assert d.groupby("code").population.nunique().max() == 1
    countries["population"] = countries.code.map(d.groupby("code").population.first())
    countries = countries[["code", "country", "continent", "numeric", "population"]]
    dates = pd.date_range(
        d.date.min() + pd.Timedelta(days=6), d.date.max(), freq="W-SUN"
    )
    d["week"] = d.date + pd.to_timedelta(6 - d.date.dt.dayofweek, unit="D")
    d["revision"] = d.new_cases.lt(0) | d.new_deaths.lt(0)
    g = d.groupby(["code", "week"])
    w = (
        g[["new_cases", "new_deaths"]]
        .sum(min_count=7)
        .rename(columns={"new_cases": "cases", "new_deaths": "deaths"})
    )
    w["revisions"] = g.revision.sum()
    w = w.reindex(
        pd.MultiIndex.from_product([countries.code, dates], names=["code", "week"])
    ).reset_index()
    w["revisions"] = w.revisions.fillna(0).astype(int)
    for src, k in [
        ("people_fully_vaccinated", "vaccinated"),
        ("hosp_patients", "hospital"),
    ]:
        obs = d.loc[d[src].notna(), ["code", "date", src]].sort_values("date")
        x = pd.merge_asof(
            w.sort_values("week"), obs, by="code", left_on="week", right_on="date"
        )
        x[k + "Age"] = (x.week - x.date).dt.days
        w = w.merge(
            x[["code", "week", src, k + "Age"]].rename(columns={src: k}),
            on=["code", "week"],
        )
    w["known"] = (w.week < "2023-08-01").astype(int)
    w["paired"] = (w.cases.notna() & w.deaths.notna()).astype(int)
    w["insideYear"] = ((w.week.dt.dayofyear >= 7)).astype(int)
    for col in w.columns[2:]:
        assert w[col].dropna().mod(1).eq(0).all(), col
        w[col] = w[col].astype("Int64")
    return countries.astype({"numeric": "Int64", "population": "Int64"}), w


def period(w, start, end):
    return w[
        (w.week >= pd.Timestamp(start) + pd.Timedelta(days=6))
        & (w.week <= pd.Timestamp(end))
    ]


def ranks(c, w, minimum=0, threshold=0.9):
    g = w.groupby("code")
    t = g[["cases", "deaths"]].sum(min_count=1)
    t["coverage"] = g.paired.mean()
    t = t.join(c.set_index("code"))
    t = t[
        (t.coverage >= threshold)
        & (t.population > 0)
        & (t.population >= minimum)
        & (t.cases > 0)
        & (g.known.min() == 1)
    ].copy()
    t["rate"] = t.deaths * 1e6 / t.population
    for k in ["deaths", "rate"]:
        t[k + "Rank"] = t[k].rank(method="dense", ascending=False).astype(int)
    t["shift"] = t.deathsRank - t.rateRank
    return t.sort_values(["shift", "country"], ascending=[False, True])


def asof(value, age, limit):
    return value if pd.notna(age) and age <= limit else None


def weighted(t):
    return t.deaths.sum() * 1e6 / t.population.sum() if t.population.sum() > 0 else None
