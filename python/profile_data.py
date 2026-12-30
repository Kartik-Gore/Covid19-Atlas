from download import metrics
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


def profile(d):
    g = d.groupby(d.date.dt.year)
    miss = 1 - g[metrics].count().div(g.size(), axis=0)
    miss.to_csv("docs/missingness.csv")
    f, ax = plt.subplots(figsize=(9, 4))
    im = ax.imshow(1 - miss.T, vmin=0, vmax=1, cmap="BuGn", aspect="auto")
    ax.set_xticks(range(len(miss)), miss.index)
    ax.set_yticks(range(len(metrics)), metrics)
    ax.set_title("Share of source rows populated · all entities")
    f.colorbar(im)
    f.tight_layout()
    f.savefig("docs/coverage.png", dpi=145)
    plt.close(f)
    out = []
    for k in metrics:
        x = (
            d.loc[d[k].notna(), ["country", "date"]]
            .sort_values(["country", "date"])
            .copy()
        )
        x["gap"] = x.groupby("country").date.diff().dt.days
        y = x.groupby("country").agg(
            first=("date", "min"),
            latest=("date", "max"),
            observations=("date", "size"),
            median_gap=("gap", "median"),
        )
        y["indicator"] = k
        out.append(y)
    import pandas as pd

    pd.concat(out).to_csv("docs/grain.csv")
