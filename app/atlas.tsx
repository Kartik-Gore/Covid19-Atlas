"use client";
import { Interpretation, RankingTip } from "./ranking-tip";
import Image from "next/image";
import Link from "next/link";
import { useState, useEffect } from "react";
import {
  Globe2,
  ArrowUpRight,
  ArrowRight,
  RotateCcw,
  Link2,
  Download,
  Menu,
  X,
  Table2,
  CalendarDays,
  ChevronDown,
} from "lucide-react";
import { World, Slope, Trend } from "./charts";
import {
  analyse,
  defaults,
  Filters,
  Week,
  Row,
  fmt,
  date,
  offset,
} from "../lib/metrics";
import countries from "../public/data/countries.json";
import excluded from "../public/data/excluded.json";
import manifest from "../public/data/manifest.json";
const routes = [
  "/",
  "/ranks",
  "/india",
  "/care",
  "/quality",
  "/methodology",
  "/project",
];
const names = [
  "Overview",
  "Rank Explorer",
  "India",
  "Vaccination & Hospitals",
  "Data Quality",
  "Methodology",
  "Project",
];
const titles = [
  "",
  "How do rankings change?",
  "India and its peers",
  "Vaccination & hospitals",
  "What did countries report?",
  "How the Atlas works",
  "Behind the Atlas",
];
function csv(rows: Row[], metric: string, cut: string) {
  const data = [
    [
      "Country",
      "ISO",
      "Population 2022",
      "Cases",
      "Deaths",
      "Ranking indicator",
      "Per million",
      "Total rank",
      "Rate rank",
      "Shift",
      "Paired weeks",
      "Expected weeks",
      "Exclusion",
      "Cutoff",
      "Original protocol %",
      "Age days",
      "Hospital patients",
      "Age days",
      "Revision days",
    ],
    ...rows.map((r) => [
      r.country,
      r.code,
      r.population,
      r.cases,
      r.deaths,
      metric,
      r.rate,
      r.a || null,
      r.b || null,
      r.a ? r.shift : null,
      r.paired,
      r.expected,
      r.reason,
      cut,
      r.vax,
      r.va,
      r.hospital,
      r.ha,
      r.revisions,
    ]),
  ];
  const url = URL.createObjectURL(
    new Blob(
      [
        data
          .map((row) => row.map((x) => JSON.stringify(x ?? "")).join(","))
          .join("\r\n"),
      ],
      { type: "text/csv" },
    ),
  );
  const a = document.createElement("a");
  a.href = url;
  a.download = "atlas-" + cut + ".csv";
  a.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}
function read() {
  const q = new URLSearchParams(location.search),
    f = { ...defaults };
  for (const k of Object.keys(f) as (keyof Filters)[])
    if (q.has(k)) f[k] = q.get(k)!.slice(0, 80);
  for (const k of ["start", "end"] as const)
    if (!/^\d{4}-\d{2}-\d{2}$/.test(f[k]) || !Number.isFinite(Date.parse(f[k])))
      f[k] = defaults[k];
  if (!["Cases", "Deaths"].includes(f.metric)) f.metric = "Deaths";
  f.peers = f.peers
    .split(",")
    .filter((v) => countries.some((x) => x.code === v) && v !== "IND")
    .slice(0, 3)
    .join(",");
  return f;
}
function query(f: Filters) {
  const q = new URLSearchParams();
  for (const k of Object.keys(f) as (keyof Filters)[])
    if (f[k] !== defaults[k]) q.set(k, f[k]);
  return q.size ? "?" + q : "";
}
function RepositoryLink() {
  return (
    <a
      href="https://github.com/Kartik-Gore/covid19-atlas"
      target="_blank"
      rel="noopener noreferrer"
    >
      View on GitHub <ArrowUpRight size={15} aria-hidden="true" />
    </a>
  );
}

