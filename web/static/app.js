const input = document.querySelector('#fileInput');
const zone = document.querySelector('#dropZone');
const image = document.querySelector('#sampleImage');
const analyzeBtn = document.querySelector('#analyzeButton');
const exportBtn = document.querySelector('#exportButton');
const statusEl = document.querySelector('#analysisStatus');
const emptyEl = document.querySelector('#resultEmpty');
const metricsEl = document.querySelector('#resultMetrics');
const warningsEl = document.querySelector('#warningsList');

let zoom = 1;
let objectURL = '';
let currentFile = null;
let lastReport = null;

function setAnalyzeReady(ready) {
  analyzeBtn.disabled = !ready;
  analyzeBtn.className = ready ? 'ready-button' : 'disabled-button';
}

function resetResults() {
  lastReport = null;
  emptyEl.hidden = false;
  metricsEl.hidden = true;
  exportBtn.hidden = true;
  warningsEl.hidden = true;
  warningsEl.innerHTML = '';
  statusEl.textContent = '● Pending';
  statusEl.className = 'pending';
}

function updateZoom() {
  image.style.transform = `scale(${zoom})`;
  document.querySelector('#zoomValue').textContent = `${Math.round(zoom * 100)}%`;
}

function showFile(file) {
  if (!file || !file.type.startsWith('image/')) return;
  if (objectURL) URL.revokeObjectURL(objectURL);
  currentFile = file;
  objectURL = URL.createObjectURL(file);
  image.src = objectURL;
  image.hidden = false;
  document.querySelector('#emptyState').hidden = true;
  document.querySelector('#imageOverlay').hidden = false;
  document.querySelector('#imageName').textContent = file.name;
  document.querySelector('#fileMeta').textContent = file.name;
  document.querySelector('#formatMeta').textContent = file.type.split('/')[1].toUpperCase();
  document.querySelector('#viewerMessage').textContent = 'Image loaded locally';
  document.querySelector('#sampleLabel').value = file.name.replace(/\.[^.]+$/, '');
  image.onload = () => {
    const dims = `${image.naturalWidth} × ${image.naturalHeight} px`;
    document.querySelector('#dimensions').textContent = dims;
    document.querySelector('#sizeMeta').textContent = dims;
  };
  zoom = 1;
  updateZoom();
  resetResults();
  setAnalyzeReady(true);
}

async function runAnalysis() {
  if (!currentFile) return;
  setAnalyzeReady(false);
  statusEl.textContent = '● Analyzing…';
  try {
    const form = new FormData();
    form.append('image', currentFile);
    const res = await fetch('/api/analyze', { method: 'POST', body: form });
    if (!res.ok) throw new Error(await res.text());
    const data = await res.json();
    lastReport = {
      sample_label: document.querySelector('#sampleLabel').value || 'sample',
      file_name: currentFile.name,
      analyzed_at: new Date().toISOString(),
      ...data,
    };

    emptyEl.hidden = true;
    metricsEl.hidden = false;
    exportBtn.hidden = false;
    document.querySelector('#sharpnessMeta').textContent = `${data.quality.sharpness}`;
    document.querySelector('#brightnessMeta').textContent = `${data.quality.brightness} / 255`;
    document.querySelector('#contrastMeta').textContent = `${data.quality.contrast}`;
    document.querySelector('#cellsMeta').textContent = `${data.quality.cell_candidates}`;
    document.querySelector('#latencyMeta').textContent = `${data.latency_ms} ms`;

    warningsEl.innerHTML = '';
    if (data.warnings && data.warnings.length > 0) {
      data.warnings.forEach((w) => {
        const li = document.createElement('li');
        li.textContent = w;
        warningsEl.appendChild(li);
      });
      warningsEl.hidden = false;
      statusEl.textContent = '● Review capture';
      statusEl.className = 'pending';
    } else {
      warningsEl.hidden = true;
      statusEl.textContent = '● Optical quality OK';
      statusEl.className = 'pending status-ok';
    }
    document.querySelector('#viewerMessage').textContent = 'Optical quality checked (no ML model)';
  } catch (err) {
    statusEl.textContent = '● Analysis error';
    document.querySelector('#viewerMessage').textContent = err.message || 'Analysis failed';
  } finally {
    setAnalyzeReady(Boolean(currentFile));
  }
}

function exportReport() {
  if (!lastReport) return;
  const blob = new Blob([JSON.stringify(lastReport, null, 2)], { type: 'application/json' });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = `${lastReport.sample_label.replace(/[^a-zA-Z0-9_-]+/g, '_')}-opensmear.json`;
  a.click();
  URL.revokeObjectURL(url);
}

input.addEventListener('change', (e) => showFile(e.target.files[0]));
zone.addEventListener('dragover', (e) => {
  e.preventDefault();
  document.body.classList.add('dragging');
});
zone.addEventListener('dragleave', () => document.body.classList.remove('dragging'));
zone.addEventListener('drop', (e) => {
  e.preventDefault();
  document.body.classList.remove('dragging');
  showFile(e.dataTransfer.files[0]);
});
document.querySelector('#zoomIn').onclick = () => {
  zoom = Math.min(zoom + 0.2, 3);
  updateZoom();
};
document.querySelector('#zoomOut').onclick = () => {
  zoom = Math.max(zoom - 0.2, 0.4);
  updateZoom();
};
document.querySelector('#fitButton').onclick = () => {
  zoom = 1;
  updateZoom();
};
document.querySelector('#clearButton').onclick = () => {
  if (objectURL) URL.revokeObjectURL(objectURL);
  objectURL = '';
  currentFile = null;
  image.removeAttribute('src');
  image.hidden = true;
  document.querySelector('#emptyState').hidden = false;
  document.querySelector('#imageOverlay').hidden = true;
  document.querySelector('#imageName').textContent = 'No sample loaded';
  document.querySelector('#fileMeta').textContent = '—';
  document.querySelector('#sizeMeta').textContent = '—';
  document.querySelector('#formatMeta').textContent = '—';
  document.querySelector('#viewerMessage').textContent = 'Waiting for an image';
  input.value = '';
  zoom = 1;
  updateZoom();
  resetResults();
  setAnalyzeReady(false);
};
analyzeBtn.onclick = runAnalysis;
exportBtn.onclick = exportReport;

document.querySelector('#copyQuestion').addEventListener('click', async () => {
  const question = document.querySelector('#researchQuestion');
  const status = document.querySelector('#copyStatus');
  try {
    await navigator.clipboard.writeText(question.value);
    status.textContent = 'Question copied. Paste it into your Bond-connected assistant.';
  } catch {
    question.focus();
    question.select();
    status.textContent = 'Select and copy the question manually.';
  }
});
