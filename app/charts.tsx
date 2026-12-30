"use client";
import { useState } from "react";
import { geoNaturalEarth1, geoPath } from "d3-geo";
import atlas from "world-atlas/countries-110m.json";
import { feature } from "topojson-client";
import type { Topology, GeometryCollection } from "topojson-specification";
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Legend,
} from "recharts";
import { Row, Week, fmt, date } from "../lib/metrics";
const topology = atlas as unknown as Topology<{
  countries: GeometryCollection;
}>;
const world = feature(topology, topology.objects.countries);
world.features = world.features.filter((f) => Number(f.id) !== 10);
const path = geoPath(
  geoNaturalEarth1().fitExtent(
    [
      [5, 5],
      [795, 392],
    ],
    world,
  ),
);
const shapes = world.features.map((f) => ({
  id: Number(f.id),
  d: path(f) ?? "",
}));
const colors = [
  "#e0f0e8",
  "#aedfd2",
  "#72c5b5",
  "#39a59c",
  "#107d78",
  "#075554",
];
export function World({
  good,
  focus,
  pick,
  metric,
}: {
  good: Row[];
  focus?: Row;
  pick: (s: string) => void;
  metric: string;
}) {
  const [hover, setHover] = useState("");
  const selected = good.find((x) => x.code === hover) ?? focus;
  const cuts =
    metric === "Deaths"
      ? [0, 100, 500, 1000, 2000]
      : [0, 10000, 50000, 100000, 200000];
  return (
    <div className="map">
      <div className="sectionhead">
        <h2>Reported {metric.toLowerCase()} per million</h2>
        <span className="muted">2022 population</span>
      </div>
      <svg
        viewBox="0 0 800 399"
        role="img"
        aria-label={
          "World map of " +
          metric +
          " per million. Values are listed in the country table."
        }
        onMouseLeave={() => setHover("")}
      >
        {shapes.map(({ id, d }, i) => {
          const r = good.find((x) => x.numeric === id);
          return (
            <path
              key={i}
              d={d}
              stroke="#fffcf6"
              strokeWidth=".65"
              fill={
                r
                  ? selected === r
                    ? "#df982a"
                    : colors[cuts.filter((v) => v < r.rate!).length]
                  : "#dcded9"
              }
              onMouseEnter={() => setHover(r?.code ?? "")}
              onClick={() => r && pick(r.code)}
              style={{ cursor: r ? "pointer" : "default" }}
            >
              <title>
                {r
                  ? r.country + " · " + fmt(r.rate, 1)
                  : "Outside cohort or unavailable"}
              </title>
            </path>
          );
        })}
      </svg>
      <div className="legend">
        {[
          "0",
          ...cuts.map((x, i) =>
            i === 4 ? fmt(x) + "+" : "≤" + fmt(cuts[i + 1]),
          ),
        ].map((l, i) => (
          <span key={i}>
            <i style={{ background: colors[i] }} />
            {l}
          </span>
        ))}
        <span>
          <i style={{ background: "#dcded9" }} />
          No data / excluded
        </span>
      </div>
      <div className="mapline">
        <span>
          <i style={{ background: "#df982a" }} />
          {selected?.country ?? "Choose a country"} · {fmt(selected?.rate, 1)}{" "}
          per million
        </span>
        <small>Natural Earth · 1:110m</small>
      </div>
    </div>
  );
}
export function Slope({
  good,
  focus,
  pick,
  metric,
}: {
  good: Row[];
  focus: Row;
  pick: (s: string) => void;
  metric: string;
}) {
  const [hover, setHover] = useState("");
  const chosen = [
    ...new Set([
      focus,
      ...good.slice(0, 4),
      ...[...good].sort((a, b) => a.b - b.b).slice(0, 3),
      ...[...good].sort((a, b) => b.shift - a.shift).slice(0, 2),
    ]),
  ];
  const left = chosen.sort((a, b) => a.a - b.a),
    right = [...chosen].sort((a, b) => a.b - b.b);
  const h = left.length * 42 + 48;
  return (
    <>
      <div className="sectionhead">
        <h2>Total {metric.toLowerCase()}</h2>
        <h2>Per million</h2>
      </div>
      <svg
        className="slope"
        viewBox={"0 0 1090 " + h}
        onMouseLeave={() => setHover("")}
        aria-label="Selected countries ordered by dense rank on each side"
      >
        {left.map((r, i) => {
          const y = 30 + 42 * i,
            z = 30 + 42 * right.indexOf(r),
            active = (hover || focus.code) === r.code,
            color = active ? "#b36a09" : "#087973";
          return (
            <g
              key={r.code}
              tabIndex={0}
              role="button"
              aria-label={r.country + " rank " + r.a + " to " + r.b}
              onFocus={() => setHover(r.code)}
              onBlur={() => setHover("")}
              onMouseEnter={() => setHover(r.code)}
              onClick={() => pick(r.code)}
              onKeyDown={(e) => {
                if (e.key === "Enter") pick(r.code);
              }}
              style={{
                cursor: "pointer",
                fill: active ? color : "#152e42",
                fontWeight: active ? 800 : 600,
                fontSize: 15,
              }}
            >
              <title>
                {r.country} · {fmt(r.total)} reported · {fmt(r.rate, 1)} per
                million
              </title>
              <line
                x1="332"
                x2="755"
                y1={y}
                y2={z}
                stroke={color}
                strokeWidth={active ? 4 : 2}
                opacity={active ? 1 : 0.48}
              />
              <circle cx="332" cy={y} r="5" fill={color} />
              <circle cx="755" cy={z} r="5" fill={color} />
              <text x="4" y={y + 5}>
                #{r.a}　{r.country}
              </text>
              <text x="315" y={y + 5} textAnchor="end">
                {fmt(r.total)}
              </text>
              <text x="772" y={z + 5}>
                #{r.b}　{r.country}
              </text>
              <text x="1084" y={z + 5} textAnchor="end">
                {fmt(r.rate, 1)}
              </text>
            </g>
          );
        })}
      </svg>
      <div className="paired">
        {left.map((x) => (
          <button key={x.code} onClick={() => pick(x.code)}>
            {x.country}
            <strong>
              #{x.a} → #{x.b}
            </strong>
          </button>
        ))}
      </div>
      <p className="muted">
        Selected leaders, largest rises and highlight. Rows show order, spacing
        is uniform. Ties share a dense rank. Positive change means closer to #1.
      </p>
    </>
  );
}
export function Trend({
  rows,
  spine,
  metric,
  detail = false,
  hospital = false,
}: {
  rows: Row[];
  spine: Week[];
  metric: string;
  detail?: boolean;
  hospital?: boolean;
}) {
  const series = detail ? rows : rows.slice(0, 1);
  const data = spine.map((w, i) => {
    const p: Record<string, string | number | null> = { date: w[1] };
    if (detail)
      for (const r of rows) {
        const a = r.ws.find((x) => x[1] === w[1]),
          v = a?.[metric === "Deaths" ? 3 : 2];
        p[r.country] = hospital
          ? a && a[8] != null && a[8] <= 6
            ? a[7]
            : null
          : v == null
            ? null
            : (v * 1e6) / r.population;
      }
    else {
      const vals = rows.map((r) => r.ws[i]?.[metric === "Deaths" ? 3 : 2]);
      p[metric] = vals.every((x) => x != null)
        ? vals.reduce<number>((a, b) => a + Number(b), 0)
        : null;
    }
    return p;
  });
  return (
    <div className="trend">
      <ResponsiveContainer width="100%" height={280}>
        <LineChart data={data} margin={{ right: 24, top: 12, bottom: 8 }}>
          <CartesianGrid vertical={false} stroke="#dce2de" />
          <XAxis
            dataKey="date"
            minTickGap={36}
            tickFormatter={(s) => date(s).slice(3)}
            tickLine={false}
          />
          <YAxis
            width={75}
            tickFormatter={(x) => fmt(x, detail && !hospital ? 1 : 0)}
            axisLine={false}
            tickLine={false}
          />
          <Tooltip
            formatter={(v) => fmt(Number(v), detail && !hospital ? 2 : 0)}
          />
          {detail && <Legend />}
          {series.map((r, i) => (
            <Line
              key={r.code}
              dataKey={detail ? r.country : metric}
              stroke={["#007c75", "#cd831c", "#344e85", "#a54f67"][i]}
              strokeWidth={2.6}
              isAnimationActive={false}
              dot={false}
            />
          ))}
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
