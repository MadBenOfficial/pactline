import json

def deploy(direct_vm,direct_deploy,sender):
    direct_vm.sender=sender
    return direct_deploy("contracts/pactline.py")

def proposal(contract):
    return contract.propose_clause(
        "AGR-0001","CLA-0001",
        "Supplier will publish batch-level recovery certificates, chain-of-custody records, testing laboratory identity, and a signed dispatch manifest before every shipment leaves the facility.",
        "The revision adds a testable publication moment and identifies the verification source without weakening the existing provenance duty."
    )

def mock_clause(direct_vm,verdict="ACCEPT"):
    direct_vm.mock_llm(r".*neutral contract drafting panel.*",json.dumps({
        "verdict":verdict,"compatibility":91,"analysis":"The revision preserves both parties' allocation of risk and makes provenance independently testable.",
        "merged_text":"Supplier must publish batch-level recovery certificates, chain-of-custody records, laboratory identity, and a signed dispatch manifest before each shipment."
    }))

def mock_evidence_review(direct_vm,verdict="FULFILLED"):
    direct_vm.mock_llm(r".*Judge evidence of a contractual obligation.*",json.dumps({
        "verdict":verdict,"confidence":88,"analysis":"Evidence is specific, public, and tied to every required artifact."
    }))

def mock_web_evidence(direct_vm):
    direct_vm.mock_web(r".*github\.com/MadBenOfficial/pactline.*",
        {"status":200,"body":"<html><body>Recovery certificates, chain-of-custody records, and signed dispatch manifest published before shipment.</body></html>"})

def test_seeded_agreements(direct_vm,direct_deploy,direct_alice):
    c=deploy(direct_vm,direct_deploy,direct_alice)
    assert c.get_overview()["agreements"]==5
    assert len(c.get_clauses())==8
    assert c.get_agreements()[1].status=="ACTIVE"

def test_register_party(direct_vm,direct_deploy,direct_alice,direct_bob):
    c=deploy(direct_vm,direct_deploy,direct_alice);direct_vm.sender=direct_bob
    assert c.register_party("Civic Fabrication Union","REVIEWER","Canada")=="PAR-0004"
    assert c.get_parties()[-1].reputation==60

def test_invalid_agreement_parties(direct_vm,direct_deploy,direct_alice):
    c=deploy(direct_vm,direct_deploy,direct_alice)
    with direct_vm.expect_revert("Invalid parties"):
        c.open_agreement("Invalid self-dealing agreement","A long enough summary for the invalid self-dealing test case that passes validation length.","PAR-0001","PAR-0001")

def test_unauthorized_open_agreement(direct_vm,direct_deploy,direct_alice,direct_bob):
    c=deploy(direct_vm,direct_deploy,direct_alice)
    direct_vm.sender=direct_bob
    with direct_vm.expect_revert("Not authorized"):
        c.open_agreement("Unauthorized agreement","A summary long enough to pass validation for the unauthorized party test case.","PAR-0001","PAR-0002")

def test_clause_consensus_creates_obligation(direct_vm,direct_deploy,direct_alice):
    c=deploy(direct_vm,direct_deploy,direct_alice);pid=proposal(c);mock_clause(direct_vm)
    c.resolve_clause(pid,"PAR-0001","Public certificate URLs, dispatch manifest, and named laboratory report must be independently reproducible.",30)
    assert c.get_proposals()[0].verdict=="ACCEPT"
    assert c.get_clauses()[0].version==2
    assert c.get_obligations()[0].status=="OPEN"

def test_rejected_clause_creates_no_obligation(direct_vm,direct_deploy,direct_alice):
    c=deploy(direct_vm,direct_deploy,direct_alice);pid=proposal(c);mock_clause(direct_vm,"REJECT")
    c.resolve_clause(pid,"PAR-0001","Public certificate URLs and signed dispatch manifests must be independently reproducible.",30)
    assert c.get_proposals()[0].verdict=="REJECT"
    assert len(c.get_obligations())==0

def test_attestation_fulfillment_updates_state(direct_vm,direct_deploy,direct_alice):
    c=deploy(direct_vm,direct_deploy,direct_alice);pid=proposal(c);mock_clause(direct_vm)
    c.resolve_clause(pid,"PAR-0001","Public certificate URLs, dispatch manifest, and named laboratory report must be independently reproducible.",30)
    mock_web_evidence(direct_vm)
    aid=c.submit_attestation("OBL-0001","The complete certificate set and signed dispatch record were published before shipment, including batch identity and laboratory provenance.","https://github.com/MadBenOfficial/pactline")
    mock_evidence_review(direct_vm)
    c.review_attestation(aid)
    assert c.get_obligations()[0].status=="FULFILLED"
    assert c.get_parties()[0].reputation==81

def test_short_proposal_rejected(direct_vm,direct_deploy,direct_alice):
    c=deploy(direct_vm,direct_deploy,direct_alice)
    with direct_vm.expect_revert("Proposed text"):
        c.propose_clause("AGR-0001","CLA-0001","Too short","A rationale long enough but irrelevant to the missing clause text.")
