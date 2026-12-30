export type Country = {
  code: string;
  country: string;
  continent: string;
  population: number;
  numeric: number;
};
type V = number | null;
export type Week = [
  string,
  string,
  V,
  V,
  number,
  V,
  V,
  V,
  V,
  number,
  number,
  number,
];
export type Filters = typeof defaults;
export const defaults = {
  start: "2021-01-01",
  end: "2021-12-31",
  region: "All regions",
  min: "0",
  metric: "Deaths",
  focus: "IND",
  search: "",
  peers: "USA,BRA",
  coverage: "90",
};
export const fmt = (n: V | undefined, dec = 0) =>
  n == null
    ? "—"
    : n.toLocaleString("en-US", {
        maximumFractionDigits: dec,
        minimumFractionDigits: dec,
      });
export const date = (s: string) =>
  new Date(s + "T00:00:00Z").toLocaleDateString("en-GB", {
    timeZone: "UTC",
    day: "numeric",
    month: "short",
    year: "numeric",
  });
export const offset = (s: string, n: number) =>
  new Date(Date.parse(s) + 86400000 * n).toISOString().slice(0, 10);
export const sum = (ws: Week[], i: 2 | 3) =>
  ws.some((w) => w[i] != null) ? ws.reduce((a, w) => a + (w[i] ?? 0), 0) : null;
export function analyse(
  c: Country[],
  weeks: Week[],
  f: Filters,
  india = false,
) {
  const by = new Map<string, Week[]>();
  for (const w of weeks)
    if (w[1] <= f.end && Date.parse(w[1]) - Date.parse(f.start) >= 518400000) {
      if (!by.has(w[0])) by.set(w[0], []);
      by.get(w[0])!.push(w);
    }
  const pool = c.filter((x) =>
    india
      ? ["IND", ...f.peers.split(",")].includes(x.code)
      : f.region === defaults.region || x.continent === f.region,
  );
  const spine = by.values().next().value ?? [];
  const common = new Set(
    (india ? spine : [])
      .filter((w) =>
        pool.every((x) => by.get(x.code)?.some((v) => v[1] === w[1] && v[10])),
      )
      .map((w) => w[1]),
  );
  const rows = pool.map((x) => {
    const all = by.get(x.code) ?? [],
      ws = india ? all.filter((w) => common.has(w[1])) : all,
      last = all.at(-1);
    const paired = all.filter((w) => w[10]).length,
      cases = sum(ws, 2),
      deaths = sum(ws, 3),
      coverage = all.length ? paired / all.length : 0;
    const reason = !all.length
      ? "No complete week"
      : !x.population
        ? "Missing population"
        : !india && x.population < +f.min
          ? "Below population floor"
          : all.some((w) => !w[9])
            ? "Uncertain reporting cadence"
            : coverage * 100 < +f.coverage
              ? "Insufficient paired weeks"
              : cases == null || cases <= 0
                ? "No positive case signal"
                : india && common.size < all.length * 0.9
                  ? "Too few common weeks"
                  : "";
    const total = f.metric === "Cases" ? cases : deaths;
    return {
      ...x,
      expected: all.length,
      ws,
      paired,
      coverage,
      cases,
      deaths,
      reason,
      total,
      rate:
        total == null || !x.population ? null : (total * 1e6) / x.population,
      a: 0,
      b: 0,
      shift: 0,
      revisions: all.reduce((n, w) => n + w[4], 0),
      va: last?.[6],
      ha: last?.[8],
      vax:
        last &&
        last[6] != null &&
        last[6] <= 28 &&
        last[5] != null &&
        x.population
          ? (100 * last[5]) / x.population
          : null,
      hospital: last && last[8] != null && last[8] <= 6 ? last[7] : null,
      fresh: all.filter((w) => w[8] != null && w[8] <= 6).length,
    };
  });
  const good = rows.filter((x) => !x.reason);
  for (const k of ["total", "rate"] as const) {
    const values = [...new Set(good.map((x) => x[k]))].sort(
      (a, b) => Number(b) - Number(a),
    );
    for (const r of good)
      r[k === "total" ? "a" : "b"] = values.indexOf(r[k]) + 1;
  }
  for (const r of good) r.shift = r.a - r.b;
  good.sort((a, b) => a.a - b.a || a.country.localeCompare(b.country));
  return { rows, good, spine, common };
}
export type Row = ReturnType<typeof analyse>["rows"][number];
