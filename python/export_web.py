import json, shutil
from datetime import datetime, timezone
from pathlib import Path


def export(c, w, geo, m, mode):
    out = Path("public/data")
    w = w.sort_values(["code", "week"])
    version = m["sha256"][:12]
    m.update(
        build=datetime.now(timezone.utc).date().isoformat(),
        path=mode,
        asset=version,
        years=sorted(map(int, w.week.dt.year.unique())),
        columns=list(w),
    )
    for year, x in w.groupby(w.week.dt.year):
        x.assign(week=x.week.dt.strftime("%Y-%m-%d")).to_json(
            out / f"{version}-{year}.json", orient="values"
        )
    c.to_json(out / "countries.json", orient="records")
    geo[geo.kind != "Country"][["country", "kind"]].to_json(
        out / "excluded.json", orient="records"
    )
    (out / "manifest.json").write_text(json.dumps(m, indent=2), encoding="utf8")
    shutil.copy("docs/rankings.csv", "public/downloads/rankings.csv")
    shutil.copy("excel/COVID_Data_Audit.xlsx", "public/downloads/audit.xlsx")
