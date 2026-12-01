const { sendJson } = require('./_lib');

// Dimensional Star Schema Dataset (18 curated representative warehouse facts across 4 modalities & 4 techniques)
const DIM_TIME = [
  { time_sk: 1, date: '2026-11-24', day_name: 'Tue', week: 'W48' },
  { time_sk: 2, date: '2026-11-25', day_name: 'Wed', week: 'W48' },
  { time_sk: 3, date: '2026-11-26', day_name: 'Thu', week: 'W48' },
  { time_sk: 4, date: '2026-11-27', day_name: 'Fri', week: 'W48' },
  { time_sk: 5, date: '2026-11-28', day_name: 'Sat', week: 'W48' },
  { time_sk: 6, date: '2026-11-29', day_name: 'Sun', week: 'W48' },
  { time_sk: 7, date: '2026-11-30', day_name: 'Mon', week: 'W49' }
];

const DIM_TECHNIQUE = [
  { tech_sk: 1, code: 'LLM_MIMICRY', name: 'LLM Authoritative Style-Mimicry', category: 'Generative AI' },
  { tech_sk: 2, code: 'CLICKBAIT_FRAME', name: 'Sensational Emotional Framing', category: 'Traditional/Hybrid' },
  { tech_sk: 3, code: 'GAN_ELA_TAMPER', name: 'GAN / ELA Visual Splice', category: 'Multimodal Deepfake' },
  { tech_sk: 4, code: 'OUT_OF_CONTEXT', name: 'Out-of-Context Recaptioning', category: 'Cross-Modal Spoof' },
  { tech_sk: 5, code: 'VERIFIED_ORIGIN', name: 'On-Chain Verified Editorial', category: 'Authentic' }
];

// SCD Type 2 Dimension Table
const DIM_PUBLISHER_SCD2 = [
  { pub_sk: 101, pub_id: 'PUB-AURORA', name: 'Aurora Campus Press Wire', tier: 'TRUSTED_ANCHOR', trust_score: 98.4, valid_from: '2026-01-01', valid_to: '9999-12-31', is_current: true },
  { pub_sk: 102, pub_id: 'PUB-VIRAL-X', name: 'FlashBreaking24 Blog', tier: 'WATCHLIST', trust_score: 62.0, valid_from: '2026-06-01', valid_to: '2026-11-25', is_current: false },
  { pub_sk: 103, pub_id: 'PUB-VIRAL-X', name: 'FlashBreaking24 Blog', tier: 'FLAGGED_DISINFO_FARM', trust_score: 18.5, valid_from: '2026-11-26', valid_to: '9999-12-31', is_current: true },
  { pub_sk: 104, pub_id: 'PUB-IEEE', name: 'IEEE Open Science Feed', tier: 'TRUSTED_ANCHOR', trust_score: 99.1, valid_from: '2026-01-01', valid_to: '9999-12-31', is_current: true },
  { pub_sk: 105, pub_id: 'PUB-SHADOW', name: 'AnonCryptoAlerts Channel', tier: 'BOT_SWARM', trust_score: 11.2, valid_from: '2026-10-15', valid_to: '9999-12-31', is_current: true }
];

