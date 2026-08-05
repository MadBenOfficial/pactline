# { "Depends": "py-genlayer:1jb45aa8ynh2a9c9xn3b7qqh8sm5q93hwfp7jqmwsfhh8jpz09h6" }

from dataclasses import dataclass
from datetime import datetime, timezone
from genlayer import *

ERR = "[EXPECTED]"
LLM = "[LLM_ERROR]"


@allow_storage
@dataclass
class Party:
    id: str
    owner: Address
    name: str
    role: str
    jurisdiction: str
    reputation: u32


@allow_storage
@dataclass
class Agreement:
    id: str
    title: str
    summary: str
    party_a: str
    party_b: str
    status: str
    clause_count: u32
    signature_count: u32
    created_at: u64
    party_a_signed: bool
    party_b_signed: bool


@allow_storage
@dataclass
class Clause:
    id: str
    agreement_id: str
    heading: str
    canonical_text: str
    version: u32
    status: str


@allow_storage
@dataclass
class Proposal:
    id: str
    agreement_id: str
    clause_id: str
    proposer: Address
    proposer_party: str
    resolver_party: str
    base_clause_version: u32
    proposed_text: str
    rationale: str
    status: str
    verdict: str
    compatibility: u32
    analysis: str
    merged_text: str
    obligation_id: str
    created_at: u64


@allow_storage
@dataclass
class Obligation:
    id: str
    agreement_id: str
    clause_id: str
    clause_version: u32
    responsible_party: str
    description: str
    evidence_standard: str
    due_days: u32
    status: str
    attestation_id: str
    attestation_sequence: u32
    reviewed_at: u64


@allow_storage
@dataclass
class Attestation:
    id: str
    obligation_id: str
    submitter_party: str
    reviewer_party: str
    sequence: u32
    clause_version: u32
    statement: str
    evidence_url: str
    status: str
    verdict: str
    confidence: u32
    evidence_valid: bool
    standard_met: bool
    analysis: str
    submitted_at: u64
    reviewed_at: u64


