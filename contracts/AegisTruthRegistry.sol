// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

/**
 * @title AegisTruthRegistry
 * @notice On-Chain Media Provenance & Immutable Multi-Modal Forensic Audit Ledger on Base Sepolia (Chain ID: 84532)
 * @author Jeedimetla Charan (241U1R3026) & Rakesh Jakkula (214U1R3020) - Aurora University CSE-DS (LG09)
 */
contract AegisTruthRegistry {
    address public owner;

    struct PublisherProfile {
        string name;
        string domain;
        bool isVerified;
        uint256 trustScore; // 0 - 10000 basis points
        uint256 registeredAt;
    }

    struct ProvenanceRecord {
        bytes32 contentHash;      // keccak256 of canonical article / media payload
        bytes32 mediaPerceptualHash; // Image / frame fingerprint hash
        address publisher;
        string ipfsCid;           // Canonical metadata + original media bundle CID
        string modality;          // "TEXT", "IMAGE", "MULTIMODAL", "VIDEO"
        uint256 timestamp;
        bool exists;
    }

    struct ForensicAudit {
        bytes32 contentHash;
        uint8 authenticityScore;  // 0 (Fabricated) - 100 (Authentic)
        uint8 manipulationRisk;   // 0 - 100
        string primaryTechnique;  // e.g. "LLM_STYLE_MIMICRY", "ELA_IMAGE_SPLICE", "OUT_OF_CONTEXT", "VERIFIED_ORIGIN"
        string evidenceIpfsCid;   // Explainable AI + ELA heatmap + citation report on IPFS
        address auditor;
        uint256 auditedAt;
    }

    mapping(address => PublisherProfile) public publishers;
    mapping(bytes32 => ProvenanceRecord) public provenanceLedger;
    mapping(bytes32 => ForensicAudit[]) public auditHistory;
    bytes32[] public indexedHashes;

    event PublisherVerified(address indexed publisher, string name, string domain);
    event ProvenanceAnchored(
        bytes32 indexed contentHash,
        address indexed publisher,
        string ipfsCid,
        string modality,
        uint256 timestamp
    );
    event ForensicAuditLogged(
        bytes32 indexed contentHash,
        uint8 authenticityScore,
        uint8 manipulationRisk,
        string primaryTechnique,
        string evidenceIpfsCid,
        address indexed auditor
    );

    modifier onlyOwner() {
        require(msg.sender == owner, "AegisTruth: caller is not owner");
        _;
    }

    constructor() {
        owner = msg.sender;
    }

    function registerPublisher(
        address publisher,
        string calldata name,
        string calldata domain,
        uint256 initialTrustScore
    ) external onlyOwner {
        require(initialTrustScore <= 10000, "AegisTruth: invalid trust score");
        publishers[publisher] = PublisherProfile({
            name: name,
            domain: domain,
            isVerified: true,
            trustScore: initialTrustScore,
            registeredAt: block.timestamp
        });
        emit PublisherVerified(publisher, name, domain);
    }

    function anchorProvenance(
        bytes32 contentHash,
        bytes32 mediaPerceptualHash,
        string calldata ipfsCid,
        string calldata modality
    ) external {
        require(contentHash != bytes32(0), "AegisTruth: empty content hash");
        require(!provenanceLedger[contentHash].exists, "AegisTruth: provenance already anchored");

        provenanceLedger[contentHash] = ProvenanceRecord({
            contentHash: contentHash,
            mediaPerceptualHash: mediaPerceptualHash,
            publisher: msg.sender,
            ipfsCid: ipfsCid,
            modality: modality,
            timestamp: block.timestamp,
            exists: true
        });

        indexedHashes.push(contentHash);
        emit ProvenanceAnchored(contentHash, msg.sender, ipfsCid, modality, block.timestamp);
    }

    function logForensicAudit(
        bytes32 contentHash,
        uint8 authenticityScore,
        uint8 manipulationRisk,
        string calldata primaryTechnique,
        string calldata evidenceIpfsCid
    ) external {
        require(authenticityScore <= 100 && manipulationRisk <= 100, "AegisTruth: invalid bounds");

        auditHistory[contentHash].push(
            ForensicAudit({
                contentHash: contentHash,
                authenticityScore: authenticityScore,
                manipulationRisk: manipulationRisk,
                primaryTechnique: primaryTechnique,
                evidenceIpfsCid: evidenceIpfsCid,
                auditor: msg.sender,
                auditedAt: block.timestamp
            })
        );

        emit ForensicAuditLogged(
            contentHash,
            authenticityScore,
            manipulationRisk,
            primaryTechnique,
            evidenceIpfsCid,
            msg.sender
        );
    }

    function verifyContent(bytes32 contentHash)
        external
        view
        returns (
            bool anchored,
            address publisher,
            string memory publisherName,
            bool verifiedPublisher,
            string memory ipfsCid,
            uint256 timestamp,
            uint256 auditCount
        )
    {
        ProvenanceRecord memory rec = provenanceLedger[contentHash];
        PublisherProfile memory pub = publishers[rec.publisher];
        return (
            rec.exists,
            rec.publisher,
            pub.name,
            pub.isVerified,
            rec.ipfsCid,
            rec.timestamp,
            auditHistory[contentHash].length
        );
    }

    function getTotalAnchoredCount() external view returns (uint256) {
        return indexedHashes.length;
    }
}
