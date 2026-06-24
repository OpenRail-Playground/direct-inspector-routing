// ============================================
// Streckenplaner - Trip Planning Application
// ============================================

// SERVER_STATIONS is injected by Flask in the HTML file

const austriaPaths = ["M 788.4,172.0 L 793.3,173.4 L 793.5,178.8 L 797.3,182.5 L 798.0,178.4 L 800.4,179.1 L 801.8,180.2 L 800.9,182.9 L 805.4,185.2 L 804.2,204.8 L 808.6,207.7 L 808.6,213.5 L 801.7,208.2 L 793.1,212.9 L 793.1,216.9 L 780.6,212.9 L 779.3,217.0 L 774.5,213.8 L 768.9,216.1 L 771.1,214.2 L 764.8,205.6 L 767.6,198.7 L 765.1,194.0 L 767.7,184.9 L 773.1,190.3 L 776.9,183.3 L 786.6,179.5 L 788.4,172.0 Z", "M 381.3,436.0 L 382.2,442.8 L 404.1,448.0 L 405.9,454.0 L 419.3,462.0 L 419.9,459.1 L 438.8,453.7 L 437.8,448.9 L 441.9,443.9 L 453.4,444.4 L 456.3,449.6 L 462.3,447.3 L 475.5,453.4 L 482.0,452.7 L 483.3,456.2 L 488.4,456.9 L 488.9,464.2 L 495.4,467.3 L 498.4,477.3 L 505.5,485.0 L 516.4,478.0 L 516.8,474.2 L 522.4,471.1 L 523.9,463.9 L 527.8,464.0 L 536.1,455.5 L 537.0,451.2 L 540.4,453.3 L 544.9,447.9 L 548.4,459.3 L 562.9,459.4 L 564.8,462.0 L 565.2,469.3 L 570.1,464.8 L 572.5,466.0 L 573.4,462.0 L 578.3,459.0 L 579.7,462.7 L 587.4,462.2 L 590.7,465.3 L 592.1,461.8 L 616.1,454.4 L 620.7,462.5 L 629.7,468.8 L 636.5,484.8 L 634.4,491.6 L 635.6,499.4 L 630.8,512.6 L 636.7,515.8 L 638.4,524.0 L 635.9,537.7 L 639.0,537.9 L 640.7,542.0 L 635.3,544.5 L 631.2,553.0 L 628.6,546.2 L 624.9,548.9 L 624.3,552.8 L 620.1,551.0 L 615.7,559.5 L 613.2,573.6 L 604.7,574.5 L 603.2,577.7 L 601.7,575.7 L 600.0,583.7 L 588.5,589.6 L 587.0,601.9 L 585.1,603.9 L 580.3,592.3 L 575.6,594.8 L 571.5,592.6 L 570.7,588.3 L 566.9,587.9 L 556.8,591.1 L 553.8,588.1 L 539.5,589.8 L 535.8,580.8 L 526.8,577.2 L 523.0,579.8 L 512.5,571.0 L 499.9,574.1 L 468.3,564.8 L 467.2,561.0 L 458.2,562.7 L 452.5,558.1 L 446.8,563.9 L 437.7,564.0 L 429.9,556.0 L 420.9,553.3 L 393.1,551.7 L 393.0,547.4 L 386.2,543.1 L 381.3,545.8 L 376.8,540.8 L 377.1,530.6 L 380.2,530.7 L 379.2,523.5 L 388.5,519.1 L 393.6,520.4 L 400.0,514.3 L 403.7,517.1 L 407.1,509.4 L 393.5,495.6 L 393.2,484.7 L 382.9,473.8 L 380.9,465.7 L 385.8,456.0 L 379.8,455.3 L 377.8,448.7 L 373.0,442.7 L 374.8,440.7 L 374.1,437.7 L 381.3,436.0 Z"];

// ============================================
// LOGIN FLOW
// ============================================

document.getElementById("loginBtn").addEventListener("click", handleLogin);
document.getElementById("loginPassword").addEventListener("keydown", (e) => {
  if (e.key === "Enter") handleLogin();
});

function handleLogin() {
  const nameInput = document.getElementById("loginName");
  const passInput = document.getElementById("loginPassword");
  const errorEl = document.getElementById("loginError");

  const name = nameInput.value.trim();
  const pass = passInput.value.trim();

  if (!name || !pass) {
    errorEl.textContent = "Please enter both a name and a password.";
    return;
  }
  errorEl.textContent = "";

  // Set user avatar and name
  const initials = name
    .split(/\s+/)
    .map((p) => p[0])
    .slice(0, 2)
    .join("")
    .toUpperCase();
  document.getElementById("userAvatar").textContent = initials;
  document.getElementById("userName").textContent = name;

  // Switch screens
  document.getElementById("loginScreen").style.display = "none";
  document.getElementById("appScreen").style.display = "flex";
}

