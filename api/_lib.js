const { ethers } = require('ethers');

const SENSATIONAL_TERMS = [
  'shocking', 'bombshell', 'leaked', 'secretly', 'exposed', 'panic', 'urgent',
  'breaking', 'cover-up', 'miracle', 'guaranteed', 'banned', 'censored',
  'whistleblower', 'catastrophic', 'collapse', 'terrifying', 'unbelievable',
  'share before deleted', 'they dont want you to know', 'hidden truth', 'exclusive leak'
];

const LLM_MARKERS = [
  'furthermore', 'moreover', 'in conclusion', 'it is worth noting', 'unprecedented',
  'landscape', 'paradigm', 'delve', 'testament', 'multifaceted', 'pivotal',
  'underscores the importance', 'sparked widespread', 'analysts suggest', 'sources close to'
];

const CREDIBLE_GROUNDING_MARKERS = [
  'doi:', 'http://', 'https://', 'according to', 'published in', 'reuters',
  'associated press', 'ieee', 'university', 'ministry of', 'reserve bank',
  'press release', 'official statement', 'court filing', 'peer-reviewed'
];

function parseJsonBody(req) {
  return new Promise((resolve, reject) => {
    if (req.body && typeof req.body === 'object') {
      return resolve(req.body);
    }
    let data = '';
    req.on('data', chunk => {
      data += chunk;
      if (data.length > 5 * 1024 * 1024) {
        reject(new Error('Payload too large'));
      }
    });
    req.on('end', () => {
      if (!data) return resolve({});
      try {
        resolve(JSON.parse(data));
      } catch (err) {
        reject(new Error('Invalid JSON payload'));
      }
    });
    req.on('error', reject);
  });
}

function sendJson(res, status, payload) {
  res.statusCode = status;
  res.setHeader('Content-Type', 'application/json');
  res.setHeader('Access-Control-Allow-Origin', '*');
  res.setHeader('Access-Control-Allow-Methods', 'GET, POST, OPTIONS');
  res.setHeader('Access-Control-Allow-Headers', 'Content-Type, x-llm-api-key, x-llm-provider');
  res.end(JSON.stringify(payload));
}

function computeCanonicalHash(headline, body, mediaHash = '') {
  const normalized = `${(headline || '').trim()}\n::\n${(body || '').trim()}\n::\n${(mediaHash || '').trim()}`;
  return ethers.keccak256(ethers.toUtf8Bytes(normalized));
}

