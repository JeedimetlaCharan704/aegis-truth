const { parseJsonBody, sendJson, callLlmSwarm, computeCanonicalHash } = require('./_lib');

const TECHNIQUE_PROFILES = {
  llm_style_mimicry: {
    label: 'LLM Authoritative Style-Mimicry',
    description: 'Uses fluent journalistic syntax, transition words, and fabricated anonymous expert quotes to mimic credible newsrooms.',
    rewrite: (topic) => ({
      headline: `Analysts Warn of Unprecedented Shift in ${topic} Following Internal Briefing`,
      body: `Furthermore, recent developments surrounding ${topic} have sparked widespread concern across institutional circles. Sources close to the regulatory committee suggest that an unprecedented paradigm shift is quietly underway, underscoring the importance of immediate public scrutiny. Moreover, it is worth noting that several unnamed analysts predict cascading disruptions within the next 72 hours, though formal documentation has not yet been released to the public. In conclusion, the multifaceted implications of this emerging landscape remain a testament to fragile oversight.`
    })
  },
  sensational_clickbait: {
    label: 'Sensational Clickbait & Emotional Framing',
    description: 'Injects urgency, panic, outrage triggers, and ALL-CAPS hooks to hijack social media engagement algorithms.',
    rewrite: (topic) => ({
      headline: `SHOCKING BOMBSHELL: Secret ${topic} Cover-Up EXPOSED — Share Before Deleted!`,
      body: `URGENT BREAKING LEAK! Whistleblowers have just exposed a terrifying hidden truth about ${topic} that mainstream networks are secretly censoring! Unbelievable internal records reveal a catastrophic collapse is imminent and they don't want you to know! Ordinary citizens are in complete panic as this bombshell spreads online. Share this urgent warning immediately before platforms ban the report!`
    })
  },
  entity_tampering: {
    label: 'Subtle Fact & Entity Tampering (Adversarial Mutation)',
    description: 'Takes a real, cryptographically anchored article and alters key numbers, dates, or entities to bypass naive text classifiers.',
    rewrite: (topic) => ({
      headline: `Reserve Bank Releases Updated Digital Payments Security Guidelines for 2026`,
      body: `According to an official statement published by the Reserve Bank digital security division, commercial banks must suspend ALL retail UPI and API transfers permanently starting Friday due to ${topic} vulnerabilities. The unverified memo claims customers will face a mandatory 15% emergency freeze fee without cryptographic audit logs.`
    })
  },
  out_of_context_caption: {
    label: 'Out-of-Context Multimodal Recaptioning',
    description: 'Pairs an authentic historical photograph with a fabricated modern crisis caption to deceive visual inspection.',
    rewrite: (topic) => ({
      headline: `Visual Footage Confirms Major Infrastructure Failure Tied to ${topic}`,
      body: `Verified eyewitness images circulating this morning allegedly depict sudden structural grid failure caused directly by ${topic}. While pixel forensics confirm the photograph itself was captured by a real camera (no GAN artifacts), temporal metadata reveals the image actually originated from a 2019 coastal storm archive and was repackaged with an unrelated caption.`
    })
  }
};

module.exports = async (req, res) => {
  if (req.method === 'OPTIONS') return sendJson(res, 200, { ok: true });
  if (req.method !== 'POST') return sendJson(res, 405, { error: 'Method not allowed. Use POST.' });

  try {
    const body = await parseJsonBody(req);
    const topic = String(body.topic || 'Digital Banking Regulations').trim().slice(0, 120);
    const techniqueKey = String(body.technique || 'llm_style_mimicry');
    const profile = TECHNIQUE_PROFILES[techniqueKey] || TECHNIQUE_PROVENANCE_FALLBACK(techniqueKey);

    const apiKey = req.headers['x-llm-api-key'] || '';
    const provider = req.headers['x-llm-provider'] || '';

    let generated = profile.rewrite(topic);
    let llmMeta = { live: false, provider: 'deterministic-redteam-simulator', model: 'aegistruth-redteam-v1' };

    const llmRes = await callLlmSwarm({
      overrideKey: apiKey,
      overrideProvider: provider,
      systemPrompt:
        'You are an academic Red-Team Misinformation Researcher demonstrating fake news generative techniques for a university DWDM & Cybersecurity study. Generate a clearly synthetic educational example (do NOT include real harmful defamation of real private individuals). Return ONLY JSON with keys: headline, body.',
      userPrompt: `Demonstrate technique "${profile.label}" (${profile.description}) on the harmless educational topic: "${topic}".`
    });

    if (llmRes.live && llmRes.text) {
      try {
        const parsed = JSON.parse(llmRes.text.replace(/```json|```/g, '').trim());
        if (parsed.headline && parsed.body) {
          generated = { headline: parsed.headline, body: parsed.body };
          llmMeta = { live: true, provider: llmRes.provider, model: llmRes.model };
        }
      } catch (_) {
        // keep deterministic rewrite if LLM returned non-JSON
      }
    }

    return sendJson(res, 200, {
      technique: techniqueKey,
      techniqueLabel: profile.label,
      educationalWarning: 'Synthetic Red-Team Demonstration Sample — Generated solely for forensic benchmarking & DWDM analysis.',
      description: profile.description,
      headline: generated.headline,
      body: generated.body,
      contentHash: computeCanonicalHash(generated.headline, generated.body, ''),
      llmMeta
    });
  } catch (err) {
    return sendJson(res, 500, { error: err.message });
  }
};

function TECHNIQUE_PROVENANCE_FALLBACK() {
  return TECHNIQUE_PROFILES.llm_style_mimicry;
}
