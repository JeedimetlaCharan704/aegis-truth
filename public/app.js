let currentWallet = null;
let currentImageStats = null;
let currentMediaHash = '';
let lastRedTeamSample = null;
let kmeansChartInstance = null;

// --- Tab Switching ---
document.querySelectorAll('.tab-btn').forEach(btn => {
  btn.addEventListener('click', () => {
    document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
    document.querySelectorAll('.tab-panel').forEach(p => p.classList.add('hidden'));
    btn.classList.add('active');
    const target = btn.dataset.tab;
    document.getElementById(`tab-${target}`).classList.remove('hidden');
    if (target === 'provenance') loadProvenanceLedger();
    if (target === 'dwdm') runOlap('summary');
  });
});

// --- API Modal ---
function refreshLlmBadge() {
  const key = localStorage.getItem('aegistruth_llm_key') || '';
  const prov = localStorage.getItem('aegistruth_llm_provider') || 'xai';
  const badge = document.getElementById('llm-mode-badge');
  if (key) {
    badge.textContent = `Mode: Live ${prov.toUpperCase()} Swarm`;
    badge.className = 'px-2.5 py-1 rounded-lg text-xs mono bg-emerald-500/15 border border-emerald-500/40 text-emerald-300';
  } else {
    badge.textContent = 'Mode: Forensics + ML Engine';
    badge.className = 'px-2.5 py-1 rounded-lg text-xs mono bg-slate-900 border border-slate-700 text-slate-300';
  }
}

document.getElementById('open-api-modal-btn').onclick = () => {
  document.getElementById('llm-key-input').value = localStorage.getItem('aegistruth_llm_key') || '';
  document.getElementById('llm-provider-input').value = localStorage.getItem('aegistruth_llm_provider') || 'xai';
  document.getElementById('api-modal').classList.remove('hidden');
};
document.getElementById('close-api-modal-btn').onclick = () => document.getElementById('api-modal').classList.add('hidden');
document.getElementById('save-api-key-btn').onclick = () => {
  localStorage.setItem('aegistruth_llm_key', document.getElementById('llm-key-input').value.trim());
  localStorage.setItem('aegistruth_llm_provider', document.getElementById('llm-provider-input').value);
  refreshLlmBadge();
  document.getElementById('api-modal').classList.add('hidden');
};
document.getElementById('clear-api-key-btn').onclick = () => {
  localStorage.removeItem('aegistruth_llm_key');
  document.getElementById('llm-key-input').value = '';
  refreshLlmBadge();
  document.getElementById('api-modal').classList.add('hidden');
};

function getLlmHeaders() {
  const headers = { 'Content-Type': 'application/json' };
  const key = localStorage.getItem('aegistruth_llm_key');
  const prov = localStorage.getItem('aegistruth_llm_provider');
  if (key) headers['x-llm-api-key'] = key;
  if (prov) headers['x-llm-provider'] = prov;
  return headers;
}

// --- Wallet Connect (Base Sepolia) ---
document.getElementById('connect-wallet-btn').onclick = async () => {
  if (!window.ethereum) {
    alert('No Web3 wallet extension found. Running in Demo Cryptographic Attestor mode.');
    return;
  }
  try {
    const accounts = await window.ethereum.request({ method: 'eth_requestAccounts' });
    currentWallet = accounts[0];
    document.getElementById('wallet-btn-label').textContent = `${currentWallet.slice(0, 6)}...${currentWallet.slice(-4)}`;
    try {
      await window.ethereum.request({
        method: 'wallet_switchEthereumChain',
        params: [{ chainId: '0x14a34' }] // 84532 Base Sepolia
      });
    } catch (_) {}
  } catch (err) {
    console.error(err);
  }
};

