"""Build an interactive 3D NYC Mobility Command Center map from main_gold.fct_trips."""
# ruff: noqa: E501

from __future__ import annotations

import json
from pathlib import Path

import duckdb

DB_PATH = Path("data/warehouse.duckdb")
SHP_DIR = Path("data/bronze/taxi_zones_shp")
OUT_HTML = Path("dashboard/nyc_mobility_map.html")


HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <title>NYC Mobility Command Center // Gold Layer</title>
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <link href="https://unpkg.com/maplibre-gl@5/dist/maplibre-gl.css" rel="stylesheet" />
  <script src="https://unpkg.com/maplibre-gl@5/dist/maplibre-gl.js"></script>
  <style>
    :root {
      --bg: #050914;
      --panel: rgba(10, 16, 32, 0.84);
      --border: rgba(56, 189, 248, 0.25);
      --text: #e2e8f0;
      --muted: #94a3b8;
      --cyan: #22d3ee;
      --amber: #f59e0b;
      --coral: #fb7185;
      --emerald: #34d399;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      font-family: "Inter", "Segoe UI", system-ui, -apple-system, sans-serif;
      background: radial-gradient(circle at 50% 45%, #0c1730 0%, #050914 75%);
      color: var(--text);
      overflow: hidden;
      height: 100vh;
      width: 100vw;
    }
    #map { position: absolute; inset: 0; width: 100%; height: 100%; }

    /* Top HUD Bar */
    .hud-top {
      position: absolute;
      top: 16px;
      left: 16px;
      right: 16px;
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      z-index: 10;
      pointer-events: none;
    }
    .glass {
      background: var(--panel);
      backdrop-filter: blur(14px);
      -webkit-backdrop-filter: blur(14px);
      border: 1px solid var(--border);
      border-radius: 14px;
      box-shadow: 0 12px 35px rgba(0, 0, 0, 0.55);
      pointer-events: auto;
    }
    .brand {
      padding: 12px 18px;
      display: flex;
      flex-direction: column;
      gap: 3px;
    }
    .brand-title {
      font-size: 14px;
      font-weight: 800;
      letter-spacing: 0.12em;
      color: var(--cyan);
      display: flex;
      align-items: center;
      gap: 8px;
    }
    .pulse-dot {
      width: 8px;
      height: 8px;
      border-radius: 50%;
      background: var(--emerald);
      box-shadow: 0 0 10px var(--emerald);
    }
    .brand-sub {
      font-size: 11px;
      color: var(--muted);
      letter-spacing: 0.06em;
    }

    .kpi-strip {
      display: flex;
      gap: 18px;
      padding: 10px 18px;
    }
    .kpi { display: flex; flex-direction: column; gap: 2px; }
    .kpi-label { font-size: 10px; color: var(--muted); text-transform: uppercase; letter-spacing: 0.08em; }
    .kpi-val { font-size: 16px; font-weight: 700; color: #ffffff; }

    .controls {
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      padding: 8px;
      align-items: center;
    }
    .btn-group {
      display: flex;
      background: rgba(15, 23, 42, 0.9);
      border-radius: 10px;
      padding: 3px;
      border: 1px solid rgba(148, 163, 184, 0.15);
    }
    .btn {
      border: none;
      background: transparent;
      color: var(--muted);
      font-size: 12px;
      font-weight: 600;
      padding: 6px 11px;
      border-radius: 7px;
      cursor: pointer;
      transition: all 0.18s ease;
    }
    .btn:hover { color: #fff; }
    .btn.active {
      background: linear-gradient(135deg, #06b6d4, #2563eb);
      color: #fff;
      box-shadow: 0 0 14px rgba(34, 211, 238, 0.35);
    }

    /* Right Click-to-Inspect Drawer */
    .inspector {
      position: absolute;
      top: 96px;
      right: 16px;
      width: 360px;
      max-height: calc(100vh - 120px);
      overflow-y: auto;
      padding: 20px;
      z-index: 10;
      display: flex;
      flex-direction: column;
      gap: 14px;
      transition: transform 0.25s ease, opacity 0.25s ease;
    }
    .inspector.empty-hint {
      width: 310px;
      padding: 16px 18px;
    }
    .zone-header {
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      gap: 10px;
      border-bottom: 1px solid rgba(148, 163, 184, 0.15);
      padding-bottom: 12px;
    }
    .borough-badge {
      display: inline-block;
      font-size: 10px;
      font-weight: 700;
      letter-spacing: 0.08em;
      text-transform: uppercase;
      padding: 3px 8px;
      border-radius: 999px;
      background: rgba(34, 211, 238, 0.15);
      color: var(--cyan);
      border: 1px solid rgba(34, 211, 238, 0.35);
      margin-bottom: 6px;
    }
    .zone-name { font-size: 20px; font-weight: 800; line-height: 1.2; color: #fff; }
    .rank-badge {
      background: linear-gradient(135deg, #f59e0b, #ef4444);
      color: #fff;
      font-size: 12px;
      font-weight: 800;
      padding: 5px 10px;
      border-radius: 10px;
      white-space: nowrap;
    }
    .grid-2 {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 10px;
    }
    .stat-card {
      background: rgba(15, 23, 42, 0.72);
      border: 1px solid rgba(148, 163, 184, 0.14);
      border-radius: 10px;
      padding: 10px 12px;
    }
    .stat-card .lbl { font-size: 10px; color: var(--muted); text-transform: uppercase; letter-spacing: 0.06em; }
    .stat-card .val { font-size: 17px; font-weight: 700; color: #fff; margin-top: 3px; }
    .section-title {
      font-size: 11px;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.08em;
      color: var(--cyan);
      margin-bottom: 8px;
    }
    .weather-box {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 10px;
    }
    .weather-pill {
      border-radius: 10px;
      padding: 10px;
      background: rgba(15, 23, 42, 0.72);
      border: 1px solid rgba(148, 163, 184, 0.14);
    }
    .weather-pill.rain { border-color: rgba(56, 189, 248, 0.35); }
    .weather-pill.clear { border-color: rgba(245, 158, 11, 0.35); }
    .w-head { font-size: 11px; font-weight: 700; margin-bottom: 4px; }
    .w-sub { font-size: 12px; color: #cbd5e1; line-height: 1.45; }

    .dest-list { display: flex; flex-direction: column; gap: 8px; }
    .dest-item { display: flex; flex-direction: column; gap: 4px; }
    .dest-row { display: flex; justify-content: space-between; font-size: 12px; }
    .dest-bar-bg {
      height: 6px;
      border-radius: 999px;
      background: rgba(148, 163, 184, 0.15);
      overflow: hidden;
    }
    .dest-bar-fill {
      height: 100%;
      border-radius: 999px;
      background: linear-gradient(90deg, #22d3ee, #3b82f6);
    }

    /* Bottom-Left Legend */
    .legend {
      position: absolute;
      bottom: 20px;
      left: 16px;
      padding: 12px 16px;
      z-index: 10;
      width: 270px;
    }
    .legend-title { font-size: 11px; font-weight: 700; letter-spacing: 0.07em; color: #fff; margin-bottom: 8px; }
    .legend-bar {
      height: 10px;
      border-radius: 999px;
      background: linear-gradient(90deg, #0f172a 0%, #0284c7 30%, #22d3ee 55%, #f59e0b 80%, #f43f5e 100%);
      margin-bottom: 6px;
    }
    .legend-labels {
      display: flex;
      justify-content: space-between;
      font-size: 10px;
      color: #cbd5e1;
      font-weight: 600;
    }

    /* Floating Hover Tooltip */
    .hover-tip {
      position: absolute;
      pointer-events: none;
      z-index: 20;
      padding: 8px 12px;
      font-size: 12px;
      background: rgba(5, 9, 20, 0.94);
      border: 1px solid rgba(34, 211, 238, 0.5);
      border-radius: 9px;
      color: #fff;
      box-shadow: 0 8px 24px rgba(0, 0, 0, 0.6);
      display: none;
    }
    .close-btn {
      background: transparent;
      border: none;
      color: var(--muted);
      font-size: 18px;
      cursor: pointer;
      line-height: 1;
    }
    .close-btn:hover { color: #fff; }
  </style>
</head>
<body>
  <div id="map"></div>

  <div class="hud-top">
    <div class="glass brand">
      <div class="brand-title"><span class="pulse-dot"></span> NYC MOBILITY // GOLD LAYER</div>
      <div class="brand-sub">JAN 2025 &bull; DUCKDB + DBT STAR SCHEMA &bull; CLICK ANY ZONE TO INSPECT</div>
    </div>

    <div class="glass kpi-strip" id="city-kpis"></div>

    <div class="glass controls">
      <div class="btn-group" id="mode-group">
        <button class="btn active" data-mode="3d">3D Towers</button>
        <button class="btn" data-mode="2d">2D Map</button>
        <button class="btn" data-mode="heat">Heatmap</button>
      </div>
      <div class="btn-group" id="weather-group">
        <button class="btn active" data-weather="all">All Weather</button>
        <button class="btn" data-weather="clear">Clear</button>
        <button class="btn" data-weather="rain">Rain / Snow</button>
      </div>
    </div>
  </div>

  <div class="glass inspector empty-hint" id="inspector">
    <div style="font-size:13px;font-weight:700;color:#22d3ee;">Interactive Zone Explorer</div>
    <div style="font-size:12px;color:#cbd5e1;line-height:1.5;">
      Drag to rotate in <b>3D</b>, scroll to zoom, and <b>click any NYC neighborhood</b> to inspect its pickup rank, revenue, weather impact, and top destinations.
    </div>
  </div>

  <div class="glass legend">
    <div class="legend-title" id="legend-title">JAN 2025 PICKUPS (ALL WEATHER)</div>
    <div class="legend-bar"></div>
    <div class="legend-labels">
      <span>0</span>
      <span id="legend-mid">75,000</span>
      <span id="legend-max">160,000+</span>
    </div>
  </div>

  <div class="hover-tip" id="hover-tip"></div>

  <script>
    const ZONES_GEOJSON = __ZONES_GEOJSON__;
    const CENTROIDS_GEOJSON = __CENTROIDS_GEOJSON__;
    const CITY_KPIS = __CITY_KPIS__;

    const fmtNum = (n) => Number(n || 0).toLocaleString("en-US");
    const fmtMoney = (n) => "$" + Number(n || 0).toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 });

    // Render city-wide KPIs
    document.getElementById("city-kpis").innerHTML = `
      <div class="kpi"><span class="kpi-label">Gold Trips</span><span class="kpi-val">${fmtNum(CITY_KPIS.total_trips)}</span></div>
      <div class="kpi"><span class="kpi-label">Total Revenue</span><span class="kpi-val">$${(CITY_KPIS.total_revenue / 1e6).toFixed(1)}M</span></div>
      <div class="kpi"><span class="kpi-label">Avg Fare</span><span class="kpi-val">${fmtMoney(CITY_KPIS.avg_total)}</span></div>
      <div class="kpi"><span class="kpi-label">Rain/Snow Trips</span><span class="kpi-val">${fmtNum(CITY_KPIS.rain_trips)}</span></div>
    `;

    let currentMode = "3d";
    let currentWeather = "all";
    let selectedFeatureId = null;

    const map = new maplibregl.Map({
      container: "map",
      style: "https://tiles.openfreemap.org/styles/dark",
      center: [-73.975, 40.735],
      zoom: 10.8,
      pitch: 48,
      bearing: -18,
      antialias: true,
    });

    map.addControl(new maplibregl.NavigationControl(), "bottom-right");

    function getColorExpression(prop, maxVal) {
      return [
        "interpolate",
        ["linear"],
        ["coalesce", ["get", prop], 0],
        0, "#0f172a",
        maxVal * 0.08, "#0369a1",
        maxVal * 0.25, "#06b6d4",
        maxVal * 0.55, "#f59e0b",
        maxVal, "#f43f5e"
      ];
    }

    function getHeightExpression(prop, maxVal) {
      return [
        "interpolate",
        ["linear"],
        ["coalesce", ["get", prop], 0],
        0, 15,
        maxVal, 4200
      ];
    }

    function getWeatherConfig() {
      if (currentWeather === "clear") {
        return { prop: "clear_trips", max: 145000, label: "JAN 2025 PICKUPS (CLEAR WEATHER)" };
      }
      if (currentWeather === "rain") {
        return { prop: "rain_trips", max: 12000, label: "JAN 2025 PICKUPS (RAIN / SNOW)" };
      }
      return { prop: "all_trips", max: 160000, label: "JAN 2025 PICKUPS (ALL WEATHER)" };
    }

    function updateLayers() {
      const cfg = getWeatherConfig();
      document.getElementById("legend-title").textContent = cfg.label;
      document.getElementById("legend-mid").textContent = fmtNum(Math.round(cfg.max / 2));
      document.getElementById("legend-max").textContent = fmtNum(cfg.max) + "+";

      if (map.getLayer("zones-3d")) {
        map.setPaintProperty("zones-3d", "fill-extrusion-color", getColorExpression(cfg.prop, cfg.max));
        map.setPaintProperty("zones-3d", "fill-extrusion-height", getHeightExpression(cfg.prop, cfg.max));
        map.setLayoutProperty("zones-3d", "visibility", currentMode === "3d" ? "visible" : "none");
      }
      if (map.getLayer("zones-2d")) {
        map.setPaintProperty("zones-2d", "fill-color", getColorExpression(cfg.prop, cfg.max));
        map.setLayoutProperty("zones-2d", "visibility", currentMode === "2d" ? "visible" : "none");
      }
      if (map.getLayer("zones-heat")) {
        map.setPaintProperty("zones-heat", "heatmap-weight", [
          "interpolate", ["linear"], ["coalesce", ["get", cfg.prop], 0],
          0, 0,
          cfg.max, 1
        ]);
        map.setLayoutProperty("zones-heat", "visibility", currentMode === "heat" ? "visible" : "none");
      }
    }

    function renderInspector(props) {
      const panel = document.getElementById("inspector");
      panel.classList.remove("empty-hint");

      const topDests = JSON.parse(props.top_dropoffs || "[]");
      const maxDest = topDests.length ? topDests[0].trips : 1;

      const destHtml = topDests.length
        ? topDests.map((d) => `
            <div class="dest-item">
              <div class="dest-row">
                <span>${d.dropoff_zone} <span style="color:#94a3b8;">(${d.dropoff_borough})</span></span>
                <b>${fmtNum(d.trips)}</b>
              </div>
              <div class="dest-bar-bg">
                <div class="dest-bar-fill" style="width:${Math.max(8, Math.round((d.trips / maxDest) * 100))}%"></div>
              </div>
            </div>
          `).join("")
        : `<div style="font-size:12px;color:#94a3b8;">No trip records for this zone.</div>`;

      panel.innerHTML = `
        <div class="zone-header">
          <div>
            <span class="borough-badge">${props.borough} &bull; ID ${props.location_id}</span>
            <div class="zone-name">${props.zone}</div>
          </div>
          <div style="display:flex;align-items:center;gap:8px;">
            <span class="rank-badge">#${props.city_rank || "-"}</span>
            <button class="close-btn" title="Close" onclick="resetInspector()">&times;</button>
          </div>
        </div>

        <div class="grid-2">
          <div class="stat-card">
            <div class="lbl">Total Pickups</div>
            <div class="val" style="color:#22d3ee;">${fmtNum(props.all_trips)}</div>
          </div>
          <div class="stat-card">
            <div class="lbl">Zone Revenue</div>
            <div class="val" style="color:#34d399;">$${fmtNum(props.total_revenue)}</div>
          </div>
          <div class="stat-card">
            <div class="lbl">Avg Total Fare</div>
            <div class="val">${fmtMoney(props.avg_total)}</div>
          </div>
          <div class="stat-card">
            <div class="lbl">Avg Tip</div>
            <div class="val">${fmtMoney(props.avg_tip)}</div>
          </div>
          <div class="stat-card">
            <div class="lbl">Avg Distance</div>
            <div class="val">${Number(props.avg_distance || 0).toFixed(2)} mi</div>
          </div>
          <div class="stat-card">
            <div class="lbl">Avg Duration</div>
            <div class="val">${Number(props.avg_duration || 0).toFixed(1)} min</div>
          </div>
        </div>

        <div>
          <div class="section-title">Weather Impact in This Zone</div>
          <div class="weather-box">
            <div class="weather-pill clear">
              <div class="w-head" style="color:#fbbf24;">Clear Hours</div>
              <div class="w-sub"><b>${fmtNum(props.clear_trips)}</b> trips<br/>Avg ${fmtMoney(props.clear_avg_total)}</div>
            </div>
            <div class="weather-pill rain">
              <div class="w-head" style="color:#38bdf8;">Rain / Snow</div>
              <div class="w-sub"><b>${fmtNum(props.rain_trips)}</b> trips<br/>Avg ${fmtMoney(props.rain_avg_total)}</div>
            </div>
          </div>
        </div>

        <div>
          <div class="section-title">Top 3 Dropoff Destinations</div>
          <div class="dest-list">${destHtml}</div>
        </div>
      `;
    }

    window.resetInspector = function () {
      if (selectedFeatureId !== null) {
        map.setFeatureState({ source: "zones", id: selectedFeatureId }, { selected: false });
        selectedFeatureId = null;
      }
      const panel = document.getElementById("inspector");
      panel.classList.add("empty-hint");
      panel.innerHTML = `
        <div style="font-size:13px;font-weight:700;color:#22d3ee;">Interactive Zone Explorer</div>
        <div style="font-size:12px;color:#cbd5e1;line-height:1.5;">
          Drag to rotate in <b>3D</b>, scroll to zoom, and <b>click any NYC neighborhood</b> to inspect its pickup rank, revenue, weather impact, and top destinations.
        </div>
      `;
    };

    map.on("load", () => {
      map.addSource("zones", {
        type: "geojson",
        data: ZONES_GEOJSON,
        promoteId: "feature_id",
      });

      map.addSource("centroids", {
        type: "geojson",
        data: CENTROIDS_GEOJSON,
      });

      const cfg = getWeatherConfig();

      map.addLayer({
        id: "zones-3d",
        type: "fill-extrusion",
        source: "zones",
        paint: {
          "fill-extrusion-color": getColorExpression(cfg.prop, cfg.max),
          "fill-extrusion-height": getHeightExpression(cfg.prop, cfg.max),
          "fill-extrusion-opacity": 0.88,
          "fill-extrusion-base": 0,
        },
      });

      map.addLayer({
        id: "zones-2d",
        type: "fill",
        source: "zones",
        layout: { visibility: "none" },
        paint: {
          "fill-color": getColorExpression(cfg.prop, cfg.max),
          "fill-opacity": 0.78,
        },
      });

      map.addLayer({
        id: "zones-outline",
        type: "line",
        source: "zones",
        paint: {
          "line-color": [
            "case",
            ["boolean", ["feature-state", "selected"], false], "#ffffff",
            ["boolean", ["feature-state", "hover"], false], "#22d3ee",
            "rgba(56, 189, 248, 0.35)"
          ],
          "line-width": [
            "case",
            ["boolean", ["feature-state", "selected"], false], 2.5,
            ["boolean", ["feature-state", "hover"], false], 1.8,
            0.7
          ],
        },
      });

      map.addLayer({
        id: "zones-heat",
        type: "heatmap",
        source: "centroids",
        layout: { visibility: "none" },
        paint: {
          "heatmap-weight": [
            "interpolate", ["linear"], ["coalesce", ["get", cfg.prop], 0],
            0, 0,
            cfg.max, 1
          ],
          "heatmap-intensity": 1.6,
          "heatmap-radius": ["interpolate", ["linear"], ["zoom"], 9, 22, 13, 45],
          "heatmap-opacity": 0.88,
          "heatmap-color": [
            "interpolate", ["linear"], ["heatmap-density"],
            0, "rgba(0,0,0,0)",
            0.2, "#0284c7",
            0.45, "#22d3ee",
            0.7, "#facc15",
            1, "#f43f5e"
          ],
        },
      });

      // Hover & click interactions for both 3D and 2D layers
      let hoveredId = null;
      const tip = document.getElementById("hover-tip");

      ["zones-3d", "zones-2d"].forEach((layerId) => {
        map.on("mousemove", layerId, (e) => {
          map.getCanvas().style.cursor = "pointer";
          const f = e.features[0];
          const fid = f.properties.feature_id;
          if (hoveredId !== null && hoveredId !== fid) {
            map.setFeatureState({ source: "zones", id: hoveredId }, { hover: false });
          }
          hoveredId = fid;
          map.setFeatureState({ source: "zones", id: hoveredId }, { hover: true });

          const activeCfg = getWeatherConfig();
          const count = f.properties[activeCfg.prop] || 0;
          tip.style.display = "block";
          tip.style.left = `${e.point.x + 14}px`;
          tip.style.top = `${e.point.y + 14}px`;
          tip.innerHTML = `<b>${f.properties.zone}</b> <span style="color:#94a3b8;">(${f.properties.borough})</span><br/><span style="color:#22d3ee;">${fmtNum(count)} pickups</span>`;
        });

        map.on("mouseleave", layerId, () => {
          map.getCanvas().style.cursor = "";
          if (hoveredId !== null) {
            map.setFeatureState({ source: "zones", id: hoveredId }, { hover: false });
            hoveredId = null;
          }
          tip.style.display = "none";
        });

        map.on("click", layerId, (e) => {
          const f = e.features[0];
          const fid = f.properties.feature_id;
          if (selectedFeatureId !== null) {
            map.setFeatureState({ source: "zones", id: selectedFeatureId }, { selected: false });
          }
          selectedFeatureId = fid;
          map.setFeatureState({ source: "zones", id: selectedFeatureId }, { selected: true });
          renderInspector(f.properties);
        });
      });
    });

    // Mode buttons
    document.querySelectorAll("#mode-group .btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        document.querySelectorAll("#mode-group .btn").forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
        currentMode = btn.dataset.mode;
        if (currentMode === "3d") {
          map.easeTo({ pitch: 48, bearing: -18, duration: 700 });
        } else {
          map.easeTo({ pitch: 0, bearing: 0, duration: 700 });
        }
        updateLayers();
      });
    });

    // Weather filter buttons
    document.querySelectorAll("#weather-group .btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        document.querySelectorAll("#weather-group .btn").forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
        currentWeather = btn.dataset.weather;
        updateLayers();
      });
    });
  </script>
</body>
</html>
"""


def main() -> None:
    if not DB_PATH.exists():
        raise FileNotFoundError(f"Warehouse not found at {DB_PATH}. Run run_pipeline.py first.")
    shp_matches = list(SHP_DIR.rglob("taxi_zones.shp"))
    if not shp_matches:
        raise FileNotFoundError(
            f"Shapefile not found under {SHP_DIR}. Run download_zone_shapes.py first."
        )
    shp_path = shp_matches[0]

    con = duckdb.connect(DB_PATH.as_posix(), read_only=True)

    # 1. City-wide KPIs
    kpis_row = con.execute(
        """
        SELECT
            COUNT(*) AS total_trips,
            ROUND(SUM(total_amount), 0) AS total_revenue,
            ROUND(AVG(total_amount), 2) AS avg_total,
            COUNT(*) FILTER (WHERE COALESCE(is_precipitating, FALSE)) AS rain_trips
        FROM main_gold.fct_trips
        """
    ).fetchall()[0]
    city_kpis = {
        "total_trips": int(kpis_row[0]),
        "total_revenue": float(kpis_row[1]),
        "avg_total": float(kpis_row[2]),
        "rain_trips": int(kpis_row[3]),
    }

    # 2. Per-zone metrics from Gold fact table
    zone_rows = con.execute(
        """
        SELECT
            pickup_location_id AS location_id,
            COUNT(*) AS all_trips,
            ROUND(SUM(total_amount), 0) AS total_revenue,
            ROUND(AVG(total_amount), 2) AS avg_total,
            ROUND(AVG(tip_amount), 2) AS avg_tip,
            ROUND(AVG(trip_distance), 2) AS avg_distance,
            ROUND(AVG(trip_duration_minutes), 1) AS avg_duration,
            COUNT(*) FILTER (WHERE NOT COALESCE(is_precipitating, FALSE)) AS clear_trips,
            ROUND(AVG(total_amount) FILTER (WHERE NOT COALESCE(is_precipitating, FALSE)), 2) AS clear_avg_total,
            COUNT(*) FILTER (WHERE COALESCE(is_precipitating, FALSE)) AS rain_trips,
            ROUND(AVG(total_amount) FILTER (WHERE COALESCE(is_precipitating, FALSE)), 2) AS rain_avg_total,
            RANK() OVER (ORDER BY COUNT(*) DESC) AS city_rank
        FROM main_gold.fct_trips
        GROUP BY pickup_location_id
        """
    ).fetchall()

    zone_stats = {}
    for r in zone_rows:
        zone_stats[int(r[0])] = {
            "all_trips": int(r[1]),
            "total_revenue": float(r[2] or 0),
            "avg_total": float(r[3] or 0),
            "avg_tip": float(r[4] or 0),
            "avg_distance": float(r[5] or 0),
            "avg_duration": float(r[6] or 0),
            "clear_trips": int(r[7] or 0),
            "clear_avg_total": float(r[8] or 0),
            "rain_trips": int(r[9] or 0),
            "rain_avg_total": float(r[10] or 0),
            "city_rank": int(r[11]),
        }

    # 3. Top 3 dropoff destinations per pickup zone
    dest_rows = con.execute(
        """
        WITH pairs AS (
            SELECT
                pickup_location_id,
                COALESCE(dropoff_zone, 'Unknown') AS dropoff_zone,
                COALESCE(dropoff_borough, '') AS dropoff_borough,
                COUNT(*) AS trips
            FROM main_gold.fct_trips
            GROUP BY pickup_location_id, dropoff_zone, dropoff_borough
        ),
        ranked AS (
            SELECT
                *,
                ROW_NUMBER() OVER (PARTITION BY pickup_location_id ORDER BY trips DESC) AS rn
            FROM pairs
        )
        SELECT pickup_location_id, dropoff_zone, dropoff_borough, trips
        FROM ranked
        WHERE rn <= 3
        ORDER BY pickup_location_id, rn
        """
    ).fetchall()

    top_dropoffs: dict[int, list[dict]] = {}
    for pu_id, dz, db, trips in dest_rows:
        top_dropoffs.setdefault(int(pu_id), []).append(
            {"dropoff_zone": dz, "dropoff_borough": db, "trips": int(trips)}
        )
    con.close()

    # 4. Load & convert NYC zone shapefile polygons via DuckDB spatial
    geo_con = duckdb.connect()
    try:
        geo_con.execute("LOAD spatial;")
    except duckdb.Error:
        geo_con.execute("INSTALL spatial;")
        geo_con.execute("LOAD spatial;")
    geo_con.execute("SET geometry_always_xy = true;")
    shp_rows = geo_con.execute(
        f"""
        SELECT
            CAST(LocationID AS INTEGER) AS location_id,
            zone,
            borough,
            ST_AsGeoJSON(ST_Transform(geom, 'EPSG:2263', 'EPSG:4326')) AS geojson,
            ST_X(ST_Centroid(ST_Transform(geom, 'EPSG:2263', 'EPSG:4326'))) AS lon,
            ST_Y(ST_Centroid(ST_Transform(geom, 'EPSG:2263', 'EPSG:4326'))) AS lat
        FROM ST_Read('{shp_path.as_posix()}')
        """
    ).fetchall()
    geo_con.close()

    zone_features = []
    centroid_features = []
    for idx, (loc_id, zone_name, borough, geojson_str, lon, lat) in enumerate(shp_rows):
        stats = zone_stats.get(
            loc_id,
            {
                "all_trips": 0,
                "total_revenue": 0.0,
                "avg_total": 0.0,
                "avg_tip": 0.0,
                "avg_distance": 0.0,
                "avg_duration": 0.0,
                "clear_trips": 0,
                "clear_avg_total": 0.0,
                "rain_trips": 0,
                "rain_avg_total": 0.0,
                "city_rank": None,
            },
        )
        props = {
            "feature_id": idx,
            "location_id": loc_id,
            "zone": zone_name,
            "borough": borough,
            "top_dropoffs": json.dumps(top_dropoffs.get(loc_id, [])),
            **stats,
        }
        zone_features.append(
            {
                "type": "Feature",
                "geometry": json.loads(geojson_str),
                "properties": props,
            }
        )
        centroid_features.append(
            {
                "type": "Feature",
                "geometry": {"type": "Point", "coordinates": [lon, lat]},
                "properties": {
                    "all_trips": stats["all_trips"],
                    "clear_trips": stats["clear_trips"],
                    "rain_trips": stats["rain_trips"],
                },
            }
        )

    zones_fc = {"type": "FeatureCollection", "features": zone_features}
    centroids_fc = {"type": "FeatureCollection", "features": centroid_features}

    html = (
        HTML_TEMPLATE.replace("__ZONES_GEOJSON__", json.dumps(zones_fc))
        .replace("__CENTROIDS_GEOJSON__", json.dumps(centroids_fc))
        .replace("__CITY_KPIS__", json.dumps(city_kpis))
    )

    OUT_HTML.parent.mkdir(parents=True, exist_ok=True)
    OUT_HTML.write_text(html, encoding="utf-8")
    print(f"Map generated! Open it in your browser: {OUT_HTML.resolve()}")


if __name__ == "__main__":
    main()
