"use client";

import { useMemo, useState } from "react";
import { type DocumentRecord, number, text } from "../lib/api";

type SeasonFilter = "All" | "Yala" | "Maha";
type BalanceStatus = "oversupply" | "balanced" | "opportunity";

type CropCatalogBaseline = {
  name: string;
  baseDemandTonnes: number;
  baseYieldTPerHa: number;
};

// Mirrors CROP_CATALOG in python_backend/src/agent/tools.py
const CROP_BASELINES: CropCatalogBaseline[] = [
  { name: "Ash plantain", baseDemandTonnes: 60, baseYieldTPerHa: 12 },
  { name: "Ash pumpkin", baseDemandTonnes: 50, baseYieldTPerHa: 12 },
  { name: "Tomato", baseDemandTonnes: 45, baseYieldTPerHa: 15 },
  { name: "Red pumpkin", baseDemandTonnes: 40, baseYieldTPerHa: 12 },
  { name: "Carrot", baseDemandTonnes: 35, baseYieldTPerHa: 18 },
  { name: "Cucumber", baseDemandTonnes: 32, baseYieldTPerHa: 15 },
  { name: "Bean (green)", baseDemandTonnes: 30, baseYieldTPerHa: 8 },
  { name: "Brinjal", baseDemandTonnes: 28, baseYieldTPerHa: 14 },
  { name: "Beetroot", baseDemandTonnes: 25, baseYieldTPerHa: 18 },
  { name: "Cabbage", baseDemandTonnes: 25, baseYieldTPerHa: 20 },
  { name: "Ladies fingers", baseDemandTonnes: 22, baseYieldTPerHa: 13 },
  { name: "Bitter gourd", baseDemandTonnes: 20, baseYieldTPerHa: 14 },
  { name: "Leeks", baseDemandTonnes: 20, baseYieldTPerHa: 12 },
  { name: "Radish", baseDemandTonnes: 20, baseYieldTPerHa: 16 },
  { name: "Capsicum", baseDemandTonnes: 18, baseYieldTPerHa: 16 },
  { name: "Snake gourd", baseDemandTonnes: 18, baseYieldTPerHa: 12 },
  { name: "Knol-khol", baseDemandTonnes: 15, baseYieldTPerHa: 17 },
  { name: "Luffa", baseDemandTonnes: 12, baseYieldTPerHa: 11 },
];

function normalizeCropKey(value: string): string {
  return value.trim().toLowerCase().replace(/[-_]+/g, " ").replace(/\s+/g, " ");
}

function currentSeason(): "Yala" | "Maha" {
  const month = new Date().getMonth() + 1;
  return [10, 11, 12, 1, 2, 3].includes(month) ? "Maha" : "Yala";
}

type CropBalanceRow = {
  cropName: string;
  estimatedDemand: number;
  plannedSupply: number;
  gap: number;
  farmerCount: number;
  plannedAreaHa: number;
  status: BalanceStatus;
};