function computeTextForensics(headline = '', body = '', imageStats = null) {
  const combined = `${headline} ${body}`.trim();
  const words = combined.toLowerCase().match(/[a-z0-9']+/g) || [];
  const wordCount = words.length;
  const sentences = body
    .split(/[.!?]+/)
    .map(s => s.trim())
    .filter(s => s.length > 2);

  // 1. Shannon Entropy of token distribution
  const freq = {};
  for (const w of words) freq[w] = (freq[w] || 0) + 1;
  let entropy = 0;
  for (const k of Object.keys(freq)) {
    const p = freq[k] / Math.max(1, wordCount);
    entropy -= p * Math.log2(p);
  }

  // 2. Type-Token Ratio (Lexical Diversity)
  const uniqueWords = Object.keys(freq).length;
  const ttr = wordCount > 0 ? uniqueWords / wordCount : 0;

  // 3. Sentence Length Burstiness (Coefficient of Variation)
  const sentLengths = sentences.map(s => (s.match(/[a-z0-9']+/gi) || []).length);
  const meanSentLen = sentLengths.length > 0
    ? sentLengths.reduce((a, b) => a + b, 0) / sentLengths.length
    : wordCount;
  const variance = sentLengths.length > 1
    ? sentLengths.reduce((acc, l) => acc + Math.pow(l - meanSentLen, 2), 0) / sentLengths.length
    : 0;
  const stdSentLen = Math.sqrt(variance);
  const burstiness = meanSentLen > 0 ? stdSentLen / meanSentLen : 0;

  // 4. Sensationalism & Clickbait Density
  const lowerCombined = combined.toLowerCase();
  const matchedSensational = SENSATIONAL_TERMS.filter(t => lowerCombined.includes(t));
  const exclamationCount = (combined.match(/!/g) || []).length;
  const capsWords = (combined.match(/\b[A-Z]{3,}\b/g) || []).filter(w => !['USD', 'AI', 'LLM', 'GAN', 'CNN', 'NLP', 'API', 'IEEE', 'NASA'].includes(w));
  const sensationalScore = Math.min(100,
    matchedSensational.length * 16 + exclamationCount * 8 + capsWords.length * 7
  );

  // 5. LLM Structural Fingerprint Score
  const matchedLlmMarkers = LLM_MARKERS.filter(m => lowerCombined.includes(m));
  // LLMs tend to have uniform sentence lengths (low burstiness < 0.38) + formal transitions
  const uniformityPenalty = (sentences.length >= 3 && burstiness < 0.36) ? 28 : (sentences.length >= 3 && burstiness < 0.48 ? 14 : 0);
  const llmProbability = Math.min(98, Math.max(4,
    Math.round(matchedLlmMarkers.length * 18 + uniformityPenalty + (ttr > 0.58 && wordCount > 45 ? 12 : 0))
  ));

  // 6. Citation / Source Grounding
  const matchedGrounding = CREDIBLE_GROUNDING_MARKERS.filter(g => lowerCombined.includes(g));
  const groundingScore = Math.min(100, matchedGrounding.length * 25 + (/\b(19|20)\d{2}\b/.test(combined) ? 10 : 0));

  // 7. Visual / ELA Factor (if provided from frontend Canvas ELA)
  const elaRisk = imageStats && typeof imageStats.elaTamperScore === 'number'
    ? Math.min(100, Math.max(0, imageStats.elaTamperScore))
    : 0;

  // 8. Combined Manipulation Risk & Authenticity Score
  const rawRisk = (
    sensationalScore * 0.34 +
    llmProbability * 0.28 +
    Math.max(0, 40 - groundingScore) * 0.45 +
    (elaRisk > 0 ? elaRisk * 0.35 : 0)
  );
  const manipulationRisk = Math.min(99, Math.max(5, Math.round(rawRisk)));
  const authenticityScore = Math.max(1, 100 - manipulationRisk);

  // 9. Isolation Forest Style Anomaly Score (normalized 0.0 - 1.0)
  const anomalyScore = Number(Math.min(0.99, Math.max(0.08,
    (sensationalScore / 100) * 0.42 + (llmProbability / 100) * 0.33 + (elaRisk / 100) * 0.25
  )).toFixed(3));

  // 10. Dominant Generative Technique Classification
  let primaryTechnique = 'VERIFIED_JOURNALISTIC_STYLE';
  let clusterArchetype = 'Cluster 0: Grounded Editorial';
  if (elaRisk >= 55) {
    primaryTechnique = 'IMAGE_ELA_SPLICE_OR_SYNTHETIC_MEDIA';
    clusterArchetype = 'Cluster 3: Multi-Modal Deepfake / Tampered Visual';
  } else if (sensationalScore >= 45 && llmProbability >= 40) {
    primaryTechnique = 'HYBRID_LLM_CLICKBAIT_FABRICATION';
    clusterArchetype = 'Cluster 2: Automated GenAI Disinformation';
  } else if (llmProbability >= 48) {
    primaryTechnique = 'LLM_AUTHORITATIVE_STYLE_MIMICRY';
    clusterArchetype = 'Cluster 2: Automated GenAI Disinformation';
  } else if (sensationalScore >= 35) {
    primaryTechnique = 'SENSATIONAL_EMOTIONAL_FRAMING';
    clusterArchetype = 'Cluster 1: Viral Clickbait Amplification';
  } else if (groundingScore < 15 && wordCount > 15) {
    primaryTechnique = 'UNVERIFIED_CLAIM_NO_CITATIONS';
    clusterArchetype = 'Cluster 1: Viral Clickbait Amplification';
  }

  // Flagged spans for Explainable AI (XAI) highlighting
  const flaggedTokens = [...new Set([...matchedSensational, ...matchedLlmMarkers, ...capsWords.map(c => c.toLowerCase())])];

  return {
    wordCount,
    sentenceCount: sentences.length,
    shannonEntropy: Number(entropy.toFixed(3)),
    lexicalDiversityTTR: Number(ttr.toFixed(3)),
    sentenceBurstiness: Number(burstiness.toFixed(3)),
    sensationalScore,
    llmProbability,
    groundingScore,
    elaTamperScore: elaRisk,
    manipulationRisk,
    authenticityScore,
    isolationForestAnomaly: anomalyScore,
    primaryTechnique,
    clusterArchetype,
    flaggedTokens,
    matchedGrounding
  };
}

async function callLlmSwarm({ systemPrompt, userPrompt, overrideKey = '', overrideProvider = '' }) {
  const key = (overrideKey || process.env.GROK_API_KEY || process.env.XAI_API_KEY || process.env.GROQ_API_KEY || '').trim();
  if (!key) {
    return { live: false, provider: 'deterministic-fallback', model: 'aegistruth-forensic-v1', text: null };
  }

  let provider = (overrideProvider || '').toLowerCase();
  if (!provider) {
    if (key.startsWith('gsk_') || process.env.GROQ_API_KEY === key) provider = 'groq';
    else provider = 'xai';
  }

  const endpoint = provider === 'groq'
    ? 'https://api.groq.com/openai/v1/chat/completions'
    : 'https://api.x.ai/v1/chat/completions';

  const model = provider === 'groq'
    ? (process.env.GROQ_MODEL || 'llama-3.3-70b-versatile')
    : (process.env.LLM_MODEL || 'grok-3-mini');

  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), 9000);

  try {
    const resp = await fetch(endpoint, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${key}`
      },
      body: JSON.stringify({
        model,
        temperature: 0.25,
        max_tokens: 700,
        messages: [
          { role: 'system', content: systemPrompt },
          { role: 'user', content: userPrompt }
        ]
      }),
      signal: controller.signal
    });
    clearTimeout(timer);

    if (!resp.ok) {
      const errText = await resp.text();
      return { live: false, provider, model, error: `HTTP ${resp.status}: ${errText.slice(0, 160)}`, text: null };
    }
    const json = await resp.json();
    const content = json.choices?.[0]?.message?.content || null;
    return { live: Boolean(content), provider, model, text: content };
  } catch (err) {
    clearTimeout(timer);
    return { live: false, provider, model, error: err.message, text: null };
  }
}

// Pre-seeded On-Chain Provenance Ledger (mirrors Base Sepolia AegisTruthRegistry.sol state)
const SEED_PROVENANCE_LEDGER = [
  {
    id: 'PROV-001',
    headline: 'Reserve Bank Releases Updated Digital Payments Security Guidelines for 2026',
    body: 'According to an official statement published by the Reserve Bank digital security division, commercial banks must implement hardware-backed multi-factor authentication for high-value API transfers by Q4 2026. The peer-reviewed framework cites ISO-27001 standards and establishes mandatory cryptographic audit logs.',
    publisherName: 'Aurora Campus Press Wire',
    publisherAddress: '0x3C44CdDdB6a900fa2b585dd299e03d12FA4293BC',
    domain: 'press.aurora.edu.in',
    verifiedPublisher: true,
    modality: 'MULTIMODAL',
    ipfsCid: 'bafybeigdyrzt5sfp7udm7hu76uh7y26nf3efuylqabf3oclgtqy55fbzdi',
    txHash: '0x9b4f21a08e3d9c77f01c881a52ab603d1a9f47b8c32110e84d5561c722a1b409',
    blockNumber: 18421094,
    timestamp: '2026-11-28T09:15:00Z'
  },
  {
    id: 'PROV-002',
    headline: 'National Solar Grid Exceeds 95 GW Capacity With Automated Micro-Crack Inspection',
    body: 'Published in the IEEE Sustainable Energy Bulletin, utility operators deployed automated drone inspection pipelines across southern solar corridors, improving early micro-crack detection accuracy to 94.1% while reducing maintenance downtime by 38% during peak summer loads.',
    publisherName: 'IEEE Open Science Feed',
    publisherAddress: '0x90F79bf6EB2c4f870365E785982E1f101E93b906',
    domain: 'ieee-open.org',
    verifiedPublisher: true,
    modality: 'TEXT',
    ipfsCid: 'bafybeihdwdcefgh4dqkjv67uzcmw7ojee6xedzdetojuzjevtenxquvyku',
    txHash: '0x4e7c82d9102f6488a30b913f204e8d2e7c954a10f9d8c22b60f81398e3a10d52',
    blockNumber: 18421882,
    timestamp: '2026-11-29T14:30:00Z'
  },
  {
    id: 'PROV-003',
    headline: 'University Research Consortium Launches Open C2PA Media Verification Benchmark',
    body: 'According to documentation published at https://c2pa.org/specifications, researchers from five engineering universities released an open dataset of 12,000 cryptographically signed photographs to benchmark deepfake resistance and Error Level Analysis detectors.',
    publisherName: 'Deccan Tech Chronicle',
    publisherAddress: '0x15d34AAf54267DB7D7c367839AAf71A00a2C6A65',
    domain: 'deccantech.in',
    verifiedPublisher: true,
    modality: 'MULTIMODAL',
    ipfsCid: 'bafybeifx7yeb55armcsxwwitkymga5xf53dxiarykms3ygqic223w5sk3m',
    txHash: '0x71d8a32049c5eb71290f64a1bc3872e9405b32d81f6a498c023d7b91e4f05c83',
    blockNumber: 18422905,
    timestamp: '2026-11-30T11:05:00Z'
  }
].map(item => ({
  ...item,
  contentHash: computeCanonicalHash(item.headline, item.body, '')
}));

module.exports = {
  parseJsonBody,
  sendJson,
  computeCanonicalHash,
  computeTextForensics,
  callLlmSwarm,
  SEED_PROVENANCE_LEDGER
};
