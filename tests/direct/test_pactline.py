import json


PROPOSED_TEXT = (
    "Supplier will publish batch-level recovery certificates, chain-of-custody "
    "records, testing laboratory identity, and a signed dispatch manifest before "
    "every shipment leaves the facility."
)
RATIONALE = (
    "The revision adds a testable publication moment and identifies the verification "
    "source without weakening the existing provenance duty."
)
STANDARD = (
    "Public certificate URLs, dispatch manifest, batch identity, and named laboratory "
    "report must be independently reproducible."
)
STATEMENT = (
    "The complete certificate set and signed dispatch record were published before "
    "shipment, including batch identity, custody signatures, and laboratory provenance."
)


def deploy(direct_vm, direct_deploy, sender):
    direct_vm.sender = sender
    return direct_deploy("contracts/pactline.py")


def as_address(contract, raw):
    return type(contract.get_parties()[0].owner)(raw)


def mock_clause(direct_vm, verdict="ACCEPT"):
    direct_vm.mock_llm(
        r".*neutral bilateral contract drafting panel.*",
        json.dumps(
            {
                "verdict": verdict,
                "compatibility": 91 if verdict != "REJECT" else 18,
                "preserves_purpose": verdict != "REJECT",
                "balanced": verdict != "REJECT",
                "testable": verdict != "REJECT",
                "analysis": "The revision preserves allocation of risk and makes provenance independently testable.",
                "merged_text": "Supplier must publish batch-level recovery certificates, chain-of-custody records, laboratory identity, and a signed dispatch manifest before each shipment.",
            }
        ),
    )


def mock_evidence(direct_vm, verdict="FULFILLED"):
    direct_vm.mock_web(
        r".*evidence.example.*",
        {
            "status": 200,
            "body": json.dumps(
                {
                    "obligation_id": "OBL-0001",
                    "batch": "RSM-2026-071",
                    "certificate": "CERT-4481",
                    "custody_signatures": ["supplier", "carrier"],
                    "laboratory": "Independent Materials Lab",
                    "dispatch_manifest": "DSP-0914",
                }
            ),
        },
    )
    direct_vm.mock_llm(
        r".*independent contractual evidence reviewer.*",
        json.dumps(
            {
                "verdict": verdict,
                "confidence": 90,
                "evidence_valid": True,
                "standard_met": verdict == "FULFILLED",
                "analysis": "Fetched evidence identifies the obligation and provides reproducible certificate, custody, laboratory, and dispatch records.",
            }
        ),
    )


def create_bilateral_obligation(contract, direct_vm, alice, bob):
    direct_vm.sender = alice
    contract.transfer_party("PAR-0002", as_address(contract, bob))
    proposal_id = contract.propose_clause(
        "AGR-0001", "CLA-0001", "PAR-0001", PROPOSED_TEXT, RATIONALE
    )
    mock_clause(direct_vm)
    direct_vm.sender = bob
    contract.resolve_clause(proposal_id, "PAR-0002", "PAR-0001", STANDARD, 30)
    return proposal_id


def test_seeded_register_is_consistent(direct_vm, direct_deploy, direct_alice):
    contract = deploy(direct_vm, direct_deploy, direct_alice)
    agreements = contract.get_agreements()
    assert contract.get_overview()["agreements"] == 5
    assert len(contract.get_clauses()) == 8
    assert agreements[1].status == "ACTIVE"
    assert agreements[1].signature_count == 2
    assert agreements[1].party_a_signed and agreements[1].party_b_signed


def test_party_registration_and_transfer(direct_vm, direct_deploy, direct_alice, direct_bob):
    contract = deploy(direct_vm, direct_deploy, direct_alice)
    direct_vm.sender = direct_bob
    assert contract.register_party("Civic Fabrication Union", "REVIEWER", "Canada") == "PAR-0004"
    direct_vm.sender = direct_alice
    contract.transfer_party("PAR-0001", as_address(contract, direct_bob))
    assert contract.get_parties()[0].owner == as_address(contract, direct_bob)