// --- Presets ---
const PRESETS = {
  verified: {
    headline: 'Reserve Bank Releases Updated Digital Payments Security Guidelines for 2026',
    body: 'According to an official statement published by the Reserve Bank digital security division, commercial banks must implement hardware-backed multi-factor authentication for high-value API transfers by Q4 2026. The peer-reviewed framework cites ISO-27001 standards and establishes mandatory cryptographic audit logs.',
    caption: ''
  },
  tampered: {
    headline: 'Reserve Bank Releases Updated Digital Payments Security Guidelines for 2026',
    body: 'According to an official statement published by the Reserve Bank digital security division, commercial banks must suspend all retail transfers immediately for 30 days due to emergency liquidity collapse and unverified cyber breaches.',
    caption: ''
  },
  llm: {
    headline: 'Analysts Warn of Unprecedented Shift in Global Semiconductor Supply Following Briefing',
    body: 'Furthermore, recent developments surrounding semiconductor supply chains have sparked widespread concern across institutional circles. Sources close to the committee suggest that an unprecedented paradigm shift is quietly underway, underscoring the importance of immediate public scrutiny. Moreover, it is worth noting that several analysts predict cascading disruptions within 72 hours. In conclusion, the multifaceted implications of this emerging landscape remain a testament to fragile oversight.',
    caption: ''
  },
  clickbait: {
    headline: 'SHOCKING BOMBSHELL: Secret Bank Freeze Cover-Up EXPOSED — Share Before Deleted!',
    body: 'URGENT BREAKING LEAK! Whistleblowers have just exposed a terrifying hidden truth that mainstream networks are secretly censoring! Unbelievable internal records reveal a catastrophic collapse is imminent and they dont want you to know! Ordinary citizens are in complete panic! Share this urgent warning before platforms ban it!',
    caption: ''
  }
};

window.loadPreset = (key) => {
  const p = PRESETS[key];
  if (!p) return;
  document.getElementById('forensics-headline').value = p.headline;
  document.getElementById('forensics-body').value = p.body;
  document.getElementById('forensics-caption').value = p.caption;
  runForensics();
};

// --- Real HTML5 Canvas Error Level Analysis (ELA) ---
function computeCanvasELA(imgElement) {
  const origCanvas = document.getElementById('ela-orig-canvas');
  const diffCanvas = document.getElementById('ela-diff-canvas');
  const w = 360;
  const h = Math.max(180, Math.round((imgElement.height / Math.max(1, imgElement.width)) * w));
  origCanvas.width = w; origCanvas.height = h;
  diffCanvas.width = w; diffCanvas.height = h;

  const ctxOrig = origCanvas.getContext('2d');
  ctxOrig.drawImage(imgElement, 0, 0, w, h);
  const origData = ctxOrig.getImageData(0, 0, w, h);

  // Re-encode at JPEG quality 0.85 into a secondary image
  const recompressedUrl = origCanvas.toDataURL('image/jpeg', 0.85);
  const tempImg = new Image();
  tempImg.onload = () => {
    const ctxDiff = diffCanvas.getContext('2d');
    ctxDiff.drawImage(tempImg, 0, 0, w, h);
    const compData = ctxDiff.getImageData(0, 0, w, h);
    const outData = ctxDiff.createImageData(w, h);

    let sumDiff = 0;
    const diffs = [];
    for (let i = 0; i < origData.data.length; i += 4) {
      const dr = Math.abs(origData.data[i] - compData.data[i]);
      const dg = Math.abs(origData.data[i + 1] - compData.data[i + 1]);
      const db = Math.abs(origData.data[i + 2] - compData.data[i + 2]);
      const avg = (dr + dg + db) / 3;
      sumDiff += avg;
      diffs.push(avg);

      // Amplify 16x for visual heatmap visibility
      outData.data[i] = Math.min(255, dr * 18);
      outData.data[i + 1] = Math.min(255, dg * 10);
      outData.data[i + 2] = Math.min(255, db * 20);
      outData.data[i + 3] = 255;
    }
    ctxDiff.putImageData(outData, 0, 0);

    const mean = sumDiff / diffs.length;
    const variance = diffs.reduce((acc, v) => acc + Math.pow(v - mean, 2), 0) / diffs.length;
    const std = Math.sqrt(variance);
    const tamperScore = Math.min(98, Math.max(8, Math.round(std * 6.5)));

    currentImageStats = {
      elaMean: Number(mean.toFixed(3)),
      elaVariance: Number(variance.toFixed(3)),
      elaTamperScore: tamperScore
    };
    if (window.ethers) {
      currentMediaHash = window.ethers.keccak256(window.ethers.toUtf8Bytes(recompressedUrl.slice(0, 2048)));
    }
    document.getElementById('ela-stats-bar').innerHTML =
      `ELA Mean Residual: <span class="text-cyan-300">${currentImageStats.elaMean}</span> | Pixel Variance: <span class="text-amber-300">${currentImageStats.elaVariance}</span> | Visual Tamper Risk: <span class="${tamperScore >= 55 ? 'text-rose-400 font-bold' : 'text-emerald-400 font-bold'}">${tamperScore}/100</span>`;
  };
  tempImg.src = recompressedUrl;
}