class Pactline(gl.Contract):
    parties: TreeMap[str, Party]
    agreements: TreeMap[str, Agreement]
    clauses: TreeMap[str, Clause]
    proposals: TreeMap[str, Proposal]
    obligations: TreeMap[str, Obligation]
    attestations: TreeMap[str, Attestation]
    party_ids: DynArray[str]
    agreement_ids: DynArray[str]
    clause_ids: DynArray[str]
    proposal_ids: DynArray[str]
    obligation_ids: DynArray[str]
    attestation_ids: DynArray[str]

    def __init__(self):
        self.party_ids = []
        self.agreement_ids = []
        self.clause_ids = []
        self.proposal_ids = []
        self.obligation_ids = []
        self.attestation_ids = []
        owner = gl.message.sender_address
        self._party("PAR-0001", owner, "Northline Materials", "SUPPLIER", "EU", 76)
        self._party("PAR-0002", owner, "Common Works Assembly", "BUYER", "UK", 84)
        self._party("PAR-0003", owner, "Open Harbor Logistics", "CARRIER", "US", 71)
        self._agreement("AGR-0001", "Recovered steel framework", "Terms for certified recovered steel across three civic builds.", "PAR-0001", "PAR-0002", "NEGOTIATING")
        self._agreement("AGR-0002", "Port emissions compact", "Shared measurement and reduction duties for harbor freight.", "PAR-0002", "PAR-0003", "ACTIVE")
        self._agreement("AGR-0003", "Repairability procurement standard", "Component access, documentation, and repair response duties.", "PAR-0001", "PAR-0002", "ACTIVE")
        self._agreement("AGR-0004", "Cold-chain continuity accord", "Escalation and custody terms for temperature-sensitive freight.", "PAR-0001", "PAR-0003", "NEGOTIATING")
        self._agreement("AGR-0005", "Regional apprenticeship covenant", "Training delivery and placement obligations across suppliers.", "PAR-0001", "PAR-0002", "DRAFT")
        self._clause("CLA-0001", "AGR-0001", "Material provenance", "Supplier will provide batch-level recovery certificates and chain-of-custody records before dispatch.", "CANONICAL")
        self._clause("CLA-0002", "AGR-0001", "Acceptance window", "Buyer has ten business days after delivery to verify grade and provenance evidence.", "CANONICAL")
        self._clause("CLA-0003", "AGR-0002", "Emissions baseline", "Parties publish monthly route-level fuel and verified emissions factors in a shared public register.", "CANONICAL")
        self._clause("CLA-0004", "AGR-0002", "Corrective action", "A variance above eight percent requires a named owner, remedy plan, and thirty-day verification.", "CANONICAL")
        self._clause("CLA-0005", "AGR-0003", "Service documentation", "Supplier maintains repair manuals and diagnostic specifications for seven years.", "CANONICAL")
        self._clause("CLA-0006", "AGR-0004", "Temperature excursion", "Carrier reports any threshold excursion within two hours with sensor evidence and custody context.", "CANONICAL")
        self._clause("CLA-0007", "AGR-0005", "Training minimum", "Each participating supplier funds supervised placements with published learning outcomes.", "DRAFT")
        self._clause("CLA-0008", "AGR-0005", "Placement reporting", "Completion, paid hours, and placement outcomes are reported quarterly.", "DRAFT")

    def _now(self) -> u64:
        return u64(int(datetime.now(timezone.utc).timestamp()))

    def _text(self, value: str, name: str, lower: int, upper: int):
        if len(value.strip()) < lower or len(value.strip()) > upper:
            raise gl.vm.UserError(f"{ERR} {name} must be {lower}-{upper} characters")

    def _party(self, party_id: str, owner: Address, name: str, role: str, jurisdiction: str, reputation: int):
        self.party_ids.append(party_id)
        self.parties[party_id] = Party(party_id, owner, name, role, jurisdiction, u32(reputation))

    def _agreement(self, agreement_id: str, title: str, summary: str, party_a: str, party_b: str, status: str):
        active = status == "ACTIVE"
        signatures = u32(2 if active else 0)
        self.agreement_ids.append(agreement_id)
        self.agreements[agreement_id] = Agreement(
            agreement_id, title, summary, party_a, party_b, status,
            u32(0), signatures, self._now(), active, active,
        )

    def _clause(self, clause_id: str, agreement_id: str, heading: str, text: str, status: str):
        self.clause_ids.append(clause_id)
        self.clauses[clause_id] = Clause(clause_id, agreement_id, heading, text, u32(1), status)
        agreement = self.agreements[agreement_id]
        agreement.clause_count += u32(1)
        self.agreements[agreement_id] = agreement

    def _require_party_owner(self, party_id: str):
        if party_id not in self.parties:
            raise gl.vm.UserError(f"{ERR} Party not found")
        if self.parties[party_id].owner != gl.message.sender_address:
            raise gl.vm.UserError(f"{ERR} Wallet does not own party {party_id}")

    def _require_agreement_party(self, agreement_id: str, party_id: str):
        if agreement_id not in self.agreements:
            raise gl.vm.UserError(f"{ERR} Agreement not found")
        agreement = self.agreements[agreement_id]
        if party_id not in (agreement.party_a, agreement.party_b):
            raise gl.vm.UserError(f"{ERR} Party is not bound to this agreement")
        self._require_party_owner(party_id)

    def _counterparty(self, agreement: Agreement, party_id: str) -> str:
        if party_id == agreement.party_a:
            return agreement.party_b
        if party_id == agreement.party_b:
            return agreement.party_a
        raise gl.vm.UserError(f"{ERR} Party is not bound to this agreement")

    @gl.public.write
    def register_party(self, name: str, role: str, jurisdiction: str) -> str:
        self._text(name, "Name", 3, 80)
        self._text(role, "Role", 3, 40)
        self._text(jurisdiction, "Jurisdiction", 2, 60)
        party_id = f"PAR-{len(self.party_ids) + 1:04d}"
        self._party(party_id, gl.message.sender_address, name.strip(), role.strip().upper(), jurisdiction.strip(), 60)
        return party_id

    @gl.public.write
    def transfer_party(self, party_id: str, new_owner: Address) -> None:
        self._require_party_owner(party_id)
        if new_owner == gl.message.sender_address:
            raise gl.vm.UserError(f"{ERR} New owner must be different")
        party = self.parties[party_id]
        party.owner = new_owner
        self.parties[party_id] = party

    @gl.public.write
    def open_agreement(self, title: str, summary: str, party_a: str, party_b: str) -> str:
        self._text(title, "Title", 5, 100)
        self._text(summary, "Summary", 40, 700)
        if party_a == party_b or party_b not in self.parties:
            raise gl.vm.UserError(f"{ERR} Invalid parties")
        self._require_party_owner(party_a)
        agreement_id = f"AGR-{len(self.agreement_ids) + 1:04d}"
        self._agreement(agreement_id, title.strip(), summary.strip(), party_a, party_b, "DRAFT")
        return agreement_id

    @gl.public.write
    def propose_clause(self, agreement_id: str, clause_id: str, proposer_party: str, proposed_text: str, rationale: str) -> str:
        if clause_id not in self.clauses:
            raise gl.vm.UserError(f"{ERR} Clause not found")
        if self.clauses[clause_id].agreement_id != agreement_id:
            raise gl.vm.UserError(f"{ERR} Clause mismatch")
        self._require_agreement_party(agreement_id, proposer_party)
        self._text(proposed_text, "Proposed text", 60, 1800)
        self._text(rationale, "Rationale", 30, 900)
        clause = self.clauses[clause_id]
        proposal_id = f"PRO-{len(self.proposal_ids) + 1:04d}"
        self.proposal_ids.append(proposal_id)
        self.proposals[proposal_id] = Proposal(
            proposal_id, agreement_id, clause_id, gl.message.sender_address,
            proposer_party, "", clause.version, proposed_text.strip(), rationale.strip(),
            "PENDING", "", u32(0), "", "", "", self._now(),
        )
        return proposal_id

    @gl.public.write
    def resolve_clause(self, proposal_id: str, resolver_party: str, responsible_party: str, evidence_standard: str, due_days: u32) -> None:
        if proposal_id not in self.proposals:
            raise gl.vm.UserError(f"{ERR} Proposal not found")
        proposal = self.proposals[proposal_id]
        if proposal.status != "PENDING":
            raise gl.vm.UserError(f"{ERR} Proposal is not pending")
        agreement = self.agreements[proposal.agreement_id]
        expected_resolver = self._counterparty(agreement, proposal.proposer_party)
        if resolver_party != expected_resolver:
            raise gl.vm.UserError(f"{ERR} Counterparty must resolve this proposal")
        self._require_party_owner(resolver_party)
        if responsible_party not in (agreement.party_a, agreement.party_b):
            raise gl.vm.UserError(f"{ERR} Responsible party is not bound to this agreement")
        self._text(evidence_standard, "Evidence standard", 30, 700)
        if due_days < u32(1) or due_days > u32(365):
            raise gl.vm.UserError(f"{ERR} Due days must be 1-365")
        clause = self.clauses[proposal.clause_id]
        if clause.version != proposal.base_clause_version:
            proposal.status = "STALE"
            self.proposals[proposal.id] = proposal
            raise gl.vm.UserError(f"{ERR} Proposal targets an obsolete clause version")

        prompt = f"""Act as a neutral bilateral contract drafting panel. Independently decide whether the proposed revision preserves the agreement purpose and produces balanced, specific, testable duties.
AGREEMENT: {agreement.title}: {agreement.summary}
CANONICAL VERSION: {clause.version}
CANONICAL CLAUSE: {clause.canonical_text}
PROPOSED REVISION: {proposal.proposed_text}
RATIONALE: {proposal.rationale}
Return JSON {{"verdict":"ACCEPT"|"COUNTER"|"REJECT","compatibility":0-100,"preserves_purpose":true|false,"balanced":true|false,"testable":true|false,"analysis":"substantive reasoning under 500 chars","merged_text":"enforceable clause under 900 chars"}}.
ACCEPT only if all three criteria are true. COUNTER only if a safe precise merge repairs the defect. REJECT contradictory, one-sided, vague, or unverifiable language."""

        def assess() -> dict:
            result = gl.nondet.exec_prompt(prompt, response_format="json")
            if not isinstance(result, dict):
                raise gl.vm.UserError(f"{LLM} Invalid clause assessment")
            verdict = str(result.get("verdict", "")).upper()
            if verdict not in ("ACCEPT", "COUNTER", "REJECT"):
                raise gl.vm.UserError(f"{LLM} Invalid clause verdict")
            merged = str(result.get("merged_text", ""))[:900]
            if verdict != "REJECT" and len(merged.strip()) < 60:
                raise gl.vm.UserError(f"{LLM} Missing enforceable merged clause")
            return {
                "verdict": verdict,
                "compatibility": max(0, min(100, int(result.get("compatibility", 0)))),
                "preserves_purpose": bool(result.get("preserves_purpose", False)),
                "balanced": bool(result.get("balanced", False)),
                "testable": bool(result.get("testable", False)),
                "analysis": str(result.get("analysis", ""))[:500],
                "merged_text": merged,
            }

        def validate(leaders_result: gl.vm.Result) -> bool:
            if not isinstance(leaders_result, gl.vm.Return):
                return False
            try:
                leader = leaders_result.calldata
                own = assess()
                return (
                    own["verdict"] == leader["verdict"]
                    and own["preserves_purpose"] == leader["preserves_purpose"]
                    and own["balanced"] == leader["balanced"]
                    and own["testable"] == leader["testable"]
                    and abs(own["compatibility"] - int(leader["compatibility"])) <= 15
                )
            except Exception:
                return False

        result = gl.vm.run_nondet_unsafe(assess, validate)
        proposal.resolver_party = resolver_party
        proposal.verdict = result["verdict"]
        proposal.compatibility = u32(result["compatibility"])
        proposal.analysis = result["analysis"]
        proposal.merged_text = result["merged_text"]
        proposal.status = "RESOLVED"
        if proposal.verdict != "REJECT":
            clause.canonical_text = proposal.merged_text
            clause.version += u32(1)
            clause.status = "CANONICAL"
            self.clauses[clause.id] = clause
            obligation_id = f"OBL-{len(self.obligation_ids) + 1:04d}"
            self.obligation_ids.append(obligation_id)
            self.obligations[obligation_id] = Obligation(
                obligation_id, agreement.id, clause.id, clause.version,
                responsible_party, clause.canonical_text, evidence_standard.strip(),
                due_days, "OPEN", "", u32(0), u64(0),
            )
            proposal.obligation_id = obligation_id
        self.proposals[proposal.id] = proposal

    @gl.public.write
    def countersign(self, agreement_id: str, signing_party: str) -> None:
        self._require_agreement_party(agreement_id, signing_party)
        agreement = self.agreements[agreement_id]
        if agreement.signature_count >= u32(2):
            raise gl.vm.UserError(f"{ERR} Agreement already signed")
        if signing_party == agreement.party_a:
            if agreement.party_a_signed:
                raise gl.vm.UserError(f"{ERR} Party A already signed")
            agreement.party_a_signed = True
        else:
            if agreement.party_b_signed:
                raise gl.vm.UserError(f"{ERR} Party B already signed")
            agreement.party_b_signed = True
        agreement.signature_count += u32(1)
        agreement.status = "ACTIVE" if agreement.signature_count == u32(2) else "NEGOTIATING"
        self.agreements[agreement_id] = agreement

    @gl.public.write
    def submit_attestation(self, obligation_id: str, statement: str, evidence_url: str) -> str:
        if obligation_id not in self.obligations:
            raise gl.vm.UserError(f"{ERR} Obligation not found")
        obligation = self.obligations[obligation_id]
        if obligation.status not in ("OPEN", "REMEDY"):
            raise gl.vm.UserError(f"{ERR} Obligation has a final review")
        self._require_party_owner(obligation.responsible_party)
        self._text(statement, "Statement", 80, 1800)
        if not evidence_url.startswith("https://"):
            raise gl.vm.UserError(f"{ERR} Evidence URL must use HTTPS")
        if obligation.attestation_id:
            previous = self.attestations[obligation.attestation_id]
            if previous.status == "PENDING":
                previous.status = "STALE"
                self.attestations[previous.id] = previous
        obligation.attestation_sequence += u32(1)
        attestation_id = f"ATT-{len(self.attestation_ids) + 1:04d}"
        self.attestation_ids.append(attestation_id)
        self.attestations[attestation_id] = Attestation(
            attestation_id, obligation_id, obligation.responsible_party, "",
            obligation.attestation_sequence, obligation.clause_version,
            statement.strip(), evidence_url.strip(), "PENDING", "", u32(0),
            False, False, "", self._now(), u64(0),
        )
        obligation.attestation_id = attestation_id
        self.obligations[obligation.id] = obligation
        return attestation_id

    @gl.public.write
    def review_attestation(self, attestation_id: str, reviewer_party: str) -> None:
        if attestation_id not in self.attestations:
            raise gl.vm.UserError(f"{ERR} Attestation not found")
        attestation = self.attestations[attestation_id]
        obligation = self.obligations[attestation.obligation_id]
        agreement = self.agreements[obligation.agreement_id]
        expected_reviewer = self._counterparty(agreement, obligation.responsible_party)
        if reviewer_party != expected_reviewer:
            raise gl.vm.UserError(f"{ERR} Counterparty must review this attestation")
        self._require_party_owner(reviewer_party)
        if attestation.status != "PENDING":
            raise gl.vm.UserError(f"{ERR} Attestation is not pending")
        if obligation.attestation_id != attestation.id or obligation.attestation_sequence != attestation.sequence:
            raise gl.vm.UserError(f"{ERR} A newer attestation superseded this evidence")
        if obligation.status not in ("OPEN", "REMEDY"):
            raise gl.vm.UserError(f"{ERR} Obligation has a final review")
        if attestation.clause_version != obligation.clause_version:
            raise gl.vm.UserError(f"{ERR} Attestation targets an obsolete obligation version")

        def assess() -> dict:
            response = gl.nondet.web.get(attestation.evidence_url)
            if response.status < 200 or response.status >= 300:
                raise gl.vm.UserError(f"{ERR} Evidence URL returned HTTP {response.status}")
            evidence = response.body[:12000].decode("utf-8", errors="replace").strip()
            if len(evidence) < 80:
                raise gl.vm.UserError(f"{ERR} Evidence response is too short to verify")
            result = gl.nondet.exec_prompt(f"""Act as an independent contractual evidence reviewer. The evidence below was fetched directly from the submitted HTTPS URL. Determine whether it identifies this obligation, contains reproducible artifacts, and satisfies every material part of the evidence standard.
OBLIGATION ID: {obligation.id}
OBLIGATION VERSION: {obligation.clause_version}
OBLIGATION: {obligation.description}
EVIDENCE STANDARD: {obligation.evidence_standard}
SUBMITTER STATEMENT: {attestation.statement}
EVIDENCE URL: {attestation.evidence_url}
FETCHED EVIDENCE:
{evidence}
Return JSON {{"verdict":"FULFILLED"|"REMEDY"|"BREACHED","confidence":0-100,"evidence_valid":true|false,"standard_met":true|false,"analysis":"specific findings under 600 chars"}}.
FULFILLED requires valid fetched evidence and full coverage. REMEDY means credible but incomplete or correctable evidence. BREACHED means contradictory, fabricated, inaccessible in substance, or proof of non-performance.""", response_format="json")
            if not isinstance(result, dict):
                raise gl.vm.UserError(f"{LLM} Invalid evidence review")
            verdict = str(result.get("verdict", "")).upper()
            if verdict not in ("FULFILLED", "REMEDY", "BREACHED"):
                raise gl.vm.UserError(f"{LLM} Invalid evidence verdict")
            return {
                "verdict": verdict,
                "confidence": max(0, min(100, int(result.get("confidence", 0)))),
                "evidence_valid": bool(result.get("evidence_valid", False)),
                "standard_met": bool(result.get("standard_met", False)),
                "analysis": str(result.get("analysis", ""))[:600],
            }

        def validate(leaders_result: gl.vm.Result) -> bool:
            if not isinstance(leaders_result, gl.vm.Return):
                return False
            try:
                leader = leaders_result.calldata
                own = assess()
                return (
                    own["verdict"] == leader["verdict"]
                    and own["evidence_valid"] == leader["evidence_valid"]
                    and own["standard_met"] == leader["standard_met"]
                    and abs(own["confidence"] - int(leader["confidence"])) <= 15
                )
            except Exception:
                return False

        result = gl.vm.run_nondet_unsafe(assess, validate)
        attestation.reviewer_party = reviewer_party
        attestation.verdict = result["verdict"]
        attestation.confidence = u32(result["confidence"])
        attestation.evidence_valid = result["evidence_valid"]
        attestation.standard_met = result["standard_met"]
        attestation.analysis = result["analysis"]
        attestation.status = "RESOLVED"
        attestation.reviewed_at = self._now()
        obligation.status = result["verdict"]
        obligation.reviewed_at = attestation.reviewed_at
        responsible = self.parties[obligation.responsible_party]
        delta = 5 if result["verdict"] == "FULFILLED" else -5 if result["verdict"] == "REMEDY" else -18
        responsible.reputation = u32(max(0, min(100, int(responsible.reputation) + delta)))
        self.attestations[attestation.id] = attestation
        self.obligations[obligation.id] = obligation
        self.parties[responsible.id] = responsible

    @gl.public.view
    def get_overview(self) -> dict:
        return {
            "parties": len(self.party_ids),
            "agreements": len(self.agreement_ids),
            "active_agreements": sum(1 for item in self.agreement_ids if self.agreements[item].status == "ACTIVE"),
            "clauses": len(self.clause_ids),
            "proposals": len(self.proposal_ids),
            "pending_proposals": sum(1 for item in self.proposal_ids if self.proposals[item].status == "PENDING"),
            "obligations": len(self.obligation_ids),
            "open_obligations": sum(1 for item in self.obligation_ids if self.obligations[item].status in ("OPEN", "REMEDY")),
            "attestations": len(self.attestation_ids),
            "stale_attestations": sum(1 for item in self.attestation_ids if self.attestations[item].status == "STALE"),
        }

    @gl.public.view
    def get_parties(self) -> list:
        return [self.parties[item] for item in self.party_ids]

    @gl.public.view
    def get_agreements(self) -> list:
        return [self.agreements[item] for item in self.agreement_ids]

    @gl.public.view
    def get_clauses(self) -> list:
        return [self.clauses[item] for item in self.clause_ids]

    @gl.public.view
    def get_proposals(self) -> list:
        return [self.proposals[item] for item in self.proposal_ids]

    @gl.public.view
    def get_obligations(self) -> list:
        return [self.obligations[item] for item in self.obligation_ids]

    @gl.public.view
    def get_attestations(self) -> list:
        return [self.attestations[item] for item in self.attestation_ids]