// ============================================
// STATION & DATE SETUP
// ============================================

const stations = SERVER_STATIONS;
const fromSel = document.getElementById("fromStation");
const toSel = document.getElementById("toStation");
const travelDateInput = document.getElementById("travelDate");

// Initialize date & time inputs
travelDateInput.value = "2026-07-01";
document.getElementById("startTime").value = "10:00";
document.getElementById("endTime").value = "18:00";

// Populate station dropdowns
if (stations) {
  stations.forEach((s) => {
    fromSel.innerHTML += `<option value="${s}">${s}</option>`;
    toSel.innerHTML += `<option value="${s}">${s}</option>`;
  });
}

const defaultStation = "Villach Hauptbahnhof";
if (stations && !stations.includes(defaultStation)) {
  fromSel.innerHTML = `<option value="${defaultStation}">${defaultStation}</option>` + fromSel.innerHTML;
  toSel.innerHTML = `<option value="${defaultStation}">${defaultStation}</option>` + toSel.innerHTML;
}
fromSel.value = defaultStation;
toSel.value = defaultStation;

// ============================================
// SWAP STATIONS
// ============================================

document.getElementById("swapBtn").addEventListener("click", () => {
  const temp = fromSel.value;
  fromSel.value = toSel.value;
  toSel.value = temp;
});

// ============================================
// SEARCH FUNCTIONALITY
// ============================================

const searchBtn = document.getElementById("searchBtn");
const emptyState = document.getElementById("empty");
const resultEl = document.getElementById("result");
const boardEl = document.getElementById("board");
const summaryEl = document.getElementById("summary");

let lastPath = null;

searchBtn.addEventListener("click", handleSearch);

function handleSearch() {
  const from = fromSel.value;
  const to = toSel.value;

  emptyState.style.display = "none";
  resultEl.style.display = "block";

  setSearchLoading(true);

  fetch("/api/search", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      from,
      to,
      date: travelDateInput.value,
      start_time: document.getElementById("startTime").value,
      end_time: document.getElementById("endTime").value,
    }),
  })
    .then((r) => r.json())
    .then((data) => {
      if (data.status !== "ok") {
        displayErrorResult(data.message || "Unknown server error.");
        return;
      }

      const legs = buildLegsFromPreview(data.route_preview || []);

      if (!legs.length) {
        displayNoConnectionResult();
        return;
      }

      displaySearchResults(legs, from, to);
    })
    .catch((err) => {
      displayErrorResult(err?.message || "Could not reach server.");
    })
    .finally(() => {
      setSearchLoading(false);
    });
}

function setSearchLoading(isLoading) {
  searchBtn.classList.toggle("loading", isLoading);
  searchBtn.disabled = isLoading;
  searchBtn.setAttribute("aria-busy", isLoading ? "true" : "false");
  const label = searchBtn.querySelector(".search-label");
  if (label) {
    label.textContent = isLoading ? "Searching..." : "Find best trip";
  }
}

function displayErrorResult(message) {
  boardEl.innerHTML = `<div class="empty-state" style="padding:18px 4px;">
    <div class="icon">🚧</div>
    <h4 style="color:#F2EEE3;">Route calculation failed</h4>
    <p style="color:#9c9282;">${message}</p>
  </div>`;
  summaryEl.innerHTML = "";
  lastPath = null;
  renderMap(null);
}

function displayNoConnectionResult() {
  boardEl.innerHTML = `<div class="empty-state" style="padding:18px 4px;">
    <div class="icon">🚧</div>
    <h4 style="color:#F2EEE3;">No connection found</h4>
    <p style="color:#9c9282;">No feasible trip between these stations in that time window. Try widening it.</p>
  </div>`;
  summaryEl.innerHTML = "";
  lastPath = null;
  renderMap(null);
}

