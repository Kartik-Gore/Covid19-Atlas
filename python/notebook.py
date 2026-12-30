import nbformat as nb, sys, os
from nbclient import NotebookClient
from pathlib import Path


def execute():
    doc = nb.v4.new_notebook()
    doc.cells = [
        nb.v4.new_markdown_cell(
            "# COVID-19 Atlas · Kartik Gore\n[Full profile](../docs/profile.csv) · [Source definitions](../docs/manifest.json) · [Reconciliation](../docs/reconciliation.csv)"
        ),
        nb.v4.new_code_cell("""import pandas as pd
import matplotlib.pyplot as plt
from IPython.display import Image,display
t=pd.read_csv('docs/rankings.csv')
print(len(t),'eligible countries')
print(t.loc[t['shift'].abs().nlargest(5).index,['country','deathsRank','rateRank','shift']])
display(Image('docs/coverage.png'))"""),
        nb.v4.new_code_cell(
            """fig,ax=plt.subplots(figsize=(8,4))
s=pd.concat([t.tail(5),t.head(5)]).sort_values('shift')
ax.barh(s.country,s['shift'],color=['#007d74' if x>0 else '#c48728' for x in s['shift']])
ax.set_xlabel('Total rank minus per-million rank, complete weeks of 2021')
fig.tight_layout()
fig.savefig('docs/shifts.png')
display(Image('docs/shifts.png'))
print('Largest upward move:',t.iloc[0].country,'with population',t.iloc[0].population)
print('Hospital missing share in 2021:',pd.read_csv('docs/missingness.csv').set_index('date').loc[2021,'hosp_patients'])"""
        ),
        nb.v4.new_markdown_cell(
            "Small populations amplify each reported death. Hospital reporting is much sparser than death reporting. The heatmap measures populated rows, including aggregates. It cannot establish surveillance quality. See [sensitivity results](../sql/results/15.csv) for a population floor."
        ),
    ]
    os.environ["JUPYTER_RUNTIME_DIR"] = str(Path("data/interim").resolve())
    os.environ["IPYTHONDIR"] = str(Path("data/interim/ipython").resolve())
    os.environ["MPLBACKEND"] = "Agg"
    client = NotebookClient(doc, timeout=100, kernel_name="python3")
    client.create_kernel_manager()
    client.km.kernel_spec.argv[0] = sys.executable
    client.execute()
    nb.write(doc, "notebooks/EDA.ipynb")