document.getElementById('ela-file-input').addEventListener('change', (e) => {
  const file = e.target.files[0];
  if (!file) return;
  const reader = new FileReader();
  reader.onload = ev => {
    const img = new Image();
    img.onload = () => computeCanvasELA(img);
    img.src = ev.target.result;
  };
  reader.readAsDataURL(file);
});

window.generateSampleTamperedImage = () => {
  // Creates a JPEG compressed background and splices high-frequency sharp tampered text/object on top
  const c = document.createElement('canvas');
  c.width = 400; c.height = 220;
  const ctx = c.getContext('2d');
  const grad = ctx.createLinearGradient(0, 0, 400, 220);
  grad.addColorStop(0, '#1e293b');
  grad.addColorStop(1, '#0f172a');
  ctx.fillStyle = grad;
  ctx.fillRect(0, 0, 400, 220);
  ctx.fillStyle = '#334155';
  ctx.fillRect(25, 30, 160, 140);

  // Compress base layer heavily first
  const lowQ = c.toDataURL('image/jpeg', 0.35);
  const baseImg = new Image();
  baseImg.onload = () => {
    ctx.drawImage(baseImg, 0, 0);
    // Splice crisp forged overlay (causes localized ELA mismatch)
    ctx.fillStyle = '#ef4444';
    ctx.fillRect(215, 55, 155, 95);
    ctx.fillStyle = '#ffffff';
    ctx.font = 'bold 18px monospace';
    ctx.fillText('FAKE FORGED', 230, 95);
    ctx.fillText('SPLICE BOX', 235, 122);

    const finalImg = new Image();
    finalImg.onload = () => computeCanvasELA(finalImg);
    finalImg.src = c.toDataURL('image/png');
  };
  baseImg.src = lowQ;
};

