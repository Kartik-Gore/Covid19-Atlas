import argparse, os, json
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", str(Path("data/interim/mpl").resolve()))
from download import acquire
from clean import clean
from profile_data import profile
from transform import build, ranks, period


def main():
    a = argparse.ArgumentParser()
    a.add_argument("mode", choices=["offline", "sql", "profile"])
    a.add_argument("--csv")
    a.add_argument("--refresh", action="store_true")
    args = a.parse_args()
    for p in [
        "data/interim",
        "data/processed",
        "public/data",
        "public/downloads",
        "docs",
        "excel",
        "notebooks",
    ]:
        Path(p).mkdir(exist_ok=True, parents=True)
    path, m = acquire(args.csv, args.refresh)
    raw, d, geo, errors, audit = clean(path)
    profile(d)
    c, w = build(d, geo)
    m.update(audit)
    for df, name in [(c, "Country"), (w, "Weekly")]:
        df.to_csv(f"data/processed/{name}.csv", index=False, float_format="%.0f")
    Path("docs/manifest.json").write_text(json.dumps(m, indent=2), encoding="utf8")
    t = ranks(c, period(w, "2021-01-01", "2021-12-31"))
    t.to_csv("docs/rankings.csv")
    print(
        audit,
        len(t),
        t.iloc[[0, -1]].to_string(),
        t.loc[["IND", "USA", "BRA"]].to_string(),
    )
    if args.mode == "profile":
        return
    from build_excel import workbook
    from export_web import export
    from validate import verify

    workbook(raw, d, geo, errors, m)
    if args.mode == "sql":
        from load_sql import load

        w = load(c, w, m)
    export(c, w, geo, m, args.mode)
    verify(c, w, t, args.mode)
    from notebook import execute

    execute()
    # Recreate the report snapshot after a successful pipeline run.
    import runpy

    runpy.run_path("python/powerbi.py")
    from package_assets import package

    package()


if __name__ == "__main__":
    main()
