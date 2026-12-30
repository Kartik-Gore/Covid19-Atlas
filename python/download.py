from pathlib import Path
from datetime import datetime, timezone
import hashlib, json, requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

raw = Path("data/raw")
base = "https://catalog.ourworldindata.org/garden/covid/latest/compact/"
metrics = [
    "new_cases",
    "new_deaths",
    "people_fully_vaccinated",
    "hosp_patients",
    "population",
]


def acquire(local=None, refresh=False):
    raw.mkdir(parents=True, exist_ok=True)
    csv = Path(local) if local else raw / "compact.csv"
    meta = csv.with_suffix(".meta.json")
    if not local and (refresh or not csv.exists() or not meta.exists()):
        s = requests.Session()
        s.mount(
            "https://",
            HTTPAdapter(
                max_retries=Retry(
                    total=4,
                    backoff_factor=1,
                    status_forcelist=[429, 500, 502, 503, 504],
                )
            ),
        )
        for f in [meta, csv]:
            with s.get(base + f.name, stream=True, timeout=(15, 180)) as r:
                r.raise_for_status()
                with f.with_suffix(".part" + f.suffix).open("wb") as out:
                    for b in r.iter_content(1024 * 1024):
                        out.write(b)
        for f in [meta, csv]:
            f.with_suffix(".part" + f.suffix).replace(f)
    m = json.loads(meta.read_text("utf8"))
    fields = m["fields"]
    info = {
        k: dict(
            unit=fields[k]["unit"],
            definition=fields[k]["description_short"],
            sources=[
                dict(
                    name=o["producer"],
                    license=o.get("license"),
                    citation=o.get("attribution") or o.get("title"),
                )
                for o in fields[k]["origins"]
            ],
        )
        for k in metrics
    }
    with open(csv, "rb") as f:
        digest = hashlib.file_digest(f, "sha256").hexdigest()
    return csv, dict(
        url=base + "compact.csv" if not local else "local override",
        metadata=base + "compact.meta.json" if not local else "local override",
        retrievalUTC=datetime.fromtimestamp(
            csv.stat().st_mtime, timezone.utc
        ).isoformat(),
        sha256=digest,
        version=m["dataset"]["source_checksum"],
        fields=info,
    )