function displaySearchResults(legs, from, to) {
  const firstDep = legs[0].dep;
  const finalArr = legs[legs.length - 1].arr;
  const totalTravel = Math.max(0, toMinutes(finalArr) - toMinutes(firstDep));

  // Log weights for debugging
  console.log("Legs with weights:", legs.map(leg => ({ train: leg.train, weight: leg.weight, type: typeof leg.weight })));

  boardEl.innerHTML = `
    <div class="board-head">
      <span class="label">${from === to ? `${from} &middot; round trip` : `${from} → ${to}`}</span>
      <span class="score">ARRIVES ${finalArr}</span>
    </div>
    ${legs.map((leg, i) => renderLegHTML(leg, i)).join("")}
  `;

  summaryEl.innerHTML = `
    <div class="pill"><div class="v">${legs.length}</div><div class="k">Legs</div></div>
    <div class="pill"><div class="v">${Math.floor(totalTravel / 60)}h${String(totalTravel % 60).padStart(2, "0")}</div><div class="k">Total time</div></div>
    <div class="pill"><div class="v">${travelDateInput.value || "-"}</div><div class="k">Date</div></div>
    <div class="pill"><div class="v">${firstDep}&#8211;${finalArr}</div><div class="k">Window</div></div>
  `;

  lastPath = legs;
  renderMap(lastPath);
}

function renderLegHTML(leg, i) {
  const intermediate = leg.stops || [];
  const showWeight = leg.weight !== null && leg.weight !== undefined && leg.weight >= 10;
  
  return `
    <div class="leg-wrap">
      <div class="leg">
        <div class="time dep">${leg.dep}</div>
        <div class="mid">
          <div class="stations">${leg.from} → ${leg.to}</div>
          <div class="train">
            <svg class="track-icon" viewBox="0 0 24 24" fill="none" stroke="#F4A300" stroke-width="2"><rect x="5" y="6" width="14" height="10" rx="2"/><circle cx="9" cy="18" r="1.4" fill="#F4A300"/><circle cx="15" cy="18" r="1.4" fill="#F4A300"/></svg>
            <span class="train-number">${leg.train}</span>
            ${showWeight ? '<span class="weight-badge" title="Weight ' + leg.weight + '">!</span>' : ""}
          </div>
        </div>
        <div class="time arr">${leg.arr}</div>
      </div>
      ${
        intermediate.length
          ? `
        <div class="stops-toggle" onclick="toggleStops(${i})">
          <span class="chevron"></span>
          <span id="stopsLabel${i}">${intermediate.length} intermediate stop${intermediate.length > 1 ? "s" : ""}</span>
        </div>
        <div class="stops-detail" id="stopsDetail${i}">
          ${intermediate.map((stop) => `
            <div class="stop-row">
              <span class="dot"></span>
              <span class="stime">${stop.arr || stop.dep}</span>
              <span class="sname">${stop.name}</span>
            </div>
          `).join("")}
        </div>
      `
          : `
        <div class="stops-toggle" style="cursor:default;">
          <span id="stopsLabel${i}">Direct &middot; no intermediate stops</span>
        </div>
      `
      }
    </div>
  `;
}

// ============================================
// UTILITY FUNCTIONS
// ============================================

function toMinutes(hhmm) {
  const [h, m] = hhmm.split(":").map(Number);
  return h * 60 + m;
}

function minutesToLabel(m) {
  const h = String(Math.floor(m / 60)).padStart(2, "0");
  const mm = String(m % 60).padStart(2, "0");
  return `${h}:${mm}`;
}

function formatServerTime(value) {
  if (!value) return "";
  const match = String(value).match(/(\d{1,2}):(\d{2}):(\d{2})/);
  if (!match) return "";
  return `${match[1].padStart(2, "0")}:${match[2]}`;
}

function buildLegsFromPreview(rows) {
  const groups = new Map();

  rows.forEach((row) => {
    const trip = row.trip_short_name;
    if (!trip || trip.startsWith("inspector_")) return;
    if (!groups.has(trip)) groups.set(trip, []);
    groups.get(trip).push(row);
  });

  const legs = [];
  groups.forEach((tripRows, tripName) => {
    if (!tripRows.length) return;

    const stops = tripRows.map((r) => ({
      name: r.stop_name,
      arr: formatServerTime(r.arrival_time),
      dep: formatServerTime(r.departure_time),
    }));

    // Parse weights more robustly
    const numericWeights = tripRows
      .map((r) => {
        if (r.weight === null || r.weight === undefined) return NaN;
        const num = parseFloat(r.weight);
        return isNaN(num) ? NaN : num;
      })
      .filter((value) => Number.isFinite(value));
    
    const legWeight = numericWeights.length ? Math.max(...numericWeights) : null;

    const first = stops[0];
    const last = stops[stops.length - 1];
    legs.push({
      from: first.name,
      to: last.name,
      dep: first.dep || first.arr,
      arr: last.arr || last.dep,
      train: tripName,
      stops,
      weight: legWeight,
    });
  });

  legs.sort((a, b) => toMinutes(a.dep) - toMinutes(b.dep));
  return legs;
}