def test_only_initiating_party_owner_can_open_agreement(direct_vm, direct_deploy, direct_alice, direct_bob):
    contract = deploy(direct_vm, direct_deploy, direct_alice)
    direct_vm.sender = direct_bob
    party_b = contract.register_party("Independent Buyer Forum", "BUYER", "Canada")
    with direct_vm.expect_revert("Wallet does not own party PAR-0001"):
        contract.open_agreement(
            "Unauthorized framework",
            "A detailed agreement summary that is long enough but is initiated without authority.",
            "PAR-0001",
            party_b,
        )


def test_each_party_countersigns_its_own_slot(direct_vm, direct_deploy, direct_alice, direct_bob):
    contract = deploy(direct_vm, direct_deploy, direct_alice)
    direct_vm.sender = direct_bob
    party_b = contract.register_party("Independent Buyer Forum", "BUYER", "Canada")
    direct_vm.sender = direct_alice
    agreement_id = contract.open_agreement(
        "Bilateral materials framework",
        "A bilateral purchasing agreement with separate owners and independently bound signature slots.",
        "PAR-0001",
        party_b,
    )
    contract.countersign(agreement_id, "PAR-0001")
    direct_vm.sender = direct_bob
    with direct_vm.expect_revert("Wallet does not own party PAR-0001"):
        contract.countersign(agreement_id, "PAR-0001")
    contract.countersign(agreement_id, party_b)
    agreement = contract.get_agreements()[-1]
    assert agreement.status == "ACTIVE"
    assert agreement.party_a_signed and agreement.party_b_signed


def test_only_counterparty_resolves_proposal(direct_vm, direct_deploy, direct_alice, direct_bob):
    contract = deploy(direct_vm, direct_deploy, direct_alice)
    direct_vm.sender = direct_alice
    contract.transfer_party("PAR-0002", as_address(contract, direct_bob))
    proposal_id = contract.propose_clause(
        "AGR-0001", "CLA-0001", "PAR-0001", PROPOSED_TEXT, RATIONALE
    )
    mock_clause(direct_vm)
    with direct_vm.expect_revert("Counterparty must resolve"):
        contract.resolve_clause(proposal_id, "PAR-0001", "PAR-0001", STANDARD, 30)
    direct_vm.sender = direct_bob
    contract.resolve_clause(proposal_id, "PAR-0002", "PAR-0001", STANDARD, 30)
    proposal = contract.get_proposals()[0]
    assert proposal.verdict == "ACCEPT"
    assert proposal.proposer_party == "PAR-0001"
    assert proposal.resolver_party == "PAR-0002"


def test_rejected_clause_creates_no_obligation(direct_vm, direct_deploy, direct_alice, direct_bob):
    contract = deploy(direct_vm, direct_deploy, direct_alice)
    direct_vm.sender = direct_alice
    contract.transfer_party("PAR-0002", as_address(contract, direct_bob))
    proposal_id = contract.propose_clause(
        "AGR-0001", "CLA-0001", "PAR-0001", PROPOSED_TEXT, RATIONALE
    )
    mock_clause(direct_vm, "REJECT")
    direct_vm.sender = direct_bob
    contract.resolve_clause(proposal_id, "PAR-0002", "PAR-0001", STANDARD, 30)
    assert contract.get_proposals()[0].verdict == "REJECT"
    assert len(contract.get_obligations()) == 0


def test_obsolete_clause_proposal_cannot_mutate_newer_version(direct_vm, direct_deploy, direct_alice, direct_bob):
    contract = deploy(direct_vm, direct_deploy, direct_alice)
    direct_vm.sender = direct_alice
    contract.transfer_party("PAR-0002", as_address(contract, direct_bob))
    first = contract.propose_clause("AGR-0001", "CLA-0001", "PAR-0001", PROPOSED_TEXT, RATIONALE)
    second = contract.propose_clause("AGR-0001", "CLA-0001", "PAR-0001", PROPOSED_TEXT + " Records remain public.", RATIONALE)
    mock_clause(direct_vm)
    direct_vm.sender = direct_bob
    contract.resolve_clause(first, "PAR-0002", "PAR-0001", STANDARD, 30)
    with direct_vm.expect_revert("obsolete clause version"):
        contract.resolve_clause(second, "PAR-0002", "PAR-0001", STANDARD, 30)
    assert contract.get_clauses()[0].version == 2


