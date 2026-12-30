"""Generate editable enhanced PBIR pages and a TMSL import model."""

from pathlib import Path
import json, uuid, gzip, base64

root = Path("powerbi")
report = root / "Atlas.Report"
model = root / "Atlas.SemanticModel"


def save(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False), encoding="utf8")


def key(s):
    return uuid.uuid5(uuid.NAMESPACE_URL, s).hex[:20]


save(
    root / "Atlas.pbip",
    dict(
        version="1.0",
        artifacts=[{"report": {"path": "Atlas.Report"}}],
        settings={"enableAutoRecovery": True},
    ),
)
save(
    report / "definition.pbir",
    dict(
        version="4.0", datasetReference={"byPath": {"path": "../Atlas.SemanticModel"}}
    ),
)
save(model / "definition.pbism", dict(version="1.0", settings={}))
parameters = {
    "ServerName": r".\SQLEXPRESS",
    "DatabaseName": "COVIDAtlas",
    "FolderPath": "C:\\Atlas\\data\\processed",
    "SourceMode": "Snapshot",
}
expressions = [
    dict(
        name=k,
        kind="m",
        expression=f'"{v}" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]',
    )
    for k, v in parameters.items()
]
tables = []


def table(name, fields, query):
    columns = []
    for k in fields.split():
        typ = (
            "string"
            if k in ["country", "code", "continent", "kind"]
            else "dateTime" if k == "week" else "int64"
        )
        col = dict(name=k, dataType=typ, sourceColumn=k, summarizeBy="none")
        if k == "country":
            col["dataCategory"] = "Country"
        if k == "week":
            col["formatString"] = "yyyy-MM-dd"
        columns.append(col)
    tables.append(
        dict(
            name=name,
            columns=columns,
            partitions=[
                dict(
                    name=name,
                    mode="import",
                    source=dict(type="m", expression=query.splitlines()),
                )
            ],
        )
    )


def source(name, sql, fields):
    blob = base64.b64encode(
        gzip.compress(Path("data/processed/" + name + ".csv").read_bytes(), mtime=0)
    ).decode()
    chunks = ",".join(
        '"' + blob[i : i + 20000] + '"' for i in range(0, len(blob), 20000)
    )
    types = ", ".join(
        '{"'
        + k
        + '", '
        + (
            "type text"
            if k in ["code", "country", "continent"]
            else "type date" if k == "week" else "Int64.Type"
        )
        + "}"
        for k in fields.split()
    )
    return f"""let
 Embedded = Binary.Decompress(Binary.FromText(Text.Combine({{{chunks}}}),BinaryEncoding.Base64),Compression.GZip),
 Data = if SourceMode = "SQL" then Sql.Database(ServerName,DatabaseName){{[Schema="atlas",Item="{sql}"]}}[Data] else Table.PromoteHeaders(Csv.Document(if SourceMode="Snapshot" then Embedded else File.Contents(FolderPath & "\\{name}.csv"),[Delimiter=",",Encoding=65001])),
 Typed = Table.TransformColumnTypes(Data,{{{types}}},"en-US")
in Typed"""


cf = "code country continent numeric population"
wf = "code week cases deaths revisions vaccinated vaccinatedAge hospital hospitalAge known paired insideYear"
table("Country", cf, source("Country", "DimCountry", cf))
table("Weekly", wf, source("Weekly", "Weekly", wf))
table(
    "Calendar",
    "week Year",
    'let W=Table.Distinct(Table.SelectColumns(Table.SelectRows(Weekly, each [insideYear]=1),{"week"})) in Table.AddColumn(W,"Year",each Date.Year([week]),Int64.Type)',
)
table("Highlight", "country", 'Table.SelectColumns(Country,{"country"})')
table(
    "Peers",
    "code country",
    'Table.SelectColumns(Table.SelectRows(Country, each [code]<>"IND"),{"code","country"})',
)
table("Period", "Year", 'Table.Distinct(Table.SelectColumns(Calendar,{"Year"}))')
table(
    "Excluded",
    "country kind",
    'let Source = #table({"country","kind"},{'
    + ",".join(
        '{"' + x["country"] + '","' + x["kind"] + '"}'
        for x in json.load(open("public/data/excluded.json"))
    )
    + "}) in Source",
)
relationships = [
    dict(
        name=str(uuid.uuid5(uuid.NAMESPACE_DNS, k)),
        fromTable="Weekly",
        fromColumn=k,
        toTable=t,
        toColumn=k,
    )
    for k, t in [("code", "Country"), ("week", "Calendar")]
]
measures = {}


