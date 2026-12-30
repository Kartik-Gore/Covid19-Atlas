from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import shutil


def package():
    for folder in ["powerbi", "python", "sql"]:
        files = sorted(Path(folder).rglob("*"))
        if folder == "python":
            files += [
                Path("requirements.txt"),
                Path("excel/Import.pq"),
                Path("docs/case-study.md"),
                *Path("sql").glob("*.sql"),
            ]
        with ZipFile("public/downloads/" + folder + ".zip", "w", ZIP_DEFLATED) as z:
            for p in files:
                if (
                    p.is_file()
                    and ".pbi" not in p.parts
                    and p.suffix
                    in {
                        ".py",
                        ".txt",
                        ".sql",
                        ".csv",
                        ".md",
                        ".pq",
                        ".pbip",
                        ".pbir",
                        ".pbism",
                        ".json",
                        ".bim",
                        ".dax",
                    }
                ):
                    z.write(p)
    shutil.copy("docs/case-study.md", "public/downloads/case-study.md")


if __name__ == "__main__":
    package()