function toggleStops(i) {
  const detail = document.getElementById(`stopsDetail${i}`);
  const toggle = detail.previousElementSibling;
  detail.classList.toggle("open");
  toggle.classList.toggle("open");
}

// ============================================
// MAP VIEW
// ============================================

const cityXY = {
  "Wien Hauptbahnhof": [792.0, 198.0],
  "Wien Meidling": [766.0, 214.0],
  "Götzendorf Bahnhof": [822.0, 246.0],
  "Salzburg Hauptbahnhof": [410.0, 276.0],
  "Salzburg-Süd S-Bahn": [422.0, 302.0],
};

const legColors = ["#C1272D", "#1B5E3F", "#1F4E8C", "#9A6B00", "#6B3FA0"];

function curvedPathD(p1, p2, rad) {
  const [x1, y1] = p1,
    [x2, y2] = p2;
  const mx = (x1 + x2) / 2,
    my = (y1 + y2) / 2;
  const dx = x2 - x1,
    dy = y2 - y1;
  let px = -dy,
    py = dx;
  const norm = Math.hypot(px, py) || 1;
  px /= norm;
  py /= norm;
  const dist = Math.hypot(dx, dy);
  const cx = mx + px * rad * dist;
  const cy = my + py * rad * dist;
  return { d: `M ${x1},${y1} Q ${cx},${cy} ${x2},${y2}`, ctrl: [cx, cy] };
}

function renderMap(path) {
  const svg = document.getElementById("mapSvg");
  const legend = document.getElementById("mapLegend");

  let svgContent = "";

  // Base map (Austria state outlines)
  austriaPaths.forEach((d) => {
    svgContent += `<path d="${d}" fill="#E5E1D4" stroke="#AFA48C" stroke-width="1.2"/>`;
  });

  // Route segments
  if (path && path.length) {
    path.forEach((leg, i) => {
      const p1 = cityXY[leg.from];
      const p2 = cityXY[leg.to];
      if (!p1 || !p2) return;

      const rad = 0.18;
      const { d } = curvedPathD(p1, p2, rad);
      const color = legColors[i % legColors.length];

      svgContent += `
        <path d="${d}" fill="none" stroke="#2B2620" stroke-width="9" stroke-linecap="round" opacity="0.9"/>
        <path d="${d}" fill="none" stroke="${color}" stroke-width="6.5" stroke-linecap="round"/>
        <path d="${d}" fill="none" stroke="white" stroke-width="1.6" stroke-linecap="round" stroke-dasharray="4 6"/>
      `;
    });
  }

  // City markers
  Object.entries(cityXY).forEach(([city, [x, y]]) => {
    const onRoute = path && path.some((l) => l.from === city || l.to === city);
    svgContent += `
      <circle cx="${x}" cy="${y}" r="${onRoute ? 9 : 6}" fill="${onRoute ? "#2B2620" : "#fff"}" stroke="#2B2620" stroke-width="2"/>
      ${onRoute ? `<circle cx="${x}" cy="${y}" r="3.4" fill="#F4A300"/>` : ""}
    `;
  });

  // City labels
  Object.entries(cityXY).forEach(([city, [x, y]]) => {
    const onRoute = path && path.some((l) => l.from === city || l.to === city);
    if (!onRoute && path) return; // only label relevant cities
    svgContent += `
      <rect x="${x - 2}" y="${y + 12}" width="${Math.min(city.length * 6.4 + 10, 190)}" height="16" rx="4" fill="white" opacity="0.92"/>
      <text x="${x + 3}" y="${y + 24}" font-family="Inter, sans-serif" font-size="11" font-weight="700" fill="#2B2620">${city}</text>
    `;
  });

  svg.innerHTML = svgContent;

  // Legend
  if (path && path.length) {
    legend.innerHTML = path
      .map((leg, i) => `
      <div class="item"><span class="sw" style="background:${legColors[i % legColors.length]}"></span>${leg.from} → ${leg.to}</div>
    `)
      .join("");
  } else {
    legend.innerHTML = "";
  }
}

// Initial empty map render
renderMap(null);

// ============================================
// VIEW TOGGLE (LIST / MAP)
// ============================================

document.getElementById("tabList").addEventListener("click", () => {
  document.getElementById("tabList").classList.add("active");
  document.getElementById("tabMap").classList.remove("active");
  document.getElementById("listView").style.display = "block";
  document.getElementById("mapView").style.display = "none";
});

document.getElementById("tabMap").addEventListener("click", () => {
  document.getElementById("tabMap").classList.add("active");
  document.getElementById("tabList").classList.remove("active");
  document.getElementById("listView").style.display = "none";
  document.getElementById("mapView").style.display = "block";
  renderMap(lastPath);
});