def add(n, d, fmt="#,0"):
    measures[n] = dict(name=n, expression=d)
    if fmt:
        measures[n]["formatString"] = fmt


add("Selected year", "SELECTEDVALUE(Period[Year],2021)", "0")


def annual(exp):
    return (
        "VAR Y = [Selected year] RETURN CALCULATE("
        + exp
        + ", KEEPFILTERS('Calendar'[Year]=Y))"
    )


add("Total reports", annual("SUM(Weekly[deaths])"))
add("Case reports", annual("SUM(Weekly[cases])"))
add("Intervals", annual("COUNTROWS(Weekly)"))
add("Observed", annual("SUM(Weekly[paired])"))
add("Missing weeks", "[Intervals]-[Observed]")
add("Coverage", "DIVIDE([Observed],[Intervals])", "0.0%")
add("Negative days", annual("SUM(Weekly[revisions])"))
add("Cadence", annual("MIN(Weekly[known])"))
add(
    "Qualified",
    "INT([Coverage]>=0.9 && [Cadence]=1 && [Case reports]>0 && MAX(Country[population])>0)",
)
add("Eligible", "CALCULATE([Qualified],REMOVEFILTERS('Calendar'))")
add("Country count", "SUMX(VALUES(Country[code]),[Eligible])")
for n, e in [
    ("Period deaths", "[Total reports]"),
    ("Period cases", "[Case reports]"),
    ("Reference population", "CALCULATE(MAX(Country[population]))"),
]:
    add(n, f"SUMX(FILTER(VALUES(Country[code]),[Eligible]=1),{e})")
add(
    "Deaths per million",
    "DIVIDE([Period deaths]*1000000,[Reference population])",
    "#,0.00",
)
for name, m in [("Total rank", "Period deaths"), ("Rate rank", "Deaths per million")]:
    add(
        name,
        f"IF(HASONEVALUE(Country[code]) && [Eligible]=1,RANKX(FILTER(ALLSELECTED(Country),[Eligible]=1),[{m}],,DESC,Dense))",
    )
add("Rank shift", "[Total rank]-[Rate rank]", "+0;-0;0")
add(
    "Highlight mark",
    'IF(SELECTEDVALUE(Country[country])=SELECTEDVALUE(Highlight[country],"India"),"●","")',
    None,
)
add(
    "Previous deaths",
    "VAR Y=[Selected year]-1 RETURN CALCULATE([Period deaths],REMOVEFILTERS(Period),Period[Year]=Y)",
)
add(
    "Annual change",
    "IF([Previous deaths]>0 && [Country count]>0,DIVIDE([Period deaths]-[Previous deaths],[Previous deaths]))",
    "0.0%",
)
add("Cutoff", annual("MAX('Calendar'[week])"), "yyyy-MM-dd")
for k, label, limit in [("vaccinated", "Vaccine", 28), ("hospital", "Hospital", 6)]:
    add(
        label + " age",
        f"VAR D=[Cutoff] RETURN IF(HASONEVALUE(Country[code]),CALCULATE(MAX(Weekly[{k}Age]),Weekly[week]=D))",
    )
    add(
        label + " date",
        f"IF(NOT ISBLANK([{label} age]),[Cutoff]-[{label} age])",
        "yyyy-MM-dd",
    )
    add(
        label + " stale",
        f'IF(ISBLANK([{label} age]),"Missing",IF([{label} age]>{limit},"Stale","Current"))',
        None,
    )
    add(
        label + " snapshot",
        f'VAR D=[Cutoff] RETURN IF([{label} stale]="Current",CALCULATE(MAX(Weekly[{k}]),Weekly[week]=D))',
    )