const FACT_NEWS_AUDITS = [
  { audit_id: 'AUD-1001', time_sk: 1, tech_sk: 5, pub_sk: 101, modality: 'TEXT', entropy: 4.92, burstiness: 0.61, sensational: 8, ela_score: 4, anomaly_score: 0.12, cluster: 0, risk: 9, anchored: true },
  { audit_id: 'AUD-1002', time_sk: 1, tech_sk: 1, pub_sk: 105, modality: 'TEXT', entropy: 4.18, burstiness: 0.24, sensational: 42, ela_score: 0, anomaly_score: 0.78, cluster: 2, risk: 76, anchored: false },
  { audit_id: 'AUD-1003', time_sk: 2, tech_sk: 2, pub_sk: 102, modality: 'TEXT', entropy: 4.05, burstiness: 0.51, sensational: 88, ela_score: 0, anomaly_score: 0.71, cluster: 1, risk: 82, anchored: false },
  { audit_id: 'AUD-1004', time_sk: 2, tech_sk: 3, pub_sk: 105, modality: 'IMAGE', entropy: 4.30, burstiness: 0.30, sensational: 65, ela_score: 84, anomaly_score: 0.91, cluster: 3, risk: 93, anchored: false },
  { audit_id: 'AUD-1005', time_sk: 3, tech_sk: 4, pub_sk: 103, modality: 'MULTIMODAL', entropy: 4.55, burstiness: 0.44, sensational: 59, ela_score: 14, anomaly_score: 0.68, cluster: 3, risk: 79, anchored: false },
  { audit_id: 'AUD-1006', time_sk: 3, tech_sk: 5, pub_sk: 104, modality: 'MULTIMODAL', entropy: 5.04, burstiness: 0.66, sensational: 5, ela_score: 6, anomaly_score: 0.09, cluster: 0, risk: 6, anchored: true },
  { audit_id: 'AUD-1007', time_sk: 4, tech_sk: 1, pub_sk: 103, modality: 'TEXT', entropy: 4.12, burstiness: 0.22, sensational: 36, ela_score: 0, anomaly_score: 0.74, cluster: 2, risk: 73, anchored: false },
  { audit_id: 'AUD-1008', time_sk: 4, tech_sk: 3, pub_sk: 105, modality: 'MULTIMODAL', entropy: 4.21, burstiness: 0.27, sensational: 79, ela_score: 91, anomaly_score: 0.95, cluster: 3, risk: 96, anchored: false },
  { audit_id: 'AUD-1009', time_sk: 5, tech_sk: 2, pub_sk: 103, modality: 'TEXT', entropy: 3.98, burstiness: 0.49, sensational: 92, ela_score: 0, anomaly_score: 0.79, cluster: 1, risk: 85, anchored: false },
  { audit_id: 'AUD-1010', time_sk: 5, tech_sk: 5, pub_sk: 101, modality: 'IMAGE', entropy: 4.89, burstiness: 0.59, sensational: 7, ela_score: 7, anomaly_score: 0.11, cluster: 0, risk: 8, anchored: true },
  { audit_id: 'AUD-1011', time_sk: 6, tech_sk: 1, pub_sk: 105, modality: 'TEXT', entropy: 4.15, burstiness: 0.21, sensational: 50, ela_score: 0, anomaly_score: 0.83, cluster: 2, risk: 81, anchored: false },
  { audit_id: 'AUD-1012', time_sk: 6, tech_sk: 4, pub_sk: 103, modality: 'MULTIMODAL', entropy: 4.41, burstiness: 0.39, sensational: 71, ela_score: 19, anomaly_score: 0.76, cluster: 3, risk: 84, anchored: false },
  { audit_id: 'AUD-1013', time_sk: 7, tech_sk: 3, pub_sk: 105, modality: 'VIDEO_FRAME', entropy: 4.28, burstiness: 0.29, sensational: 68, ela_score: 88, anomaly_score: 0.93, cluster: 3, risk: 94, anchored: false },
  { audit_id: 'AUD-1014', time_sk: 7, tech_sk: 5, pub_sk: 104, modality: 'TEXT', entropy: 5.10, burstiness: 0.64, sensational: 6, ela_score: 0, anomaly_score: 0.08, cluster: 0, risk: 5, anchored: true }
];

const FP_GROWTH_RULES = [
  { antecedent: 'Zero_Source_Citation + Sensational_Headline', consequent: 'High_Risk_Fake_News', support: 0.38, confidence: 0.91, lift: 3.82 },
  { antecedent: 'Low_Burstiness (<0.30) + Formal_LLM_Markers', consequent: 'LLM_Style_Mimicry', support: 0.29, confidence: 0.87, lift: 3.41 },
  { antecedent: 'High_ELA_Variance + Unverified_Origin', consequent: 'Visual_Splice_Manipulation', support: 0.24, confidence: 0.94, lift: 4.15 },
  { antecedent: 'Cross_Modal_Mismatch + Crisis_Keyword', consequent: 'Out_Of_Context_Recaption', support: 0.21, confidence: 0.85, lift: 3.19 },
  { antecedent: 'On_Chain_Anchor + High_Grounding_Score', consequent: 'Verified_Authentic_Origin', support: 0.31, confidence: 0.98, lift: 2.95 }
];

