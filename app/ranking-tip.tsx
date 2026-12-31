"use client";
import { useEffect, useLayoutEffect, useRef, useState } from "react";
import { date, fmt, offset, type Row, type Week } from "../lib/metrics";

export function Interpretation() {
  return (
    <div className="interpretation">
      <strong>How to read the rankings</strong>
      <span>
        Per million adjusts for population size only. Age structure, testing and
        reporting practices differ across countries. These rankings describe
        reported counts and rates, not healthcare performance.
      </span>
    </div>
  );
}

type Anchor = { target: Element; x: number; y: number };

export function RankingTip({
  rows,
  spine,
  metric,
  india,
}: {
  rows: Row[];
  spine: Week[];
  metric: string;
  india: boolean;
}) {
  const [anchor, setAnchor] = useState<Anchor | null>(null);
  const box = useRef<HTMLDivElement>(null);
  const r = rows.find(
    (row) => row.code === anchor?.target.getAttribute("data-rank"),
  );
  useEffect(() => {
    const close = () => setAnchor(null);
    function show(e: MouseEvent | FocusEvent) {
      const target =
        e.target instanceof Element && e.target.closest("[data-rank]");
      if (!target) return close();
      const rect = target.getBoundingClientRect();
      const pointer = e instanceof MouseEvent && (e.clientX || e.clientY);
      setAnchor({
        target,
        x: pointer ? e.clientX : rect.left + rect.width / 2,
        y: pointer ? e.clientY : rect.bottom,
      });
    }
    function leave(e: PointerEvent) {
      if (e.pointerType === "touch") return;
      if (
        e.target instanceof Element &&
        e.target.closest("[data-rank]") !==
          (e.relatedTarget instanceof Element
            ? e.relatedTarget.closest("[data-rank]")
            : null)
      )
        close();
    }
    function escape(e: KeyboardEvent) {
      if (e.key === "Escape") close();
    }
    document.addEventListener("pointerover", show);
    document.addEventListener("pointerout", leave);
    document.addEventListener("focusin", show);
    document.addEventListener("focusout", close);
    document.addEventListener("click", show);
    document.addEventListener("keydown", escape);

    window.addEventListener("resize", close);
    return () => {
      document.removeEventListener("pointerover", show);
      document.removeEventListener("pointerout", leave);
      document.removeEventListener("focusin", show);
      document.removeEventListener("focusout", close);
      document.removeEventListener("click", show);
      document.removeEventListener("keydown", escape);

      window.removeEventListener("resize", close);
    };
  }, []);
  useLayoutEffect(() => {
    if (!anchor || !box.current) return;
    const el = box.current;
    const { x, y, target } = anchor;
    target.setAttribute("aria-describedby", el.id);
    el.style.left =
      Math.max(8, Math.min(x + 14, innerWidth - el.offsetWidth - 8)) + "px";
    el.style.top =
      Math.max(
        8,
        y + el.offsetHeight + 22 < innerHeight
          ? y + 14
          : y - el.offsetHeight - 14,
      ) + "px";
    const initial = target.getBoundingClientRect();
    function onScroll() {
      const current = target.getBoundingClientRect();
      if (
        Math.abs(current.top - initial.top) > 3 ||
        Math.abs(current.left - initial.left) > 3
      )
        setAnchor(null);
    }
    window.addEventListener("scroll", onScroll, true);
    return () => {
      window.removeEventListener("scroll", onScroll, true);
      target.removeAttribute("aria-describedby");
    };
  }, [anchor, r]);
  if (!r || !anchor) return null;
  const used = r.ws.filter((w) => w[metric === "cases" ? 2 : 3] != null).length;
  return (
    <div className="ranking-tip" id="ranking-tip" ref={box} role="tooltip">
      <strong>
        {r.country} · #{r.a} → #{r.b}
      </strong>
      <div>
        {date(offset(spine[0][1], -6))} – {date(spine[spine.length - 1][1])}
      </div>
      <div>2022 population (OWID) · {fmt(r.population)}</div>
      <div>
        {used} {india ? "shared " : ""}weeks of reported {metric}
      </div>
      <div>
        Paired coverage · {r.paired}/{r.expected} weeks (
        {fmt(100 * r.coverage, 1)}%)
      </div>
      <div className="formula">
        {fmt(r.total)} {metric} ÷ {fmt(r.population)} × 1,000,000 <br />={" "}
        {fmt(r.rate, 1)} per million
      </div>
    </div>
  );
}