def test_only_responsible_party_submits_evidence(direct_vm, direct_deploy, direct_alice, direct_bob):
    contract = deploy(direct_vm, direct_deploy, direct_alice)
    create_bilateral_obligation(contract, direct_vm, direct_alice, direct_bob)
    direct_vm.sender = direct_bob
    with direct_vm.expect_revert("Wallet does not own party PAR-0001"):
        contract.submit_attestation("OBL-0001", STATEMENT, "https://evidence.example/package.json")
    direct_vm.sender = direct_alice
    assert contract.submit_attestation("OBL-0001", STATEMENT, "https://evidence.example/package.json") == "ATT-0001"


def test_new_attestation_marks_previous_pending_one_stale(direct_vm, direct_deploy, direct_alice, direct_bob):
    contract = deploy(direct_vm, direct_deploy, direct_alice)
    create_bilateral_obligation(contract, direct_vm, direct_alice, direct_bob)
    direct_vm.sender = direct_alice
    first = contract.submit_attestation("OBL-0001", STATEMENT, "https://evidence.example/v1.json")
    second = contract.submit_attestation("OBL-0001", STATEMENT + " This package supersedes the prior upload.", "https://evidence.example/v2.json")
    attestations = contract.get_attestations()
    assert attestations[0].status == "STALE"
    assert attestations[1].status == "PENDING"
    assert contract.get_obligations()[0].attestation_id == second
    direct_vm.sender = direct_bob
    with direct_vm.expect_revert("not pending"):
        contract.review_attestation(first, "PAR-0002")


def test_counterparty_review_fetches_evidence_and_applies_verdict_once(direct_vm, direct_deploy, direct_alice, direct_bob):
    contract = deploy(direct_vm, direct_deploy, direct_alice)
    create_bilateral_obligation(contract, direct_vm, direct_alice, direct_bob)
    direct_vm.sender = direct_alice
    attestation_id = contract.submit_attestation("OBL-0001", STATEMENT, "https://evidence.example/package.json")
    mock_evidence(direct_vm)
    direct_vm.sender = direct_alice
    with direct_vm.expect_revert("Counterparty must review"):
        contract.review_attestation(attestation_id, "PAR-0001")
    direct_vm.sender = direct_bob
    contract.review_attestation(attestation_id, "PAR-0002")
    obligation = contract.get_obligations()[0]
    attestation = contract.get_attestations()[0]
    assert obligation.status == "FULFILLED"
    assert attestation.evidence_valid and attestation.standard_met
    assert attestation.reviewer_party == "PAR-0002"
    assert contract.get_parties()[0].reputation == 81
    with direct_vm.expect_revert("not pending"):
        contract.review_attestation(attestation_id, "PAR-0002")
    assert contract.get_parties()[0].reputation == 81


def test_final_review_blocks_new_attestation(direct_vm, direct_deploy, direct_alice, direct_bob):
    contract = deploy(direct_vm, direct_deploy, direct_alice)
    create_bilateral_obligation(contract, direct_vm, direct_alice, direct_bob)
    direct_vm.sender = direct_alice
    attestation_id = contract.submit_attestation("OBL-0001", STATEMENT, "https://evidence.example/package.json")
    mock_evidence(direct_vm)
    direct_vm.sender = direct_bob
    contract.review_attestation(attestation_id, "PAR-0002")
    direct_vm.sender = direct_alice
    with direct_vm.expect_revert("final review"):
        contract.submit_attestation("OBL-0001", STATEMENT, "https://evidence.example/new.json")


def test_short_proposal_rejected(direct_vm, direct_deploy, direct_alice):
    contract = deploy(direct_vm, direct_deploy, direct_alice)
    with direct_vm.expect_revert("Proposed text"):
        contract.propose_clause(
            "AGR-0001", "CLA-0001", "PAR-0001", "Too short",
            "A rationale long enough but irrelevant to the missing clause text.",
        )