add("Protocol coverage", "DIVIDE([Vaccine snapshot],MAX(Country[population]))", "0.0%")
add(
    "Report title",
    '"COVID-19 Atlas   /   " & FORMAT([Selected year],"0") & "   •   ≥90% paired"',
    None,
)
add(
    "Peer deaths",
    """VAR Y=[Selected year]
VAR S=IF(ISFILTERED(Peers[country]),1,0)
VAR P=TOPN(3,FILTER(ALLSELECTED(Peers),S=1 || Peers[code] IN {"USA","BRA"}),Peers[country],ASC)
VAR GroupCodes=UNION(ROW("id","IND"),SELECTCOLUMNS(P,"id",Peers[code]))
VAR ValidWeeks=FILTER(VALUES('Calendar'[week]), CALCULATE(SUM(Weekly[paired]),REMOVEFILTERS(Country),TREATAS(GroupCodes,Country[code]),'Calendar'[Year]=Y)=COUNTROWS(GroupCodes))
RETURN IF(SELECTEDVALUE(Country[code]) IN GroupCodes && [Eligible]=1,CALCULATE([Total reports],ValidWeeks))""",
)
add("Peer rate", "DIVIDE([Peer deaths]*1000000,MAX(Country[population]))", "0.00")
tables[1]["measures"] = list(measures.values())
(root / "Measures.dax").write_text(
    "\n\n".join(k + " = " + v["expression"] for k, v in measures.items()),
    encoding="utf8",
)
save(
    model / "model.bim",
    dict(
        name="Atlas",
        compatibilityLevel=1567,
        model=dict(
            culture="en-US",
            defaultPowerBIDataSourceVersion="powerBI_V3",
            expressions=expressions,
            tables=tables,
            relationships=relationships,
        ),
    ),
)
base = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/"


def schema(k, v="2.0.0"):
    return {"$schema": base + k + "/" + v + "/schema.json"}


r = report / "definition"
save(
    r / "report.json",
    schema("report")
    | dict(
        themeCollection={
            "baseTheme": {
                "name": "CY24SU06",
                "reportVersionAtImport": "5.55",
                "type": "SharedResources",
            }
        }
    ),
)
names = [
    "Global overview",
    "Rank explorer",
    "India comparison",
    "Vaccination and hospitals",
    "Data quality",
    "Country detail",
]
ids = list(map(key, names))
save(
    r / "pages/pages.json",
    schema("pagesMetadata", "1.0.0") | dict(pageOrder=ids, activePageName=ids[0]),
)


def field(s):
    t, k = s.split(".") if "." in s else ("Weekly", s)
    return {
        ("Measure" if s in measures else "Column"): dict(
            Expression={"SourceRef": {"Entity": t}}, Property=k
        )
    }


def visual(typ, x, y, w, h, title="", **roles):
    global seq
    seq += 1
    name = key(page + str(seq))
    states = {
        k: {
            "projections": [
                dict(field=field(s), queryRef=s if "." in s else "Weekly." + s)
                for s in v.split("|")
            ]
        }
        for k, v in roles.items()
    }
    obj = dict(visualType=typ, query=dict(queryState=states))

    def literal(v):
        return {"expr": {"Literal": {"Value": v}}}

    if title:
        obj["visualContainerObjects"] = {
            "title": [
                {
                    "properties": {
                        "show": literal("true"),
                        "text": literal("'" + title + "'"),
                    }
                }
            ]
        }
    if typ == "card":
        obj["objects"] = {
            "labels": [
                {
                    "properties": {
                        "fontSize": literal("22D" if title else "18D"),
                        "labelDisplayUnits": literal("1D"),
                        "color": {"solid": {"color": literal("'#006F68'")}},
                    }
                }
            ],
            "categoryLabels": [{"properties": {"show": literal("false")}}],
        }
    if typ == "tableEx":
        obj["objects"] = {
            "values": [{"properties": {"fontSize": literal("12D")}}],
            "columnHeaders": [
                {
                    "properties": {
                        "fontSize": literal("11D"),
                        "bold": literal("true"),
                        "fontColor": {"solid": {"color": literal("'#006F68'")}},
                    }
                }
            ],
        }
    if typ == "actionButton":
        obj.pop("query")
        obj["visualContainerObjects"]["visualLink"] = [
            {
                "properties": {
                    "show": literal("true"),
                    "type": literal("'ClearAllSlicers'"),
                }
            }
        ]
    if typ == "slicer" and roles["Values"] == "Period.Year":
        obj["syncGroup"] = dict(
            groupName="ComparisonYear", fieldChanges=True, filterChanges=True
        )
    save(
        folder / "visuals" / name / "visual.json",
        schema("visualContainer", "2.1.0")
        | dict(
            name=name,
            position=dict(x=x, y=y, width=w, height=h, z=seq, tabOrder=seq),
            visual=obj,
        ),
    )