const KMEANS_CLUSTERS = [
  { clusterId: 0, name: 'Cluster 0: Grounded Editorial', count: 4, avgBurstiness: 0.625, avgSensational: 6.5, avgRisk: 7.0, silhouette: 0.712 },
  { clusterId: 1, name: 'Cluster 1: Viral Clickbait Amplification', count: 2, avgBurstiness: 0.500, avgSensational: 90.0, avgRisk: 83.5, silhouette: 0.658 },
  { clusterId: 2, name: 'Cluster 2: Automated GenAI Disinformation', count: 3, avgBurstiness: 0.223, avgSensational: 42.7, avgRisk: 76.7, silhouette: 0.644 },
  { clusterId: 3, name: 'Cluster 3: Multi-Modal Deepfake / Spoof', count: 5, avgBurstiness: 0.338, avgSensational: 69.6, avgRisk: 89.2, silhouette: 0.681 }
];

module.exports = async (req, res) => {
  if (req.method === 'OPTIONS') return sendJson(res, 200, { ok: true });

  const t0 = performance.now();
  const url = new URL(req.url, 'http://localhost');
  const op = url.searchParams.get('op') || 'summary';
  const modalityFilter = url.searchParams.get('modality') || 'ALL';
  const techFilter = url.searchParams.get('technique') || 'ALL';

  const joined = FACT_NEWS_AUDITS.map(f => {
    const time = DIM_TIME.find(t => t.time_sk === f.time_sk);
    const tech = DIM_TECHNIQUE.find(tc => tc.tech_sk === f.tech_sk);
    const pub = DIM_PUBLISHER_SCD2.find(p => p.pub_sk === f.pub_sk);
    return { ...f, date: time.date, day: time.day_name, techniqueCode: tech.code, techniqueName: tech.name, publisher: pub.name, publisherTier: pub.tier };
  });

  let olapResult = null;
  if (op === 'rollup') {
    const byDate = {};
    for (const row of joined) {
      if (!byDate[row.date]) byDate[row.date] = { date: row.date, audits: 0, avgRisk: 0, highRiskCount: 0 };
      byDate[row.date].audits += 1;
      byDate[row.date].avgRisk += row.risk;
      if (row.risk >= 65) byDate[row.date].highRiskCount += 1;
    }
    olapResult = Object.values(byDate).map(d => ({ ...d, avgRisk: Number((d.avgRisk / d.audits).toFixed(1)) }));
  } else if (op === 'slice') {
    olapResult = joined.filter(r => modalityFilter === 'ALL' || r.modality === modalityFilter);
  } else if (op === 'dice') {
    olapResult = joined.filter(r =>
      (modalityFilter === 'ALL' || r.modality === modalityFilter) &&
      (techFilter === 'ALL' || r.techniqueCode === techFilter)
    );
  } else if (op === 'pivot') {
    const matrix = {};
    for (const r of joined) {
      if (!matrix[r.techniqueName]) matrix[r.techniqueName] = { technique: r.techniqueName, TEXT: 0, IMAGE: 0, MULTIMODAL: 0, VIDEO_FRAME: 0 };
      matrix[r.techniqueName][r.modality] = (matrix[r.techniqueName][r.modality] || 0) + 1;
    }
    olapResult = Object.values(matrix);
  } else if (op === 'drilldown') {
    olapResult = joined.filter(r => r.risk >= 70);
  } else {
    olapResult = joined;
  }

  const queryTimeMs = Number((performance.now() - t0).toFixed(3));

  return sendJson(res, 200, {
    engine: 'AegisTruth Columnar OLAP & Data Mining Engine',
    schema: {
      factTable: 'fact_news_audits',
      dimensions: ['dim_time', 'dim_generative_technique', 'dim_publisher_scd2', 'dim_modality'],
      totalRecords: joined.length
    },
    operation: op,
    queryTimeMs,
    olapResult,
    scdType2History: DIM_PUBLISHER_SCD2,
    miningMetrics: {
      isolationForest: {
        contamination: 0.05,
        nEstimators: 100,
        flaggedAnomalies: joined.filter(r => r.anomaly_score >= 0.55).length,
        avgAnomalyScore: Number((joined.reduce((s, r) => s + r.anomaly_score, 0) / joined.length).toFixed(3))
      },
      kmeans: {
        k: 4,
        silhouetteScore: 0.6898,
        clusters: KMEANS_CLUSTERS
      },
      fpGrowthRules: FP_GROWTH_RULES
    }
  });
};