export function SupplyDemandChart({
  cropPlans,
  loading,
  autoRefresh,
  onToggleAutoRefresh,
  onRefresh,
  onOpenPlans,
}: {
  cropPlans: DocumentRecord[];
  loading: boolean;
  autoRefresh: boolean;
  onToggleAutoRefresh: () => void;
  onRefresh: () => void;
  onOpenPlans: () => void;
}) {
  const [season, setSeason] = useState<SeasonFilter>(() => currentSeason());
  const [showAll, setShowAll] = useState(false);

  const rows = useMemo<CropBalanceRow[]>(() => {
    const seasonFactor = season === "Maha" ? 1.1 : season === "Yala" ? 0.95 : 1.0;

    const baselineByKey = new Map<string, CropCatalogBaseline>();
    for (const item of CROP_BASELINES) {
      baselineByKey.set(normalizeCropKey(item.name), item);
    }

    const activePlans = cropPlans.filter((plan) => {
      const status = text(plan, "status").toLowerCase();
      if (status !== "—" && status !== "active") return false;
      if (season !== "All") {
        const planSeason = text(plan, "season");
        if (planSeason !== "—" && planSeason.toLowerCase() !== season.toLowerCase()) {
          return false;
        }
      }
      return true;
    });

    const supplyMap = new Map<
      string,
      { name: string; supply: number; area: number; farmers: Set<string> }
    >();

    for (let i = 0; i < activePlans.length; i += 1) {
      const plan = activePlans[i];
      const rawName = text(plan, "cropName", "cropId", "crop");
      if (rawName === "—") continue;
      const key = normalizeCropKey(rawName);
      const baseline = baselineByKey.get(key);
      const area = number(plan, "cultivatedArea", "landAreaHa", "land_area_ha");
      const rawProduction = number(
        plan,
        "predictedProduction",
        "expectedProductionTonnes",
      );
      const production =
        rawProduction > 0
          ? rawProduction
          : area > 0
            ? area * (baseline?.baseYieldTPerHa ?? 12)
            : 0;

      const existing = supplyMap.get(key) ?? {
        name: baseline?.name ?? rawName,
        supply: 0,
        area: 0,
        farmers: new Set<string>(),
      };
      existing.supply += production;
      existing.area += area;
      existing.farmers.add(text(plan, "farmerId", "farmer_id") || `plan-${i}`);
      supplyMap.set(key, existing);
    }

    const allKeys = new Set<string>([
      ...baselineByKey.keys(),
      ...supplyMap.keys(),
    ]);

    const computed: CropBalanceRow[] = [];
    for (const key of allKeys) {
      const baseline = baselineByKey.get(key);
      const agg = supplyMap.get(key);
      const cropName = baseline?.name ?? agg?.name ?? key;
      const estimatedDemand = Number(
        ((baseline?.baseDemandTonnes ?? 25) * seasonFactor).toFixed(1),
      );
      const plannedSupply = Number((agg?.supply ?? 0).toFixed(1));
      const gap = Number((estimatedDemand - plannedSupply).toFixed(1));
      const farmerCount = agg?.farmers.size ?? 0;
      const plannedAreaHa = Number((agg?.area ?? 0).toFixed(2));

      let status: BalanceStatus = "opportunity";
      if (gap < 0) {
        status = "oversupply";
      } else if (estimatedDemand > 0 && gap <= estimatedDemand * 0.15) {
        status = "balanced";
      }

      computed.push({
        cropName,
        estimatedDemand,
        plannedSupply,
        gap,
        farmerCount,
        plannedAreaHa,
        status,
      });
    }

    // Show crops with active farmer plans first (highest supply), then largest demand opportunities
    computed.sort((a, b) => {
      if (b.plannedSupply !== a.plannedSupply) return b.plannedSupply - a.plannedSupply;
      return b.estimatedDemand - a.estimatedDemand;
    });

    return computed;
  }, [cropPlans, season]);

  const visibleRows = showAll ? rows : rows.slice(0, 8);
  const maxTonnes = useMemo(
    () =>
      Math.max(
        10,
        ...visibleRows.map((row) => Math.max(row.estimatedDemand, row.plannedSupply)),
      ),
    [visibleRows],
  );

  const totals = useMemo(() => {
    const demand = rows.reduce((sum, r) => sum + r.estimatedDemand, 0);
    const supply = rows.reduce((sum, r) => sum + r.plannedSupply, 0);
    const oversupplied = rows.filter((r) => r.status === "oversupply").length;
    const opportunities = rows.filter((r) => r.status === "opportunity").length;
    const activeFarmers = rows.reduce((sum, r) => sum + r.farmerCount, 0);
    return { demand, supply, oversupplied, opportunities, activeFarmers };
  }, [rows]);

  return (
    <section className="panel supply-demand-panel" aria-label="Live supply versus demand balance">
      <div className="sd-header">
        <div>
          <span className="section-label">LIVE MARKET BALANCE · FIRESTORE CROP PLANS</span>
          <h2>Supply vs. Estimated Demand</h2>
          <p className="sd-subtitle">
            Updates live as farmers confirm or cancel planting plans. Red flags potential oversupply; green signals open demand.
          </p>
        </div>
        <div className="sd-controls">
          <div className="sd-season-pills" role="group" aria-label="Filter season">
            {(["Yala", "Maha", "All"] as SeasonFilter[]).map((item) => (
              <button
                key={item}
                type="button"
                className={season === item ? "active" : ""}
                onClick={() => setSeason(item)}
              >
                {item}
              </button>
            ))}
          </div>
          <button
            type="button"
            className={autoRefresh ? "sd-live-toggle active" : "sd-live-toggle"}
            onClick={onToggleAutoRefresh}
            title="Automatically refresh from Firestore every 10 seconds"
          >
            <i />
            {autoRefresh ? "Auto-sync ON (10s)" : "Auto-sync OFF"}
          </button>
          <button type="button" className="sd-action-btn" onClick={onRefresh} disabled={loading}>
            {loading ? "Syncing…" : "↻ Sync"}
          </button>
        </div>
      </div>

      <div className="sd-kpi-strip">
        <div className="sd-kpi">
          <span>ESTIMATED DEMAND ({season})</span>
          <strong>{totals.demand.toFixed(0)} t</strong>
          <small>Across {rows.length} tracked crops</small>
        </div>
        <div className="sd-kpi">
          <span>PLANNED SUPPLY</span>
          <strong>{totals.supply.toFixed(1)} t</strong>
          <small>{totals.activeFarmers} active farmer commitments</small>
        </div>
        <div className="sd-kpi alert">
          <span>OVERSUPPLY ALERTS</span>
          <strong>{totals.oversupplied}</strong>
          <small>{totals.oversupplied > 0 ? "Supply exceeds demand" : "No oversupply detected"}</small>
        </div>
        <div className="sd-kpi opportunity">
          <span>OPEN OPPORTUNITIES</span>
          <strong>{totals.opportunities}</strong>
          <small>Crops with &gt;15% unmet demand</small>
        </div>
      </div>

      <div className="sd-legend-bar">
        <span>
          <i className="dot demand" /> Estimated Demand (t)
        </span>
        <span>
          <i className="dot supply-ok" /> Planned Supply — Opportunity
        </span>
        <span>
          <i className="dot supply-bal" /> Balanced
        </span>
        <span>
          <i className="dot supply-over" /> Oversupply Risk
        </span>
      </div>

      <div className="sd-chart-list">
        {visibleRows.map((row) => {
          const demandPct = Math.max(4, (row.estimatedDemand / maxTonnes) * 100);
          const supplyPct =
            row.plannedSupply > 0
              ? Math.max(3, (row.plannedSupply / maxTonnes) * 100)
              : 0;
          const badgeLabel =
            row.status === "oversupply"
              ? "Oversupply"
              : row.status === "balanced"
                ? "Balanced"
                : "Opportunity";

          return (
            <div className="sd-row" key={row.cropName}>
              <div className="sd-crop-meta">
                <strong>{row.cropName}</strong>
                <small>
                  {row.farmerCount > 0
                    ? `${row.farmerCount} ${row.farmerCount === 1 ? "farmer" : "farmers"} · ${row.plannedAreaHa} ha`
                    : "No active plans yet"}
                </small>
              </div>

              <div className="sd-bars">
                <div className="sd-bar-track" title={`Estimated demand: ${row.estimatedDemand} t`}>
                  <div className="sd-bar demand" style={{ width: `${demandPct}%` }} />
                  <span className="sd-bar-val">{row.estimatedDemand} t</span>
                </div>
                <div className="sd-bar-track" title={`Planned supply: ${row.plannedSupply} t`}>
                  <div
                    className={`sd-bar supply ${row.status}`}
                    style={{ width: `${supplyPct}%` }}
                  />
                  <span className="sd-bar-val">{row.plannedSupply} t</span>
                </div>
              </div>

              <div className="sd-status-col">
                <span className={`sd-badge ${row.status}`}>{badgeLabel}</span>
                <small className={row.gap < 0 ? "neg" : "pos"}>
                  {row.gap > 0 ? `+${row.gap}` : row.gap} t gap
                </small>
              </div>
            </div>
          );
        })}
      </div>

      <div className="sd-footer">
        <button type="button" className="sd-link-btn" onClick={() => setShowAll((v) => !v)}>
          {showAll ? "Show top 8 crops" : `Show all ${rows.length} crops`}
        </button>
        <button type="button" className="sd-link-btn" onClick={onOpenPlans}>
          Inspect individual crop plans →
        </button>
      </div>
    </section>
  );
}
