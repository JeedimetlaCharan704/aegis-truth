const {
  parseJsonBody,
  sendJson,
  computeCanonicalHash,
  computeTextForensics,
  callLlmSwarm,
  SEED_PROVENANCE_LEDGER
} = require('./_lib');

module.exports = async (req, res) => {
  if (req.method === 'OPTIONS') return sendJson(res, 200, { ok: true });
  if (req.method !== 'POST') return sendJson(res, 405, { error: 'Method not allowed. Use POST.' });

  try {
    const startMs = Date.now();
    const body = await parseJsonBody(req);
    const headline = String(body.headline || '').trim();
    const articleText = String(body.text || '').trim();
    const imageCaption = String(body.imageCaption || '').trim();
    const mediaHash = String(body.mediaHash || '').trim();
    const imageStats = body.imageStats || null;

    if (!headline && !articleText) {
      return sendJson(res, 400, { error: 'Provide either a headline or article text to inspect.' });
    }

    // 1. Cryptographic Provenance Lookup
    const contentHash = computeCanonicalHash(headline, articleText, mediaHash);
    const exactMatch = SEED_PROVENANCE_LEDGER.find(r => r.contentHash === contentHash);
    const headlineMatch = !exactMatch && headline
      ? SEED_PROVENANCE_LEDGER.find(r => r.headline.toLowerCase() === headline.toLowerCase())
      : null;

    // 2. Deterministic Linguistic + Stylometric + ELA Forensics
    const metrics = computeTextForensics(headline, articleText, imageStats);

    // 3. Cross-Modal Consistency Check (if caption + article provided)
    let crossModalConsistency = null;
    if (imageCaption && articleText) {
      const capWords = new Set((imageCaption.toLowerCase().match(/[a-z]{4,}/g) || []));
      const artWords = new Set((articleText.toLowerCase().match(/[a-z]{4,}/g) || []));
      let overlap = 0;
      for (const w of capWords) if (artWords.has(w)) overlap++;
      const union = new Set([...capWords, ...artWords]).size || 1;
      const jaccard = overlap / union;
      const mismatchRisk = capWords.size > 0 && overlap === 0 ? 78 : Math.max(10, Math.round((1 - Math.min(1, jaccard * 3.5)) * 75));
      crossModalConsistency = {
        overlapKeywords: overlap,
        similarityRatio: Number(jaccard.toFixed(3)),
        outOfContextRisk: mismatchRisk,
        verdict: mismatchRisk >= 55 ? 'POTENTIAL_OUT_OF_CONTEXT_MEDIA' : 'MODALITIES_ALIGNED'
      };
      if (mismatchRisk >= 55) {
        metrics.manipulationRisk = Math.min(99, Math.max(metrics.manipulationRisk, mismatchRisk));
        metrics.authenticityScore = 100 - metrics.manipulationRisk;
        metrics.primaryTechnique = 'OUT_OF_CONTEXT_CROSS_MODAL_SPOOFING';
      }
    }

    // If cryptographically matched on-chain, elevate provenance trust
    let provenanceStatus = 'UNREGISTERED_ORIGIN';
    if (exactMatch) {
      provenanceStatus = 'VERIFIED_ON_CHAIN_EXACT_MATCH';
      metrics.authenticityScore = Math.max(metrics.authenticityScore, 96);
      metrics.manipulationRisk = 100 - metrics.authenticityScore;
      metrics.primaryTechnique = 'CRYPTOGRAPHICALLY_VERIFIED_ORIGIN';
    } else if (headlineMatch) {
      provenanceStatus = 'TAMPERED_MUTATION_OF_ANCHORED_RECORD';
      metrics.manipulationRisk = Math.max(metrics.manipulationRisk, 84);
      metrics.authenticityScore = 100 - metrics.manipulationRisk;
      metrics.primaryTechnique = 'POST_PUBLICATION_BODY_TAMPERING';
    }

    // 4. Optional Live Grok / Groq Multi-Agent Swarm Reasoning
    const apiKey = req.headers['x-llm-api-key'] || '';
    const provider = req.headers['x-llm-provider'] || '';
    const llmResult = await callLlmSwarm({
      overrideKey: apiKey,
      overrideProvider: provider,
      systemPrompt:
        'You are the AegisTruth Multi-Agent Forensics Swarm (Linguistic Agent, Generative Pattern Agent, Psychological Framing Agent, Fact-Verification Agent). Return ONLY valid JSON with keys: linguisticVerdict, generativeIndicators (array of strings), psychologicalTriggers (array of strings), verificationAdvice, confidence (0-100).',
      userPrompt: `Analyze this news payload:\nHeadline: ${headline}\nBody: ${articleText}\nImage Caption: ${imageCaption || 'N/A'}\nComputed Telemetry: ${JSON.stringify(metrics)}\nProvenance Status: ${provenanceStatus}`
    });

    let swarmParsed = null;
    if (llmResult.live && llmResult.text) {
      try {
        const cleaned = llmResult.text.replace(/```json|```/g, '').trim();
        swarmParsed = JSON.parse(cleaned);
      } catch (_) {
        swarmParsed = { rawAnalysis: llmResult.text };
      }
    }

    const agentTrace = [
      {
        agent: 'ProvenanceVerifierAgent',
        status: exactMatch ? 'PASS' : headlineMatch ? 'ALERT' : 'WARN',
        finding: exactMatch
          ? `Exact keccak256 match with ${exactMatch.publisherName} (${exactMatch.txHash.slice(0, 14)}...)`
          : headlineMatch
            ? `Headline matches anchored record ${headlineMatch.id}, but body hash DIFFERS — text altered post-publication!`
            : 'No Base Sepolia provenance anchor found for this content hash.'
      },
      {
        agent: 'LinguisticForensicsAgent',
        status: metrics.llmProbability >= 48 || metrics.sensationalScore >= 40 ? 'ALERT' : 'PASS',
        finding: `Entropy=${metrics.shannonEntropy} bits, Burstiness=${metrics.sentenceBurstiness}, LLM Probability=${metrics.llmProbability}%, Sensationalism=${metrics.sensationalScore}/100.`
      },
      {
        agent: 'VisualELAForensicsAgent',
        status: metrics.elaTamperScore >= 50 ? 'ALERT' : 'PASS',
        finding: imageStats
          ? `Canvas ELA Tamper Score=${metrics.elaTamperScore}/100 (Variance=${imageStats.elaVariance || 'N/A'}).`
          : 'No image uploaded for pixel-level ELA; text-only telemetry analyzed.'
      },
      {
        agent: 'DataMiningAnomalyAgent',
        status: metrics.isolationForestAnomaly >= 0.55 ? 'ALERT' : 'PASS',
        finding: `Isolation Forest Anomaly=${metrics.isolationForestAnomaly} (threshold 0.55), Assigned ${metrics.clusterArchetype}.`
      }
    ];

    const verdictBadge =
      metrics.authenticityScore >= 75
        ? 'AUTHENTIC / LOW RISK'
        : metrics.authenticityScore >= 45
          ? 'SUSPICIOUS / UNVERIFIED'
          : 'HIGH RISK FAKE NEWS / MANIPULATED';

    return sendJson(res, 200, {
      verdictBadge,
      contentHash,
      provenanceStatus,
      anchoredRecord: exactMatch || headlineMatch || null,
      metrics,
      crossModalConsistency,
      agentTrace,
      llmSwarm: {
        live: llmResult.live,
        provider: llmResult.provider,
        model: llmResult.model,
        error: llmResult.error || null,
        analysis: swarmParsed
      },
      latencyMs: Date.now() - startMs
    });
  } catch (err) {
    return sendJson(res, 500, { error: err.message });
  }
};