function Notes({ project }: { project: boolean }) {
  return (
    <article className="notes">
      {project ? (
        <>
          <h2>Kartik Gore</h2>
          <p>
            B.Tech student in Artificial Intelligence and Data Science. I built
            this historical comparison to show how one change in the denominator
            affects a country’s position.
          </p>
          <RepositoryLink />
          <h2>Technical walkthrough</h2>
          <ol>
            <li>
              Profile {fmt(manifest.raw)} OWID records and audit a stratified
              sample in Excel.
            </li>
            <li>
              Validate geography keys and daily observations in pandas. Build
              complete reporting weeks.
            </li>
            <li>
              Load SQL Server in a transaction and compare dense ranks across
              the same countries.
            </li>
            <li>
              Use the same weekly data in Power BI and this independent Next.js
              app.
            </li>
          </ol>
          <h2>Power BI report</h2>
          <p>
            The five-page report opens in Power BI Desktop. The portable
            snapshot matched the 2021 results for India, Brazil and the United
            States. Download the project and refresh it using the included
            guide.
          </p>
          <a href="/downloads/powerbi.jpg">
            <Image
              unoptimized
              width={1536}
              height={816}
              src="/downloads/powerbi.jpg"
              alt="Power BI Desktop report, open the full screenshot"
            />
          </a>
          <div className="downloads">
            {[
              ["Excel audit", "audit.xlsx"],
              ["SQL queries", "sql.zip"],
              ["Python pipeline", "python.zip"],
              ["Power BI project", "powerbi.zip"],
              ["Case study", "case-study.md"],
              ["2021 results", "rankings.csv"],
            ].map(([n, p]) => (
              <a key={p} href={"/downloads/" + p} download>
                {n} <Download size={16} />
              </a>
            ))}
          </div>
        </>
      ) : (
        <>
          <h2>Who enters the comparison?</h2>
          <p>
            We start with {countries.length} country series. Territories,
            aggregates and other areas appear separately in Data Quality. At
            least 90% of complete weeks must have all seven daily values for
            both flows. A positive case total is a minimum reporting signal. A
            recorded zero still counts as an observation.
          </p>
          <h2>One denominator, two rankings</h2>
          <p>
            We add incident reports within complete Monday–Sunday weeks,
            separately for each indicator. We omit incomplete indicator weeks
            without extrapolation. The fixed OWID 2022 population divides the
            period count, then we multiply by one million. Regional rates divide
            summed counts by summed population. Rank 1 is highest. Equal values
            share a rank, and subtracting the rate rank from the total rank
            gives the shift.
          </p>
          <Interpretation />
          <p>
            For example, a country can rank high by total deaths because it has
            many residents. A lower rank per million compares the same deaths
            against a larger population. Neither rank measures quality of care.
          </p>
          <p>
            Paired coverage is the share of complete weeks with both case and
            death reports. A missing report is not a zero. On the India page,
            totals use only weeks shared by all selected countries.
          </p>
          <h2>Where the comparison stops</h2>
          <p>
            WHO ended the daily reporting requirement in August 2023. Weeks
            ending from August 2023 onward have uncertain cadence and suspend
            rankings for the whole selection. Use Data Quality for later
            observations. Even earlier populated rows may contain administrative
            zeros. Testing, underreporting, delayed revisions, age structure and
            small populations can distort comparisons.
          </p>
          <h2>Coverage and care</h2>
          <p>
            The last complete Sunday is the cutoff. We divide people completing
            the initial protocol by 2022 population, accepting observations up
            to 28 days old. Hospital occupancy uses the latest snapshot within
            six days. Stale values are hidden. Occupancy alone cannot establish
            capacity use. Country comparisons cannot determine vaccine
            effectiveness, policy impact or individual risk.
          </p>
        </>
      )}
      <h2>Sources & reuse</h2>
      <p>
        <a href="https://docs.owid.io/projects/etl/api/covid/">
          Our World in Data
        </a>{" "}
        ·{" "}
        <a href="https://data.who.int/dashboards/covid19/data">
          World Health Organization
        </a>{" "}
        · <a href="/data/manifest.json">Source manifest and licenses</a> ·{" "}
        <a href="https://www.naturalearthdata.com/">Natural Earth</a>
      </p>
      <p>
        Adapted from WHO cases and deaths, OWID population, official vaccination
        and hospital series via OWID, CC BY 4.0. No separate WHO rows were
        appended. Historical analysis only.
      </p>
    </article>
  );
}
export default function Atlas({ page }: { page: number }) {
  const [f, set] = useState(defaults),
    [menu, toggle] = useState(false),
    [table, show] = useState(page > 0),
    [omit, reveal] = useState(false),
    [copied, copy] = useState(""),
    [data, store] = useState<{ key: string; ws: Week[] } | null>(null),
    [error, fail] = useState("");
  const india = page === 2,
    care = page === 3,
    quality = page === 4,
    info = page > 4;
  const years = manifest.years
    .filter((y) => y >= +f.start.slice(0, 4) && y <= +f.end.slice(0, 4))
    .join(",");
  useEffect(() => {
    const sync = () => set(read());
    sync();
    window.addEventListener("popstate", sync);
    return () => window.removeEventListener("popstate", sync);
  }, []);
  useEffect(() => {
    if (info) return;
    let dead = false;
    Promise.all(
      years
        .split(",")
        .filter(Boolean)
        .map(async (y) => {
          const res = await fetch(
            "/data/" + manifest.asset + "-" + y + ".json",
          );
          if (!res.ok) throw Error();
          return res.json();
        }),
    )
      .then((ws) => {
        if (!dead) {
          store({ key: years, ws: ws.flat() });
          fail("");
        }
      })
      .catch(() => {
        if (!dead) fail("Data unavailable. Reload to retry.");
      });
    return () => {
      dead = true;
    };
  }, [years, info]);
  function change(p: Partial<Filters>) {
    const next = { ...f, ...p };
    set(next);
    history.replaceState(null, "", routes[page] + query(next));
  }
  const { rows, good, spine, common } = analyse(
    countries,
    data?.ws ?? [],
    f,
    india,
  );
  const focus = good.find((x) => x.code === f.focus) ?? good[0],
    pick = (focus: string) => change({ focus });
  const lead = [...good].sort((a, b) => b.shift - a.shift)[0];
  const cut = spine.at(-1)?.[1] ?? "",
    metric = f.metric.toLowerCase();
  const selected = (quality || care ? rows : good).filter((x) =>
    x.country.toLowerCase().includes(f.search.toLowerCase()),
  );
  const ready = data?.key === years && spine.length > 0;
  const peers = f.peers.split(",").filter(Boolean);
  const series = rows
    .filter((r) => r.fresh > 0)
    .sort((a, b) => b.fresh - a.fresh)
    .slice(0, 3);
  const select = (
    key: keyof Filters,
    label: string,
    choices: string[],
    labels?: string[],
  ) => (
    <label>
      {label}
      <select
        value={f[key]}
        onChange={(e) => change({ [key]: e.target.value })}
      >
        {choices.map((v, i) => (
          <option key={v} value={v}>
            {labels?.[i] ?? v}
          </option>
        ))}
      </select>
    </label>
  );
  const share = async () => {
    try {
      await navigator.clipboard.writeText(location.href);
      copy("Copied");
    } catch {
      copy(location.href);
    }
    setTimeout(() => copy(""), 3500);
  };
  const dated = (age: number | null | undefined) =>
    age == null ? "—" : date(offset(cut, -age)) + " · " + age + "d";
  return (
    <>
      <header>
        <div className="shell bar">
          <Link className="brand" href="/">
            <Globe2 size={31} strokeWidth={1.65} />
            COVID-19 Atlas
          </Link>
          <button
            className="mobile"
            aria-label="Navigation"
            aria-expanded={menu}
            onClick={() => toggle(!menu)}
          >
            {menu ? <X /> : <Menu />}
          </button>
          <nav className={menu ? "open" : ""}>
            {routes.map((r, i) => (
              <a
                key={r}
                aria-current={page === i ? "page" : undefined}
                href={r + query(f)}
              >
                {names[i]}
                {i === 6 && <ArrowUpRight size={15} />}
              </a>
            ))}
          </nav>
        </div>
      </header>
      <main className="shell">
        {page === 0 ? (
          <div className="intro">
            <div>
              <div className="eyebrow">
                <b /> Historical analysis　/　Global health
              </div>
              <h1>COVID-19 Atlas</h1>
            </div>
            <div className="by">
              <span>
                By <strong>Kartik Gore</strong>
              </span>
              <div className="by-links">
                <a href="/project">
                  Technical walkthrough <ArrowUpRight size={15} />
                </a>
                <RepositoryLink />
              </div>
            </div>
          </div>
        ) : (
          <div className="intro">
            <div>
              <div className="eyebrow">
                <b /> COVID-19 Atlas　/　{names[page]}
              </div>
              <h1>{titles[page]}</h1>
            </div>
          </div>
        )}
        {info ? (
          <Notes project={page === 6} />
        ) : (
          <>
            <div className="tools">
              <label>
                Period
                <span className="yr">
                  <CalendarDays size={17} />
                  <select
                    aria-label="Period"
                    value={
                      f.start.endsWith("01-01") &&
                      f.end === f.start.slice(0, 4) + "-12-31"
                        ? f.start.slice(0, 4)
                        : "custom"
                    }
                    onChange={(e) => {
                      const y = e.target.value;
                      if (y !== "custom")
                        change({ start: y + "-01-01", end: y + "-12-31" });
                    }}
                  >
                    {manifest.years.map((y) => (
                      <option key={y}>{y}</option>
                    ))}
                    <option value="custom" disabled>
                      Custom
                    </option>
                  </select>
                </span>
              </label>
              {!india &&
                select("region", "Region", [
                  defaults.region,
                  ...new Set(countries.map((c) => c.continent)),
                ])}
              {!care &&
                !quality &&
                select(
                  "metric",
                  "Indicator",
                  ["Deaths", "Cases"],
                  ["Reported deaths", "Reported cases"],
                )}
              {!india &&
                !care &&
                select(
                  "min",
                  "Min. population",
                  ["0", "100000", "1000000", "10000000"],
                  ["Any population", "100,000", "1 million", "10 million"],
                )}
              <details className="dates">
                <summary>
                  Date range <ChevronDown size={15} />
                </summary>
                <div>
                  {(["start", "end"] as const).map((k) => (
                    <label key={k}>
                      {k}
                      <input
                        type="date"
                        min="2020-01-01"
                        max={manifest.years.at(-1) + "-12-31"}
                        value={f[k]}
                        onChange={(e) => {
                          if (e.target.value) change({ [k]: e.target.value });
                        }}
                      />
                    </label>
                  ))}
                  {select(
                    "coverage",
                    "Paired weeks",
                    ["90", "100"],
                    ["≥ 90%", "100%"],
                  )}
                </div>
              </details>
              <div className="actions">
                <button
                  onClick={() => {
                    change(defaults);
                    reveal(false);
                    show(page > 0);
                  }}
                >
                  <RotateCcw size={16} />
                  Reset
                </button>
                <button className="outline" onClick={share}>
                  <Link2 size={17} />
                  {copied || "Share"}
                </button>
              </div>
            </div>
            {india && (
              <div className="peers">
                <strong>India +</strong>
                {peers.map((p) => (
                  <button
                    className="outline"
                    key={p}
                    onClick={() =>
                      change({ peers: peers.filter((v) => v !== p).join(",") })
                    }
                  >
                    {countries.find((c) => c.code === p)?.country} ×
                  </button>
                ))}
                {peers.length < 3 && (
                  <select
                    aria-label="Add peer"
                    value=""
                    onChange={(e) =>
                      change({ peers: [...peers, e.target.value].join(",") })
                    }
                  >
                    <option value="">Add country</option>
                    {countries
                      .filter(
                        (c) => c.code !== "IND" && !peers.includes(c.code),
                      )
                      .map((c) => (
                        <option key={c.code} value={c.code}>
                          {c.country}
                        </option>
                      ))}
                  </select>
                )}
              </div>
            )}
            {error ? (
              <p role="alert">{error}</p>
            ) : data?.key !== years ? (
              <p role="status">Loading country weeks…</p>
            ) : !ready ? (
              <p className="empty">
                No complete weeks. Select a longer range within the snapshot.
              </p>
            ) : (
              <>
                {!good.length && !quality && !care ? (
                  <p className="empty">
                    No comparable countries.{" "}
                    {spine.some((x) => !x[9])
                      ? "Daily reporting became uncertain in August 2023. Try 2021 or review Data Quality."
                      : "Check coverage, peers and population filters."}
                  </p>
                ) : (
                  <>
                    {page === 0 && (
                      <section className="hero">
                        <div className="story">
                          <div className="eyebrow">The denominator effect</div>
                          <h2>
                            How does population change the <em>ranking?</em>
                          </h2>
                          <p>
                            <strong>{focus.country}</strong> ranks{" "}
                            <strong>#{focus.a}</strong> by total reported{" "}
                            {metric} and <strong>#{focus.b}</strong> per million
                            across {good.length} countries.
                          </p>
                          <div
                            className="comparison"
                            data-rank={focus.code}
                            tabIndex={0}
                            aria-label="Ranking calculation"
                          >
                            <div>
                              <span>Total {metric}</span>
                              <strong>{fmt(focus.total)}</strong>
                            </div>
                            <ArrowRight />
                            <div>
                              <span>Per million</span>
                              <strong>{fmt(focus.rate, 1)}</strong>
                            </div>
                          </div>
                          <a
                            className="primary"
                            href={"/ranks" + query({ ...f, focus: focus.code })}
                          >
                            Explore rankings <ArrowRight size={18} />
                          </a>
                        </div>
                        <World
                          good={good}
                          focus={focus}
                          pick={pick}
                          metric={f.metric}
                        />
                      </section>
                    )}
                    <div className="context">
                      {date(offset(spine[0][1], -6))} – {date(cut)} ·{" "}
                      {spine.length} complete weeks · {good.length} eligible ·{" "}
                      {rows.length - good.length} outside ranking · {f.coverage}
                      % paired coverage required
                    </div>
                    {!care && !quality && (
                      <>
                        <RankingTip
                          rows={good}
                          spine={spine}
                          metric={metric}
                          india={india}
                        />
                        <Interpretation />
                      </>
                    )}
                    {page === 1 && (
                      <section>
                        <div className="sectionhead">
                          <p className="take">
                            <strong>{lead.country}</strong>{" "}
                            {lead.shift > 0
                              ? "rises " + lead.shift + " places"
                              : "has a shift of " + lead.shift}
                            . {focus.country} moves from #{focus.a} to #
                            {focus.b}.
                          </p>
                          <label>
                            Highlight
                            <select
                              value={focus.code}
                              onChange={(e) => pick(e.target.value)}
                            >
                              {[...good]
                                .sort((a, b) =>
                                  a.country.localeCompare(b.country),
                                )
                                .map((x) => (
                                  <option key={x.code} value={x.code}>
                                    {x.country}
                                  </option>
                                ))}
                            </select>
                          </label>
                        </div>
                        <Slope {...{ good, focus, pick, metric: f.metric }} />
                      </section>
                    )}
                    {page === 0 && (
                      <section>
                        <h2>Weekly reported {metric}</h2>
                        <p>
                          {fmt(good.reduce((n, r) => n + r.total!, 0))} reports
                          ·{" "}
                          {fmt(
                            (good.reduce((n, r) => n + r.total!, 0) * 1e6) /
                              good.reduce((n, r) => n + r.population, 0),
                            1,
                          )}{" "}
                          per million. Gaps mark weeks with an incomplete
                          cohort.
                        </p>
                        <Trend rows={good} spine={spine} metric={f.metric} />
                      </section>
                    )}
                    {india && (
                      <section>
                        <h2>Weekly {metric} per million</h2>
                        <p>
                          {common.size} weeks with both indicators for every
                          selected country. Gaps are omitted from all peer
                          totals.
                        </p>
                        <Trend
                          rows={good}
                          spine={spine}
                          detail
                          metric={f.metric}
                        />
                      </section>
                    )}
                    {care && (
                      <section>
                        <h2>
                          {rows.filter((x) => x.vax != null).length} countries
                          have recent completion data
                        </h2>
                        <p>
                          Initial protocol within 28 days of {date(cut)}.
                          Hospital occupancy within six days. Older observations
                          show dates only.
                        </p>
                        <h3>Hospital patients · most complete series</h3>
                        {series.length ? (
                          <Trend
                            rows={series}
                            spine={spine}
                            detail
                            hospital
                            metric={f.metric}
                          />
                        ) : (
                          <p>No fresh hospital observations in this period.</p>
                        )}
                      </section>
                    )}
                    {quality && (
                      <section>
                        <h2>
                          {rows.reduce(
                            (a, r) => a + spine.length - r.paired,
                            0,
                          )}{" "}
                          missing paired weeks
                        </h2>
                        <p>
                          {rows.reduce((a, r) => a + r.revisions, 0)} days with
                          negative revisions. Non-null zeros can mask reporting
                          interruptions. Weeks from August 2023 are excluded
                          from rankings.
                        </p>
                      </section>
                    )}
                  </>
                )}
                <section>
                  <div className="sectionhead">
                    <button
                      className="outline"
                      onClick={() => show(!table)}
                      aria-expanded={table}
                    >
                      <Table2 size={17} />
                      {table ? "Hide" : "Show"} data table
                    </button>
                    <button onClick={() => reveal(!omit)}>
                      {omit
                        ? "Hide exclusions"
                        : "View exclusions (" +
                          (rows.length - good.length + excluded.length) +
                          ")"}
                    </button>
                    <button onClick={() => csv(selected, f.metric, cut)}>
                      <Download size={17} />
                      Download CSV
                    </button>
                  </div>
                  {omit && (
                    <div className="excluded">
                      {[
                        ...rows
                          .filter((x) => x.reason)
                          .map((x) => x.country + " · " + x.reason),
                        ...excluded.map((x) => x.country + " · " + x.kind),
                      ].map((x) => (
                        <p key={x}>{x}</p>
                      ))}
                    </div>
                  )}
                  {table && (
                    <>
                      <input
                        className="search"
                        aria-label="Search countries"
                        placeholder="Search countries…"
                        value={f.search}
                        onChange={(e) => change({ search: e.target.value })}
                      />
                      <div className="scroll">
                        <table>
                          <thead>
                            <tr>
                              {(care
                                ? [
                                    "Country",
                                    "Completion",
                                    "Observed · age",
                                    "Patients",
                                    "Observed · age",
                                    "Fresh weeks",
                                  ]
                                : quality
                                  ? [
                                      "Country",
                                      "Paired weeks",
                                      "Missing",
                                      "Coverage",
                                      "Revisions",
                                      "Ranking",
                                    ]
                                  : [
                                      "Country",
                                      "Total " + metric,
                                      "Rank",
                                      "Per million",
                                      "Rank",
                                      "Shift",
                                      "Coverage",
                                    ]
                              ).map((s, i) => (
                                <th key={i}>{s}</th>
                              ))}
                            </tr>
                          </thead>
                          <tbody>
                            {selected.map((r) => (
                              <tr
                                key={r.code}
                                className={
                                  r.code === focus?.code ? "active" : ""
                                }
                              >
                                <td>
                                  <button
                                    data-rank={
                                      care || quality ? undefined : r.code
                                    }
                                    onClick={() => pick(r.code)}
                                  >
                                    {r.country}
                                  </button>
                                </td>
                                {(care
                                  ? [
                                      r.vax == null ? "—" : fmt(r.vax, 1) + "%",
                                      dated(r.va),
                                      fmt(r.hospital),
                                      dated(r.ha),
                                      r.fresh,
                                    ]
                                  : quality
                                    ? [
                                        r.paired,
                                        spine.length - r.paired,
                                        fmt(100 * r.coverage, 1) + "%",
                                        r.revisions,
                                        r.reason || "Eligible",
                                      ]
                                    : [
                                        fmt(r.total),
                                        r.a,
                                        fmt(r.rate, 1),
                                        r.b,
                                        (r.shift > 0 ? "+" : "") + r.shift,
                                        fmt(r.coverage * 100, 1) + "%",
                                      ]
                                ).map((v, i) => (
                                  <td key={i}>{v}</td>
                                ))}
                              </tr>
                            ))}
                          </tbody>
                        </table>
                        {!selected.length && <p>No matches for this view.</p>}
                      </div>
                    </>
                  )}
                </section>
              </>
            )}
          </>
        )}
      </main>
      <footer className="shell">
        Historical snapshot · OWID / WHO · Observations {manifest.start} –{" "}
        {manifest.end} · Built {manifest.build}
        <a href="/methodology">Methods & limitations ↗</a>
        <RepositoryLink />
      </footer>
    </>
  );
}
