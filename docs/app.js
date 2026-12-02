const phaseNames = {
  vegetativa: 'Vegetativa',
  floracao: 'Floração',
  enchimento: 'Enchimento',
  maturacao: 'Maturação'
};
const soilNames = {
  argiloso: 'Argiloso',
  argiloarenoso: 'Argiloarenoso',
  francoarenoso: 'Franco-arenoso'
};
const colors = ['#fff8d6', '#f7df75', '#f2c62c', '#8b7118', '#171717'];
const state = { rows: [], summary: null, markers: [], selected: null, chart: null, group: 'region' };
const phaseSelect = document.querySelector('#phase-select');
const yearSelect = document.querySelector('#year-select');
const soilSelect = document.querySelector('#soil-select');
const mapStatus = document.querySelector('#map-status');
const menuToggle = document.querySelector('#menu-toggle');
const mainMenu = document.querySelector('#main-menu');

menuToggle.addEventListener('click', () => {
  const open = menuToggle.getAttribute('aria-expanded') !== 'true';
  menuToggle.setAttribute('aria-expanded', String(open));
  mainMenu.hidden = !open;
});
mainMenu.querySelectorAll('a').forEach(link => link.addEventListener('click', () => {
  menuToggle.setAttribute('aria-expanded', 'false');
  mainMenu.hidden = true;
}));
document.addEventListener('keydown', event => {
  if (event.key === 'Escape') { menuToggle.setAttribute('aria-expanded', 'false'); mainMenu.hidden = true; }
});

function parseCsv(text) {
  const records = [];
  let row = [], field = '', quoted = false;
  for (let i = 0; i < text.length; i += 1) {
    const char = text[i];
    if (quoted && char === '"' && text[i + 1] === '"') { field += '"'; i += 1; }
    else if (char === '"') quoted = !quoted;
    else if (char === ',' && !quoted) { row.push(field); field = ''; }
    else if ((char === '\n' || char === '\r') && !quoted) {
      if (char === '\r' && text[i + 1] === '\n') i += 1;
      row.push(field); records.push(row); row = []; field = '';
    } else field += char;
  }
  if (field || row.length) { row.push(field); records.push(row); }
  const headers = records.shift() || [];
  return records.filter(record => record.length === headers.length).map(record =>
    Object.fromEntries(headers.map((header, index) => [header, record[index]]))
  );
}

function median(values) {
  if (!values.length) return null;
  const sorted = [...values].sort((a, b) => a - b);
  const middle = Math.floor(sorted.length / 2);
  return sorted.length % 2 ? sorted[middle] : (sorted[middle - 1] + sorted[middle]) / 2;
}

function quantile(values, fraction) {
  if (!values.length) return null;
  const sorted = [...values].sort((a, b) => a - b);
  const index = (sorted.length - 1) * fraction;
  const lower = Math.floor(index), upper = Math.ceil(index);
  return sorted[lower] + (sorted[upper] - sorted[lower]) * (index - lower);
}

function numberText(value, digits = 2) {
  return value == null || !Number.isFinite(value)
    ? '—'
    : new Intl.NumberFormat('pt-BR', { minimumFractionDigits: digits, maximumFractionDigits: digits }).format(value);
}

function coordinateKey(row) { return `${row.lon}|${row.lat}`; }

function visibleRows(phase = phaseSelect.value) {
  const selectedYear = yearSelect.value;
  const selectedSoil = soilSelect.value;
  return state.rows.filter(row => row.fase === phase
    && (selectedYear === 'all' || row.safra === selectedYear)
    && (selectedSoil === 'all' || row.solo === selectedSoil));
}

function aggregatePoints(rows) {
  const groups = new Map();
  rows.forEach(row => {
    const key = coordinateKey(row);
    if (!groups.has(key)) groups.set(key, { lon: Number(row.lon), lat: Number(row.lat), values: [], rows: [] });
    const group = groups.get(key);
    group.values.push(Number(row.ky));
    group.rows.push(row);
  });
  return [...groups.values()].map(point => ({ ...point, ky: median(point.values) }));
}

function colorFor(value, min, max) {
  const ratio = max === min ? 0.5 : Math.max(0, Math.min(1, (value - min) / (max - min)));
  const step = ratio * (colors.length - 1);
  const index = Math.min(colors.length - 2, Math.floor(step));
  const mix = step - index;
  const parse = color => color.match(/[\da-f]{2}/gi).map(part => parseInt(part, 16));
  const left = parse(colors[index]), right = parse(colors[index + 1]);
  return `rgb(${left.map((component, i) => Math.round(component + (right[i] - component) * mix)).join(',')})`;
}

