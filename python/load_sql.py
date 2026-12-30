from pathlib import Path
import pyodbc, os, re, pandas as pd


def batches(name):
    return re.split(
        r"(?im)^GO\s*$", Path("sql/" + name + ".sql").read_text("utf8").strip()
    )


def frame(cur):
    return pd.DataFrame.from_records(
        [tuple(x) for x in cur.fetchall()], columns=[x[0] for x in cur.description]
    )


def load(c, w, m):
    server = os.getenv("ATLAS_SERVER", r".\SQLEXPRESS")
    db = pyodbc.connect(
        "DRIVER={ODBC Driver 18 for SQL Server};SERVER="
        + server
        + ";DATABASE=master;Trusted_Connection=yes;TrustServerCertificate=yes;LongAsMax=yes",
        autocommit=True,
        timeout=10,
    )
    cur = db.cursor()
    if cur.execute("select db_id('COVIDAtlas')").fetchval() is not None:
        if not cur.execute("select object_id('COVIDAtlas.atlas.Runs')").fetchval():
            raise RuntimeError("Existing unrelated database")
    for q in batches("01_database"):
        if q.strip():
            cur.execute(q)
    facts = w.assign(week=w.week.dt.strftime("%Y-%m-%d")).to_json(orient="records")
    cur.execute(
        batches("02_load")[0],
        c.to_json(orient="records"),
        facts,
        m["raw"],
        m["clean"],
        m["rejected"],
        m["sha256"],
    )
    Path("sql/results").mkdir(exist_ok=True)
    for i, q in enumerate(batches("03_analysis"), 1):
        out = frame(cur.execute(q))
        out.head(5).to_csv(f"sql/results/{i:02}.csv", index=False)
        print(i, out.iloc[0].tolist())
    check = frame(
        cur.execute(
            "SELECT code,cases,deaths,rate,totalRank,rateRank FROM atlas.Ranked WHERE yr=2021 ORDER BY code"
        )
    )
    check.to_csv("data/processed/sql.csv", index=False)
    x = frame(cur.execute("SELECT * FROM atlas.Weekly ORDER BY code,[week]"))
    db.close()
    x.week = pd.to_datetime(x.week)
    x = x.astype(w.dtypes.to_dict())
    pd.testing.assert_frame_equal(
        x, w.sort_values(["code", "week"]).reset_index(drop=True), check_dtype=False
    )
    return x
