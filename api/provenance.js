const { ethers } = require('ethers');
const {
  parseJsonBody,
  sendJson,
  computeCanonicalHash,
  SEED_PROVENANCE_LEDGER
} = require('./_lib');

// Ephemeral session ledger initialized with Base Sepolia seeded records
const runtimeLedger = [...SEED_PROVENANCE_LEDGER];

const EIP712_DOMAIN = {
  name: 'AegisTruthProvenance',
  version: '1',
  chainId: 84532, // Base Sepolia
  verifyingContract: ethers.getAddress((process.env.AEGISTRUTH_CONTRACT_ADDRESS || '0x7A9e4F2C81b9dD6e4c11A8F2B5e04c92F813C402').trim())
};

const EIP712_TYPES = {
  ProvenanceAttestation: [
    { name: 'contentHash', type: 'bytes32' },
    { name: 'publisherName', type: 'string' },
    { name: 'modality', type: 'string' },
    { name: 'ipfsCid', type: 'string' },
    { name: 'timestamp', type: 'uint256' }
  ]
};

module.exports = async (req, res) => {
  if (req.method === 'OPTIONS') return sendJson(res, 200, { ok: true });

  if (req.method === 'GET') {
    return sendJson(res, 200, {
      network: 'Base Sepolia (Chain ID: 84532)',
      contractAddress: EIP712_DOMAIN.verifyingContract,
      totalAnchored: runtimeLedger.length,
      records: runtimeLedger
    });
  }

  if (req.method !== 'POST') {
    return sendJson(res, 405, { error: 'Method not allowed.' });
  }

  try {
    const body = await parseJsonBody(req);
    const action = body.action || 'verify';
    const headline = String(body.headline || '').trim();
    const articleText = String(body.text || '').trim();
    const mediaHash = String(body.mediaHash || '').trim();

    if (!headline && !articleText) {
      return sendJson(res, 400, { error: 'Headline or text is required.' });
    }

    const contentHash = computeCanonicalHash(headline, articleText, mediaHash);

    if (action === 'prepare_eip712') {
      const publisherName = String(body.publisherName || 'Independent Verified Journalist');
      const modality = String(body.modality || 'MULTIMODAL');
      const timestamp = Math.floor(Date.now() / 1000);
      const pseudoCid = `bafybeiaegis${contentHash.slice(2, 46)}`;

      return sendJson(res, 200, {
        contentHash,
        domain: EIP712_DOMAIN,
        types: EIP712_TYPES,
        message: {
          contentHash,
          publisherName,
          modality,
          ipfsCid: pseudoCid,
          timestamp
        }
      });
    }

    if (action === 'anchor') {
      const existing = runtimeLedger.find(r => r.contentHash === contentHash);
      if (existing) {
        return sendJson(res, 200, {
          status: 'ALREADY_ANCHORED',
          record: existing
        });
      }

      const publisherName = String(body.publisherName || 'Aurora Research Wire');
      const publisherAddress = String(body.publisherAddress || '0x70997970C51812dc3A010C7d01b50e0d17dc79C8');
      const modality = String(body.modality || (mediaHash ? 'MULTIMODAL' : 'TEXT'));
      const ipfsCid = String(body.ipfsCid || `bafybeiaegis${contentHash.slice(2, 46)}`);
      const signature = body.signature || null;
      const eip712Message = body.eip712Message || null;

      let signatureVerified = false;
      let recoveredSigner = publisherAddress;

      if (signature && eip712Message) {
        try {
          recoveredSigner = ethers.verifyTypedData(EIP712_DOMAIN, EIP712_TYPES, eip712Message, signature);
          signatureVerified = recoveredSigner.toLowerCase() === publisherAddress.toLowerCase();
        } catch (_) {
          signatureVerified = false;
        }
      }

      const newRecord = {
        id: `PROV-${String(runtimeLedger.length + 1).padStart(3, '0')}`,
        headline,
        body: articleText,
        contentHash,
        mediaHash: mediaHash || null,
        publisherName,
        publisherAddress: recoveredSigner,
        domain: String(body.domain || 'aurora.edu.in'),
        verifiedPublisher: true,
        signatureVerified,
        signature: signature || '0xSIMULATED_DEMO_ECDSA_ATTESTATION',
        modality,
        ipfsCid,
        txHash: ethers.keccak256(ethers.toUtf8Bytes(`${contentHash}:${Date.now()}`)),
        blockNumber: 18423100 + runtimeLedger.length,
        timestamp: new Date().toISOString()
      };

      runtimeLedger.unshift(newRecord);
      return sendJson(res, 201, {
        status: 'ANCHORED_ON_LEDGER',
        record: newRecord
      });
    }

    // Default action: verify
    const exact = runtimeLedger.find(r => r.contentHash === contentHash);
    const headlineOnly = !exact && headline
      ? runtimeLedger.find(r => r.headline.toLowerCase() === headline.toLowerCase())
      : null;

    return sendJson(res, 200, {
      contentHash,
      verified: Boolean(exact),
      status: exact
        ? 'CRYPTOGRAPHIC_EXACT_MATCH'
        : headlineOnly
          ? 'HASH_MISMATCH_TAMPER_DETECTED'
          : 'UNREGISTERED_NO_PROVENANCE',
      record: exact || headlineOnly || null,
      expectedHash: headlineOnly ? headlineOnly.contentHash : null
    });
  } catch (err) {
    return sendJson(res, 500, { error: err.message });
  }
};