const map = L.map('map', { scrollWheelZoom: false, zoomControl: true });
L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
  maxZoom: 10,
  attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
}).addTo(map);
map.setView([-15.4, -53.2], 4);

function renderMap() {
  const points = aggregatePoints(visibleRows());
  const oldSelection = state.selected ? coordinateKey(state.selected) : null;
  state.markers.forEach(marker => marker.remove());
  state.markers = [];
  if (!points.length) {
    mapStatus.textContent = 'Sem estimativas para esta combinação.';
    updatePoint(null);
    return;
  }
  mapStatus.textContent = `${points.length} pontos · ${phaseNames[phaseSelect.value]}`;
  const values = points.map(point => point.ky);
  const min = Math.min(...values), max = Math.max(...values), middle = median(values);
  document.querySelector('#legend-min').textContent = numberText(min, 1);
  document.querySelector('#legend-mid').textContent = numberText(middle, 1);
  document.querySelector('#legend-max').textContent = numberText(max, 1);
  const bounds = [];
  points.forEach(point => {
    const matching = point.rows;
    const marker = L.circleMarker([point.lat, point.lon], {
      radius: 6.3, color: '#fffefa', weight: 1.3, fillColor: colorFor(point.ky, min, max),
      fillOpacity: 0.94, bubblingMouseEvents: false
    }).addTo(map);
    const pointName = `${numberText(point.lat, 1)}° lat. · ${numberText(point.lon, 1)}° lon.`;
    marker.bindTooltip(`${pointName}<br><b>Ky ${numberText(point.ky)}</b>`, { direction: 'top', offset: [0, -5] });
    marker.bindPopup(`<div class="popup-value">Ky ${numberText(point.ky)}</div><div>${phaseNames[phaseSelect.value]} · ${yearSelect.value === 'all' ? 'mediana 2000–2023' : `safra ${yearSelect.value}`}</div><div class="popup-sub">${pointName} · ${matching.length} estimativa(s)</div>`);
    marker.on('click', () => updatePoint(point));
    state.markers.push(marker);
    bounds.push([point.lat, point.lon]);
  });
  if (yearSelect.value === 'all' && soilSelect.value === 'all' && map.getZoom() < 3) map.fitBounds(bounds, { padding: [24, 24] });
  else if (!oldSelection || !points.some(point => coordinateKey(point) === oldSelection)) updatePoint(points[Math.floor(points.length / 2)]);
  else updatePoint(points.find(point => coordinateKey(point) === oldSelection));
}

function updatePoint(point) {
  state.selected = point;
  const title = document.querySelector('#point-title');
  const meta = document.querySelector('#point-meta');
  const ky = document.querySelector('#point-ky');
  const interval = document.querySelector('#point-interval');
  if (!point) {
    title.textContent = 'Sem ponto disponível';
    meta.textContent = 'Altere os filtros para ver estimativas.';
    ky.textContent = '—';
    interval.textContent = 'Ky';
    renderHistory([]);
    return;
  }
  title.textContent = `${numberText(point.lat, 1)}° lat. · ${numberText(point.lon, 1)}° lon.`;
  const soils = [...new Set(point.rows.map(row => row.solo))].map(soil => soilNames[soil] || soil).join(', ');
  meta.textContent = `${point.rows.length} safra(s) · ${soils || 'solo não informado'}`;
  const allPointRows = state.rows.filter(row => coordinateKey(row) === coordinateKey(point)
    && row.fase === phaseSelect.value
    && (soilSelect.value === 'all' || row.solo === soilSelect.value));
  const values = allPointRows.map(row => Number(row.ky));
  const pointMedian = median(values);
  document.querySelector('#point-phase').textContent = `${phaseNames[phaseSelect.value].toLocaleUpperCase('pt-BR')} · MEDIANA`;
  ky.textContent = numberText(pointMedian);
  const q1 = quantile(values, .25), q3 = quantile(values, .75);
  interval.textContent = `IQR ${numberText(q1)}–${numberText(q3)}`;
  renderHistory(allPointRows);
}

