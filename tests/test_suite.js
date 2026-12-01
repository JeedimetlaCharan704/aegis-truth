const assert = require('assert');
const { ethers } = require('ethers');
const { createServer } = require('../scripts/local_server');

async function runTests() {
  const server = createServer();
  await new Promise(resolve => server.listen(0, resolve));
  const port = server.address().port;
  const baseUrl = `http://127.0.0.1:${port}`;
  let passed = 0;

  async function test(name, fn) {
    try {
      await fn();
      console.log(`PASS: ${name}`);
      passed++;
    } catch (err) {
      console.error(`FAIL: ${name} -> ${err.message}`);
      throw err;
    }
  }

  try {
    await test('Frontend index.html loads cleanly', async () => {
      const r = await fetch(`${baseUrl}/`);
      assert.strictEqual(r.status, 200);
      const html = await r.text();
      assert(html.includes('AegisTruth'));
      assert(html.includes('Error Level Analysis'));
    });

    await test('Forensics detects Verified On-Chain Exact Match', async () => {
      const r = await fetch(`${baseUrl}/api/forensics`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          headline: 'Reserve Bank Releases Updated Digital Payments Security Guidelines for 2026',
          text: 'According to an official statement published by the Reserve Bank digital security division, commercial banks must implement hardware-backed multi-factor authentication for high-value API transfers by Q4 2026. The peer-reviewed framework cites ISO-27001 standards and establishes mandatory cryptographic audit logs.'
        })
      });
      const d = await r.json();
      assert.strictEqual(r.status, 200);
      assert.strictEqual(d.provenanceStatus, 'VERIFIED_ON_CHAIN_EXACT_MATCH');
      assert(d.metrics.authenticityScore >= 95);
    });

    await test('Forensics detects 1-Word Post-Publication Tampering', async () => {
      const r = await fetch(`${baseUrl}/api/forensics`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          headline: 'Reserve Bank Releases Updated Digital Payments Security Guidelines for 2026',
          text: 'According to an official statement published by the Reserve Bank digital security division, commercial banks must SUSPEND ALL transfers permanently.'
        })
      });
      const d = await r.json();
      assert.strictEqual(d.provenanceStatus, 'TAMPERED_MUTATION_OF_ANCHORED_RECORD');
      assert(d.metrics.manipulationRisk >= 80);
    });

    await test('Forensics detects Sensational Clickbait + LLM Markers', async () => {
      const r = await fetch(`${baseUrl}/api/forensics`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          headline: 'SHOCKING BOMBSHELL: Secret Cover-Up EXPOSED!',
          text: 'URGENT BREAKING LEAK! Whistleblowers exposed a catastrophic collapse! Furthermore, it is worth noting this unprecedented paradigm shift.'
        })
      });
      const d = await r.json();
      assert(d.metrics.sensationalScore >= 40);
      assert(d.metrics.flaggedTokens.length >= 3);
    });

    await test('Forensics detects Cross-Modal Out-of-Context Caption Mismatch', async () => {
      const r = await fetch(`${baseUrl}/api/forensics`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          headline: 'Central Bank Digital System Upgrade',
          text: 'Financial engineers deployed hardware security modules across payment clearing servers.',
          imageCaption: 'Coastal hurricane flooding photograph captured in 2019 archive'
        })
      });
      const d = await r.json();
      assert.strictEqual(d.crossModalConsistency.verdict, 'POTENTIAL_OUT_OF_CONTEXT_MEDIA');
    });

    await test('Red-Team Generator produces all 4 generative techniques', async () => {
      for (const technique of ['llm_style_mimicry', 'sensational_clickbait', 'entity_tampering', 'out_of_context_caption']) {
        const r = await fetch(`${baseUrl}/api/generate`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ technique, topic: 'AI Healthcare' })
        });
        const d = await r.json();
        assert.strictEqual(r.status, 200);
        assert(d.headline.length > 10 && d.body.length > 30);
        assert(d.contentHash.startsWith('0x'));
      }
    });

    await test('Provenance EIP-712 Sign, Anchor, Verify & Tamper Check', async () => {
      const wallet = ethers.Wallet.createRandom();
      const headline = 'Test University Research Breakthrough 2026';
      const text = 'Verified academic article body signed with ECDSA EIP-712.';

      const prepRes = await fetch(`${baseUrl}/api/provenance`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ action: 'prepare_eip712', publisherName: 'Aurora Lab', headline, text })
      });
      const prep = await prepRes.json();
      const sig = await wallet.signTypedData(prep.domain, prep.types, prep.message);

      const ancRes = await fetch(`${baseUrl}/api/provenance`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          action: 'anchor',
          publisherName: 'Aurora Lab',
          publisherAddress: wallet.address,
          headline,
          text,
          ipfsCid: prep.message.ipfsCid,
          signature: sig,
          eip712Message: prep.message
        })
      });
      const anchored = await ancRes.json();
      assert.strictEqual(ancRes.status, 201);
      assert.strictEqual(anchored.record.signatureVerified, true);

      const verRes = await fetch(`${baseUrl}/api/provenance`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ action: 'verify', headline, text })
      });
      const ver = await verRes.json();
      assert.strictEqual(ver.verified, true);
      assert.strictEqual(ver.status, 'CRYPTOGRAPHIC_EXACT_MATCH');

      const tamperRes = await fetch(`${baseUrl}/api/provenance`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ action: 'verify', headline, text: text + ' TAMPERED' })
      });
      const tamper = await tamperRes.json();
      assert.strictEqual(tamper.verified, false);
      assert.strictEqual(tamper.status, 'HASH_MISMATCH_TAMPER_DETECTED');
    });

    await test('DWDM Warehouse executes all OLAP operations & mining models', async () => {
      for (const op of ['summary', 'rollup', 'drilldown', 'slice', 'dice', 'pivot']) {
        const r = await fetch(`${baseUrl}/api/warehouse?op=${op}&modality=MULTIMODAL`);
        const d = await r.json();
        assert.strictEqual(r.status, 200);
        assert(Array.isArray(d.olapResult) && d.olapResult.length > 0);
        assert(d.miningMetrics.kmeans.silhouetteScore > 0.6);
        assert(d.miningMetrics.fpGrowthRules.length >= 4);
      }
    });

    console.log(`\nALL ${passed}/${passed} TESTS PASSED!`);
  } finally {
    server.close();
  }
}

runTests().catch(err => {
  console.error(err);
  process.exit(1);
});
