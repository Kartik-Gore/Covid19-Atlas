import pandas as pd, pycountry
from download import metrics

territories = set(
    "ASM AIA ABW BMU BES VGB CYM COK CUW FLK FRO GUF PYF GIB GRL GLP GUM GGY HKG IMN JEY MAC MTQ MYT MSR NCL NIU MNP PCN PRI REU BLM SHN MAF SPM SXM TKL TCA VIR WLF ESH".split()
)


def kind(code, name, region):
    if name == "World":
        return "World"
    if pd.isna(region):
        if name in [
            "England",
            "England and Wales",
            "Northern Ireland",
            "Scotland",
            "Wales",
        ]:
            return "Subnational"
        if name in [
            "Africa",
            "Asia",
            "Europe",
            "North America",
            "South America",
            "Oceania",
        ]:
            return "Region"
        if name.startswith(
            (
                "World excl.",
                "Asia excl.",
                "European Union",
                "Summer Olympics",
                "Winter Olympics",
            )
        ) or name.endswith("income countries"):
            return "Aggregate"
        return "Unmapped"
    if code in territories:
        return "Territory"
    if code in ("OWID_KOS", "OWID_TRS"):
        return "Other area"
    return (
        "Country"
        if isinstance(code, str) and pycountry.countries.get(alpha_3=code)
        else "Unmapped"
    )


def split(d):
    exact = d.duplicated("record")
    conflict = d.loc[~exact].duplicated(["country", "date"], False)
    keys = d.loc[conflict.index[conflict], ["country", "date"]]
    flags = pd.MultiIndex.from_frame(d[["country", "date"]]).isin(
        pd.MultiIndex.from_frame(keys)
    )
    return exact & ~flags, flags


def clean(path):
    # Compare complete source records, including unused fields.
    raw = pd.read_csv(path, dtype=str, keep_default_na=False, na_values=[""])
    # Full-column equality, including unused fields. Identical rows share a group.
    rec = pd.Series(raw.index, index=raw.index)
    repeated = raw.duplicated(["country", "date"], keep=False)
    if repeated.any():
        rec.loc[repeated] = (
            len(raw)
            + raw.loc[repeated].groupby(list(raw), dropna=False, sort=False).ngroup()
        )
    cols = ["country", "date", "continent", "code", *metrics]
    d = raw[cols].copy()
    profile = pd.DataFrame(
        {
            "missing": raw.isna().sum(),
            "distinct": raw.nunique(),
            "non_null": raw.count(),
        }
    )
    profile.to_csv("docs/profile.csv")
    del raw
    d["row_id"] = d.index + 2
    d["record"] = rec
    before = d.drop(columns="record").copy()
    d.country = d.country.str.strip()
    d.date = pd.to_datetime(d.date, format="%Y-%m-%d", errors="coerce")
    log = []

    def flag(mask, label):
        log.append(before.loc[mask].assign(reason=label))

    for k in metrics:
        d[k] = pd.to_numeric(d[k], errors="coerce")
        flag(before[k].notna() & d[k].isna(), "invalid " + k)
        if k.startswith("new_"):
            flag(d[k] < 0, "revision " + k)
    exact, conflict = split(d)
    flag(exact, "exact duplicate")
    flag(conflict, "conflicting key")
    flag(d.date.isna(), "invalid date")
    geo = d[["country", "code", "continent"]].drop_duplicates().copy()
    geo["kind"] = [kind(c, n, r) for n, c, r in geo.itertuples(index=False, name=None)]
    geo["numeric"] = [
        (
            int(x.numeric)
            if isinstance(c, str) and (x := pycountry.countries.get(alpha_3=c))
            else None
        )
        for c in geo.code
    ]
    geo.to_csv("docs/geographies.csv", index=False)
    unmapped = ~d.country.isin(geo[geo.kind != "Unmapped"].country)
    flag(unmapped, "unmapped")
    valid = d[~(exact | conflict | unmapped | d.date.isna())].drop(columns="record")
    errors = pd.concat(log)
    errors.to_csv("data/interim/exceptions.csv", index=False)
    counts = dict(
        raw=len(d),
        clean=len(valid),
        rejected=len(d) - len(valid),
        exact=int(exact.sum()),
        conflicts=int(conflict.sum()),
        unmapped=int(unmapped.sum()),
        exceptions=len(errors),
        start=str(d.date.min().date()),
        end=str(d.date.max().date()),
    )
    return before, valid, geo, errors, counts