function renderHistory(rows) {
  const byYear = new Map();
  rows.forEach(row => {
    if (!byYear.has(row.safra)) byYear.set(row.safra, []);
    byYear.get(row.safra).push(Number(row.ky));
  });
  const years = [...byYear.keys()].sort();
  const values = years.map(year => median(byYear.get(year)));
  if (state.chart) state.chart.destroy();
  if (!window.Chart) return;
  state.chart = new Chart(document.querySelector('#history-chart'), {
    type: 'line',
    data: { labels: years, datasets: [{ data: values, borderColor: '#171717', backgroundColor: 'rgba(242,198,44,.2)', pointBackgroundColor: '#f2c62c', pointBorderColor: '#171717', pointRadius: 2.3, pointHoverRadius: 4, borderWidth: 1.8, fill: true, tension: .25, spanGaps: true }] },
    options: {
      responsive: true, maintainAspectRatio: false, animation: false,
      plugins: { legend: { display: false }, tooltip: { displayColors: false, callbacks: { label: context => `Ky ${numberText(context.raw)}` } } },
      scales: { x: { ticks: { maxTicksLimit: 6, font: { size: 9 }, color: '#7b857d' }, grid: { display: false }, border: { display: false } }, y: { ticks: { maxTicksLimit: 4, font: { size: 9 }, color: '#7b857d' }, grid: { color: '#e9ede5' }, border: { display: false } } }
    }
  });
}

function renderSummary() {
  const data = state.summary[state.group === 'region' ? 'regions' : 'soils'];
  const phase = document.querySelector('#summary-phase').value;
  const label = state.group === 'region' ? 'region' : 'solo';
  document.querySelector('#summary-name-heading').textContent = state.group === 'region' ? 'REGIÃO' : 'TIPO DE SOLO';
  const body = document.querySelector('#summary-body');
  const max = Math.max(...data.map(item => item[phase].mediana || 0));
  body.innerHTML = data.map(item => {
    const stat = item[phase];
    const name = state.group === 'region' ? item[label] : (soilNames[item[label]] || item[label]);
    const width = max ? Math.max(1, (stat.mediana / max) * 100) : 0;
    return `<tr><td>${name}</td><td>${numberText(stat.mediana)}</td><td>${numberText(stat.q1)} – ${numberText(stat.q3)}</td><td class="bar-cell"><div class="mini-bar"><i style="width:${width}%"></i></div></td></tr>`;
  }).join('');
}

function populateYears() {
  const years = [...new Set(state.rows.map(row => row.safra))].sort();
  years.forEach(year => yearSelect.add(new Option(`${year}/${String(Number(year) + 1).slice(-2)}`, year)));
}

async function init() {
  try {
    const [csvResponse, summaryResponse] = await Promise.all([fetch('data/ky.csv'), fetch('data/summary.json')]);
    if (!csvResponse.ok || !summaryResponse.ok) throw new Error('Não foi possível carregar os dados do projeto.');
    const [csvText, summary] = await Promise.all([csvResponse.text(), summaryResponse.json()]);
    state.rows = parseCsv(csvText).filter(row => row.ky !== '').map(row => ({ ...row, lon: Number(row.lon), lat: Number(row.lat), ky: Number(row.ky) }));
    state.summary = summary;
    populateYears();
    renderMap();
    renderSummary();
    mapStatus.textContent = `${summary.points} pontos · ${summary.years} safras · dados carregados`;
    map.invalidateSize();
  } catch (error) {
    mapStatus.textContent = error.message;
    document.querySelector('#summary-body').innerHTML = '<tr><td colspan="4">Não foi possível carregar o resumo.</td></tr>';
  }
}

phaseSelect.addEventListener('change', renderMap);
yearSelect.addEventListener('change', renderMap);
soilSelect.addEventListener('change', renderMap);
document.querySelector('#reset-map').addEventListener('click', () => {
  phaseSelect.value = 'enchimento'; yearSelect.value = 'all'; soilSelect.value = 'all';
  map.setView([-15.4, -53.2], 4); renderMap();
});
document.querySelectorAll('.segmented button').forEach(button => button.addEventListener('click', () => {
  document.querySelectorAll('.segmented button').forEach(item => item.classList.toggle('active', item === button));
  state.group = button.dataset.group; renderSummary();
}));
document.querySelector('#summary-phase').addEventListener('change', renderSummary);
init();