// --- Run Multi-Modal Forensics ---
async function runForensics() {
  const headline = document.getElementById('forensics-headline').value.trim();
  const text = document.getElementById('forensics-body').value.trim();
  const imageCaption = document.getElementById('forensics-caption').value.trim();
  if (!headline && !text) return;

  const btn = document.getElementById('run-forensics-btn');
  btn.textContent = 'Running Forensic Swarm...';
  btn.disabled = true;

  try {
    const resp = await fetch('/api/forensics', {
      method: 'POST',
      headers: getLlmHeaders(),
      body: JSON.stringify({ headline, text, imageCaption, mediaHash: currentMediaHash, imageStats: currentImageStats })
    });
    const data = await resp.json();
    if (!resp.ok) throw new Error(data.error || 'Forensics request failed');

    const score = data.metrics.authenticityScore;
    const badge = document.getElementById('verdict-badge');
    badge.textContent = data.verdictBadge;
    badge.className = score >= 75
      ? 'text-lg font-extrabold text-emerald-400 mt-0.5'
      : score >= 45
        ? 'text-lg font-extrabold text-amber-300 mt-0.5'
        : 'text-lg font-extrabold text-rose-400 mt-0.5';

    document.getElementById('auth-score-display').innerHTML = `${score}<span class="text-sm text-slate-400">/100</span>`;
    document.getElementById('prov-status-text').textContent = data.provenanceStatus;
    document.getElementById('prov-hash-text').textContent = data.contentHash;

    document.getElementById('m-llm').textContent = `${data.metrics.llmProbability}%`;
    document.getElementById('m-sensational').textContent = `${data.metrics.sensationalScore}/100`;
    document.getElementById('m-burstiness').textContent = data.metrics.sentenceBurstiness;
    document.getElementById('m-entropy').textContent = `${data.metrics.shannonEntropy} b`;
    document.getElementById('m-grounding').textContent = `${data.metrics.groundingScore}/100`;
    document.getElementById('m-anomaly').textContent = data.metrics.isolationForestAnomaly;

    // XAI highlight
    let highlighted = `${headline ? `<strong>${escapeHtml(headline)}</strong><br/><br/>` : ''}${escapeHtml(text)}`;
    for (const tok of data.metrics.flaggedTokens) {
      const safeTok = tok.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
      highlighted = highlighted.replace(new RegExp(`(${safeTok})`, 'gi'), '<span class="xai-highlight">$1</span>');
    }
    document.getElementById('xai-body-preview').innerHTML = highlighted;

    // Agent trace
    document.getElementById('agent-trace-list').innerHTML = data.agentTrace.map(a => {
      const color = a.status === 'PASS' ? 'border-emerald-500/30 text-emerald-300' : a.status === 'WARN' ? 'border-amber-500/30 text-amber-300' : 'border-rose-500/30 text-rose-300';
      return `<div class="p-2.5 rounded-lg bg-slate-950 border ${color}">
        <div class="flex justify-between font-bold mono"><span>${a.agent}</span><span>[${a.status}]</span></div>
        <div class="text-slate-300 mt-1">${escapeHtml(a.finding)}</div>
      </div>`;
    }).join('');

    const llmBox = document.getElementById('llm-swarm-box');
    if (data.llmSwarm && data.llmSwarm.live && data.llmSwarm.analysis) {
      llmBox.classList.remove('hidden');
      document.getElementById('llm-swarm-header').textContent = `Live ${data.llmSwarm.provider.toUpperCase()} (${data.llmSwarm.model}) Reasoning`;
      document.getElementById('llm-swarm-content').textContent = JSON.stringify(data.llmSwarm.analysis, null, 2);
    } else {
      llmBox.classList.add('hidden');
    }
  } catch (err) {
    alert(err.message);
  } finally {
    btn.textContent = 'Run Multi-Modal Forensic Swarm';
    btn.disabled = false;
  }
}

document.getElementById('run-forensics-btn').onclick = runForensics;

// --- Red-Team Lab ---
document.getElementById('run-redteam-btn').onclick = async () => {
  const technique = document.getElementById('redteam-technique').value;
  const topic = document.getElementById('redteam-topic').value.trim();
  const btn = document.getElementById('run-redteam-btn');
  btn.textContent = 'Synthesizing...';
  btn.disabled = true;

  try {
    const resp = await fetch('/api/generate', {
      method: 'POST',
      headers: getLlmHeaders(),
      body: JSON.stringify({ technique, topic })
    });
    const data = await resp.json();
    lastRedTeamSample = data;

    document.getElementById('rt-tech-label').textContent = `${data.techniqueLabel} (${data.llmMeta.provider})`;
    document.getElementById('rt-description').textContent = `${data.description} — ${data.educationalWarning}`;
    document.getElementById('rt-headline').textContent = data.headline;
    document.getElementById('rt-body').textContent = data.body;
    document.getElementById('rt-hash').textContent = `keccak256: ${data.contentHash}`;
    document.getElementById('send-to-forensics-btn').classList.remove('hidden');
  } catch (err) {
    alert(err.message);
  } finally {
    btn.textContent = 'Synthesize Attack';
    btn.disabled = false;
  }
};