for i, page in enumerate(names):
    folder = r / "pages" / ids[i]
    seq = 0
    config = schema("page") | dict(
        name=ids[i], displayName=page, displayOption="FitToPage", height=800, width=1360
    )
    if i == 5:
        config.update(
            visibility="HiddenInViewMode",
            filterConfig=dict(
                filters=[
                    dict(
                        name=key("countryFilter"),
                        field=field("Country.country"),
                        type="Categorical",
                        howCreated="Drillthrough",
                    )
                ]
            ),
            pageBinding=dict(
                name=key("detail"),
                type="Drillthrough",
                parameters=[
                    dict(
                        name=key("country"),
                        boundFilter=key("countryFilter"),
                        fieldExpr=field("Country.country"),
                    )
                ],
            ),
        )
    save(folder / "page.json", config)
    visual("card", 12, 8, 1040, 90, "", Values="Report title")
    visual("slicer", 1060, 8, 190, 110, "Year · select one", Values="Period.Year")
    visual("actionButton", 1252, 8, 105, 70, "Reset")
    if i == 0:
        for j, m in enumerate(
            ["Period cases", "Period deaths", "Country count", "Deaths per million"]
        ):
            visual("card", 16 + 332 * j, 128, 320, 112, m, Values=m)
        visual(
            "lineChart",
            16,
            260,
            684,
            510,
            "Weekly reported deaths",
            Category="Calendar.week",
            Y="Period deaths",
            Tooltips="Period cases",
        )
        visual(
            "map",
            715,
            260,
            625,
            510,
            "Reported deaths per million",
            Category="Country.country",
            Size="Deaths per million",
            Tooltips="Period deaths|Coverage",
        )
    if i == 1:
        visual(
            "slicer",
            16,
            110,
            350,
            140,
            "Highlight a country",
            Values="Highlight.country",
        )
        visual("slicer", 390, 110, 600, 140, "Region", Values="Country.continent")
        visual(
            "tableEx",
            16,
            265,
            1320,
            515,
            "Same eligible countries · positive shift moves toward rank 1",
            Values="Highlight mark|Country.country|Period deaths|Total rank|Deaths per million|Rate rank|Rank shift|Coverage",
        )
    if i == 2:
        visual(
            "slicer",
            16,
            118,
            350,
            640,
            "Peers · first three alphabetically",
            Values="Peers.country",
        )
        visual(
            "lineChart",
            380,
            125,
            950,
            385,
            "Deaths per million · common weeks",
            Category="Calendar.week",
            Series="Country.country",
            Y="Peer rate",
            Tooltips="Peer deaths",
        )
        visual(
            "tableEx",
            380,
            530,
            950,
            245,
            "Matched comparison",
            Values="Country.country|Peer deaths|Peer rate",
        )
    if i == 3:
        visual(
            "tableEx",
            15,
            125,
            1330,
            345,
            "Initial protocol within 28 days · occupancy within six days",
            Values="Country.country|Protocol coverage|Vaccine date|Vaccine age|Vaccine stale|Hospital snapshot|Hospital date|Hospital stale",
        )
        visual("slicer", 15, 485, 290, 300, "Country", Values="Country.country")
        visual(
            "lineChart",
            315,
            485,
            1030,
            300,
            "Hospital patients · weekly snapshots",
            Category="Calendar.week",
            Series="Country.country",
            Y="Hospital snapshot",
        )
    if i == 4:
        visual(
            "tableEx",
            15,
            125,
            875,
            645,
            "Continuity · cadence 0 suspends ranking",
            Values="Country.country|Coverage|Observed|Missing weeks|Negative days|Cadence|Eligible",
        )
        visual(
            "tableEx",
            900,
            125,
            440,
            645,
            "Outside country universe",
            Values="Excluded.country|Excluded.kind",
        )
    if i == 5:
        visual(
            "tableEx",
            15,
            125,
            1320,
            650,
            "Country history",
            Values="Country.country|Calendar.week|Case reports|Total reports|Protocol coverage|Hospital snapshot|Negative days",
        )

save(r / "version.json", schema("versionMetadata", "1.0.0") | dict(version="2.0.0"))