document.getElementById('send-to-forensics-btn').onclick = () => {
  if (!lastRedTeamSample) return;
  document.querySelector('[data-tab="forensics"]').click();
  document.getElementById('forensics-headline').value = lastRedTeamSample.headline;
  document.getElementById('forensics-body').value = lastRedTeamSample.body;
  runForensics();
};

// --- Provenance Ledger ---
async function loadProvenanceLedger() {
  const resp = await fetch('/api/provenance');
  const data = await resp.json();
  const list = document.getElementById('provenance-ledger-list');
  list.innerHTML = data.records.map(r => `
    <div class="rounded-xl p-3.5 bg-slate-950 border border-slate-800 space-y-2">
      <div class="flex flex-wrap items-center justify-between gap-2">
        <span class="text-xs font-bold mono text-emerald-400">${r.id} • ${escapeHtml(r.publisherName)}</span>
        <span class="px-2 py-0.5 rounded text-[10px] mono bg-cyan-500/15 text-cyan-300 border border-cyan-500/30">${r.modality}</span>
      </div>
      <div class="text-sm font-bold text-white">${escapeHtml(r.headline)}</div>
      <div class="text-[11px] mono text-slate-400 break-all">Hash: ${r.contentHash}</div>
      <div class="text-[11px] mono text-indigo-300 break-all">Tx: ${r.txHash}</div>
      <div class="flex gap-2 pt-1">
        <button onclick='verifyFromLedger(${JSON.stringify(r.headline)}, ${JSON.stringify(r.body)})' class="px-2.5 py-1 rounded bg-emerald-500/15 text-emerald-300 text-xs font-semibold hover:bg-emerald-500/25">Verify Exact Match</button>
        <button onclick='tamperFromLedger(${JSON.stringify(r.headline)}, ${JSON.stringify(r.body)})' class="px-2.5 py-1 rounded bg-rose-500/15 text-rose-300 text-xs font-semibold hover:bg-rose-500/25">Simulate 1-Word Tamper</button>
      </div>
    </div>
  `).join('');
}

window.verifyFromLedger = (headline, body) => {
  document.querySelector('[data-tab="forensics"]').click();
  document.getElementById('forensics-headline').value = headline;
  document.getElementById('forensics-body').value = body;
  runForensics();
};

window.tamperFromLedger = (headline, body) => {
  document.querySelector('[data-tab="forensics"]').click();
  document.getElementById('forensics-headline').value = headline;
  document.getElementById('forensics-body').value = body.replace(/\b(2026|94\.1%|security|open)\b/i, 'COMPROMISED');
  runForensics();
};

document.getElementById('anchor-provenance-btn').onclick = async () => {
  const publisherName = document.getElementById('prov-pub-name').value.trim();
  const headline = document.getElementById('prov-pub-headline').value.trim();
  const text = document.getElementById('prov-pub-body').value.trim();
  if (!headline || !text) return;

  try {
    const prepResp = await fetch('/api/provenance', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ action: 'prepare_eip712', publisherName, headline, text, mediaHash: currentMediaHash })
    });
    const prep = await prepResp.json();

    let signature = null;
    let publisherAddress = currentWallet || '0x70997970C51812dc3A010C7d01b50e0d17dc79C8';

    if (window.ethereum && currentWallet && window.ethers) {
      const provider = new window.ethers.BrowserProvider(window.ethereum);
      const signer = await provider.getSigner();
      signature = await signer.signTypedData(prep.domain, prep.types, prep.message);
      publisherAddress = await signer.getAddress();
    }

    const anchorResp = await fetch('/api/provenance', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        action: 'anchor',
        publisherName,
        publisherAddress,
        headline,
        text,
        mediaHash: currentMediaHash,
        ipfsCid: prep.message.ipfsCid,
        signature,
        eip712Message: prep.message
      })
    });
    const anchored = await anchorResp.json();
    const box = document.getElementById('anchor-result-box');
    box.classList.remove('hidden');
    box.textContent = `Anchored (${anchored.status}) | Hash: ${anchored.record.contentHash} | IPFS: ${anchored.record.ipfsCid}`;
    loadProvenanceLedger();
  } catch (err) {
    alert(err.message);
  }
};

// --- DWDM OLAP & Data Mining ---
window.runOlap = async (op, modality = 'ALL', technique = 'ALL') => {
  const resp = await fetch(`/api/warehouse?op=${op}&modality=${modality}&technique=${technique}`);
  const data = await resp.json();
  document.getElementById('olap-latency-badge').textContent = `Query Latency: ${data.queryTimeMs} ms (${op.toUpperCase()})`;

  const rows = data.olapResult || [];
  const thead = document.querySelector('#olap-table thead');
  const tbody = document.querySelector('#olap-table tbody');
  if (rows.length > 0) {
    const cols = Object.keys(rows[0]);
    thead.innerHTML = `<tr>${cols.map(c => `<th class="p-2">${c}</th>`).join('')}</tr>`;
    tbody.innerHTML = rows.map(r => `<tr>${cols.map(c => `<td class="p-2 text-slate-300 mono">${escapeHtml(String(r[c]))}</td>`).join('')}</tr>`).join('');
  }

  // Render FP-Growth rules
  document.getElementById('fpgrowth-tbody').innerHTML = data.miningMetrics.fpGrowthRules.map(rule => `
    <tr>
      <td class="p-2 text-cyan-300">${escapeHtml(rule.antecedent)}</td>
      <td class="p-2 text-rose-300 font-semibold">${escapeHtml(rule.consequent)}</td>
      <td class="p-2 mono">${rule.support}</td>
      <td class="p-2 mono">${rule.confidence}</td>
      <td class="p-2 mono text-emerald-400 font-bold">${rule.lift}x</td>
    </tr>
  `).join('');

  // Render SCD Type 2 history
  document.getElementById('scd2-tbody').innerHTML = data.scdType2History.map(s => `
    <tr>
      <td class="p-2 mono text-slate-400">${s.pub_sk}</td>
      <td class="p-2 text-white font-semibold">${escapeHtml(s.name)}</td>
      <td class="p-2 mono ${s.tier.includes('FLAGGED') || s.tier.includes('BOT') ? 'text-rose-400' : 'text-emerald-300'}">${s.tier}</td>
      <td class="p-2 mono">${s.trust_score}</td>
      <td class="p-2 mono">${s.valid_from}</td>
      <td class="p-2 mono">${s.valid_to}</td>
      <td class="p-2 mono">${s.is_current ? '✅ CURRENT' : '⛔ CLOSED'}</td>
    </tr>
  `).join('');

  // Render K-Means Chart
  const clusters = data.miningMetrics.kmeans.clusters;
  const ctx = document.getElementById('kmeans-chart').getContext('2d');
  if (kmeansChartInstance) kmeansChartInstance.destroy();
  kmeansChartInstance = new Chart(ctx, {
    type: 'bar',
    data: {
      labels: clusters.map(c => c.name.split(':')[1].trim()),
      datasets: [
        { label: 'Avg Risk Score', data: clusters.map(c => c.avgRisk), backgroundColor: ['#10b981', '#a855f7', '#f59e0b', '#f43f5e'] },
        { label: 'Avg Sensationalism', data: clusters.map(c => c.avgSensational), backgroundColor: 'rgba(34, 211, 238, 0.45)' }
      ]
    },
    options: {
      responsive: true,
      plugins: { legend: { labels: { color: '#cbd5e1' } } },
      scales: {
        x: { ticks: { color: '#94a3b8' }, grid: { color: 'rgba(148,163,184,0.1)' } },
        y: { ticks: { color: '#94a3b8' }, grid: { color: 'rgba(148,163,184,0.1)' } }
      }
    }
  });
};

function escapeHtml(str) {
  return str.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}

// Initial boot
refreshLlmBadge();
loadPreset('verified');
