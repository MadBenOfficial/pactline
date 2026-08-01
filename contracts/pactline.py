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
    responsible_party: str
    description: str
    evidence_standard: str
    due_days: u32
    status: str
    attestation_id: str

@allow_storage
@dataclass
class Attestation:
    id: str
    obligation_id: str
    statement: str
    evidence_url: str
    status: str
    verdict: str
    confidence: u32
    analysis: str
    submitted_at: u64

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
        self.party_ids=[]; self.agreement_ids=[]; self.clause_ids=[]; self.proposal_ids=[]; self.obligation_ids=[]; self.attestation_ids=[]
        self._party("PAR-0001", gl.message.sender_address, "Northline Materials", "SUPPLIER", "EU", 76)
        self._party("PAR-0002", gl.message.sender_address, "Common Works Assembly", "BUYER", "UK", 84)
        self._party("PAR-0003", gl.message.sender_address, "Open Harbor Logistics", "CARRIER", "US", 71)
        self._agreement("AGR-0001","Recovered steel framework","Terms for certified recovered steel across three civic builds.","PAR-0001","PAR-0002","NEGOTIATING")
        self._agreement("AGR-0002","Port emissions compact","Shared measurement and reduction duties for harbor freight.","PAR-0002","PAR-0003","ACTIVE")
        self._agreement("AGR-0003","Repairability procurement standard","Component access, documentation, and repair response duties.","PAR-0001","PAR-0002","ACTIVE")
        self._agreement("AGR-0004","Cold-chain continuity accord","Escalation and custody terms for temperature-sensitive freight.","PAR-0001","PAR-0003","NEGOTIATING")
        self._agreement("AGR-0005","Regional apprenticeship covenant","Training delivery and placement obligations across suppliers.","PAR-0001","PAR-0002","DRAFT")
        self._clause("CLA-0001","AGR-0001","Material provenance","Supplier will provide batch-level recovery certificates and chain-of-custody records before dispatch.","CANONICAL")
        self._clause("CLA-0002","AGR-0001","Acceptance window","Buyer has ten business days after delivery to verify grade and provenance evidence.","CANONICAL")
        self._clause("CLA-0003","AGR-0002","Emissions baseline","Parties publish monthly route-level fuel and verified emissions factors in a shared public register.","CANONICAL")
        self._clause("CLA-0004","AGR-0002","Corrective action","A variance above eight percent requires a named owner, remedy plan, and thirty-day verification.","CANONICAL")
        self._clause("CLA-0005","AGR-0003","Service documentation","Supplier maintains repair manuals and diagnostic specifications for seven years.","CANONICAL")
        self._clause("CLA-0006","AGR-0004","Temperature excursion","Carrier reports any threshold excursion within two hours with sensor evidence and custody context.","CANONICAL")
        self._clause("CLA-0007","AGR-0005","Training minimum","Each participating supplier funds supervised placements with published learning outcomes.","DRAFT")
        self._clause("CLA-0008","AGR-0005","Placement reporting","Completion, paid hours, and placement outcomes are reported quarterly.","DRAFT")

    def _now(self)->u64: return u64(int(datetime.now(timezone.utc).timestamp()))
    def _text(self,v:str,n:str,lo:int,hi:int):
        if len(v.strip())<lo or len(v.strip())>hi: raise gl.vm.UserError(f"{ERR} {n} must be {lo}-{hi} characters")
    def _require_party_owner(self,party_id:str):
        if self.parties[party_id].owner!=gl.message.sender_address: raise gl.vm.UserError(f"{ERR} Not authorized for this party")
    def _require_agreement_owner(self,agreement_id:str):
        a=self.agreements[agreement_id]
        if self.parties[a.party_a].owner!=gl.message.sender_address and self.parties[a.party_b].owner!=gl.message.sender_address:
            raise gl.vm.UserError(f"{ERR} Not authorized for this agreement")
    def _party(self,id:str,owner:Address,name:str,role:str,jurisdiction:str,reputation:int):
        self.party_ids.append(id); self.parties[id]=Party(id,owner,name,role,jurisdiction,u32(reputation))
    def _agreement(self,id:str,title:str,summary:str,a:str,b:str,status:str):
        self.agreement_ids.append(id); self.agreements[id]=Agreement(id,title,summary,a,b,status,u32(0),u32(0),self._now(),False,False)
    def _clause(self,id:str,agreement_id:str,heading:str,text:str,status:str):
        self.clause_ids.append(id); self.clauses[id]=Clause(id,agreement_id,heading,text,u32(1),status)
        a=self.agreements[agreement_id]; a.clause_count+=u32(1); self.agreements[agreement_id]=a

    @gl.public.write
    def register_party(self,name:str,role:str,jurisdiction:str)->str:
        self._text(name,"Name",3,80); self._text(role,"Role",3,40); self._text(jurisdiction,"Jurisdiction",2,60)
        id=f"PAR-{len(self.party_ids)+1:04d}"; self._party(id,gl.message.sender_address,name.strip(),role.strip().upper(),jurisdiction.strip(),60); return id

    @gl.public.write
    def open_agreement(self,title:str,summary:str,party_a:str,party_b:str)->str:
        self._text(title,"Title",5,100); self._text(summary,"Summary",40,700)
        if party_a not in self.parties or party_b not in self.parties or party_a==party_b: raise gl.vm.UserError(f"{ERR} Invalid parties")
        if self.parties[party_a].owner!=gl.message.sender_address: raise gl.vm.UserError(f"{ERR} Not authorized for party {party_a}")
        if self.parties[party_b].owner!=gl.message.sender_address: raise gl.vm.UserError(f"{ERR} Not authorized for party {party_b}")
        id=f"AGR-{len(self.agreement_ids)+1:04d}"; self._agreement(id,title.strip(),summary.strip(),party_a,party_b,"DRAFT"); return id

    @gl.public.write
    def propose_clause(self,agreement_id:str,clause_id:str,proposed_text:str,rationale:str)->str:
        if agreement_id not in self.agreements or clause_id not in self.clauses: raise gl.vm.UserError(f"{ERR} Agreement or clause not found")
        if self.clauses[clause_id].agreement_id!=agreement_id: raise gl.vm.UserError(f"{ERR} Clause mismatch")
        self._require_agreement_owner(agreement_id)
        self._text(proposed_text,"Proposed text",60,1800); self._text(rationale,"Rationale",30,900)
        id=f"PRO-{len(self.proposal_ids)+1:04d}"; self.proposal_ids.append(id)
        self.proposals[id]=Proposal(id,agreement_id,clause_id,gl.message.sender_address,proposed_text.strip(),rationale.strip(),"PENDING","",u32(0),"","", "",self._now()); return id

    @gl.public.write
    def resolve_clause(self,proposal_id:str,responsible_party:str,evidence_standard:str,due_days:u32)->None:
        if proposal_id not in self.proposals: raise gl.vm.UserError(f"{ERR} Proposal not found")
        p=self.proposals[proposal_id]
        if p.status!="PENDING": raise gl.vm.UserError(f"{ERR} Proposal is not pending")
        if responsible_party not in self.parties: raise gl.vm.UserError(f"{ERR} Party not found")
        self._text(evidence_standard,"Evidence standard",30,700)
        if due_days<u32(1) or due_days>u32(365): raise gl.vm.UserError(f"{ERR} Due days must be 1-365")
        a=self.agreements[p.agreement_id]
        self._require_agreement_owner(p.agreement_id)
        c=self.clauses[p.clause_id]
        prompt_text=f"""Act as a neutral contract drafting panel. Compare the canonical clause and proposed revision against the agreement purpose.
AGREEMENT: {a.title}: {a.summary}
CANONICAL: {c.canonical_text}
PROPOSED: {p.proposed_text}
RATIONALE: {p.rationale}
Return JSON {{"verdict":"ACCEPT"|"COUNTER"|"REJECT","compatibility":0-100,"analysis":"under 500 chars","merged_text":"clear enforceable clause under 900 chars"}}.
ACCEPT only when duties remain specific, balanced and testable. COUNTER when a safe precise merge is possible. REJECT when contradictory, vague, one-sided, or unverifiable."""
        def assess()->dict:
            r=gl.nondet.exec_prompt(prompt_text,response_format="json")
            if not isinstance(r,dict): raise gl.vm.UserError(f"{LLM} Invalid clause assessment")
            v=str(r.get("verdict","")).upper()
            if v not in ("ACCEPT","COUNTER","REJECT"): raise gl.vm.UserError(f"{LLM} Invalid verdict")
            return {"verdict":v,"compatibility":max(0,min(100,int(r.get("compatibility",0)))),"analysis":str(r.get("analysis",""))[:500],"merged_text":str(r.get("merged_text",""))[:900]}
        def validate(x:gl.vm.Result)->bool:
            if not isinstance(x,gl.vm.Return): return False
            try:
                own=assess()
            except Exception:
                return False
            return own["verdict"]==x.calldata["verdict"]
        r=gl.vm.run_nondet_unsafe(assess,validate)
        p.verdict=r["verdict"]; p.compatibility=u32(r["compatibility"]); p.analysis=r["analysis"]; p.merged_text=r["merged_text"]; p.status="RESOLVED"
        if p.verdict!="REJECT":
            c.canonical_text=p.merged_text; c.version+=u32(1); c.status="CANONICAL"; self.clauses[c.id]=c
            oid=f"OBL-{len(self.obligation_ids)+1:04d}"; self.obligation_ids.append(oid)
            self.obligations[oid]=Obligation(oid,a.id,c.id,responsible_party,c.canonical_text,evidence_standard.strip(),due_days,"OPEN",""); p.obligation_id=oid
        self.proposals[p.id]=p

    @gl.public.write
    def countersign(self,agreement_id:str)->None:
        if agreement_id not in self.agreements: raise gl.vm.UserError(f"{ERR} Agreement not found")
        a=self.agreements[agreement_id]
        if a.signature_count>=u32(2): raise gl.vm.UserError(f"{ERR} Agreement already signed")
        sender=gl.message.sender_address
        pa=self.parties[a.party_a]; pb=self.parties[a.party_b]
        signed=False
        if not a.party_a_signed and pa.owner==sender: a.party_a_signed=True; signed=True
        elif not a.party_b_signed and pb.owner==sender: a.party_b_signed=True; signed=True
        if not signed: raise gl.vm.UserError(f"{ERR} Not authorized to countersign")
        a.signature_count+=u32(1)
        if a.signature_count==u32(2): a.status="ACTIVE"
        self.agreements[agreement_id]=a

    @gl.public.write
    def submit_attestation(self,obligation_id:str,statement:str,evidence_url:str)->str:
        if obligation_id not in self.obligations: raise gl.vm.UserError(f"{ERR} Obligation not found")
        o=self.obligations[obligation_id]
        if o.status not in ("OPEN","REMEDY"): raise gl.vm.UserError(f"{ERR} Obligation cannot be attested")
        self._require_agreement_owner(o.agreement_id)
        self._text(statement,"Statement",80,1800)
        if not evidence_url.startswith("https://"): raise gl.vm.UserError(f"{ERR} Evidence URL must use HTTPS")
        id=f"ATT-{len(self.attestation_ids)+1:04d}"; self.attestation_ids.append(id)
        self.attestations[id]=Attestation(id,obligation_id,statement.strip(),evidence_url.strip(),"PENDING","",u32(0),"",self._now())
        o.attestation_id=id; self.obligations[o.id]=o; return id

    @gl.public.write
    def review_attestation(self,attestation_id:str)->None:
        if attestation_id not in self.attestations: raise gl.vm.UserError(f"{ERR} Attestation not found")
        a=self.attestations[attestation_id]
        if a.status!="PENDING": raise gl.vm.UserError(f"{ERR} Attestation not pending")
        o=self.obligations[a.obligation_id]
        if o.status not in ("OPEN","REMEDY"): raise gl.vm.UserError(f"{ERR} Obligation already finalized")
        for aid in self.attestation_ids:
            if aid!=a.id and self.attestations[aid].obligation_id==a.obligation_id and self.attestations[aid].status=="PENDING":
                att=self.attestations[aid]; att.status="STALE"; self.attestations[aid]=att
        def fetch_evidence()->bytes:
            response=gl.nondet.web.get(a.evidence_url)
            if response.status>=400: raise gl.vm.UserError(f"{ERR} Evidence URL returned HTTP {response.status}")
            return response.body[:2000]
        evidence=gl.eq_principle.strict_eq(fetch_evidence)
        evidence_text=evidence.decode("utf-8")
        prompt_text=f"""Judge evidence of a contractual obligation. You have access to the actual fetched content from the evidence URL.
OBLIGATION: {o.description}
EVIDENCE STANDARD: {o.evidence_standard}
STATEMENT: {a.statement}
EVIDENCE URL: {a.evidence_url}
FETCHED EVIDENCE CONTENT: {evidence_text}
Return JSON {{"verdict":"FULFILLED"|"REMEDY"|"BREACHED","confidence":0-100,"analysis":"under 600 chars"}}.
Require reproducible evidence tied to the obligation. Base your judgment on the actual fetched content."""
        def assess()->dict:
            r=gl.nondet.exec_prompt(prompt_text,response_format="json")
            if not isinstance(r,dict): raise gl.vm.UserError(f"{LLM} Invalid evidence review")
            v=str(r.get("verdict","")).upper()
            if v not in ("FULFILLED","REMEDY","BREACHED"): raise gl.vm.UserError(f"{LLM} Invalid verdict")
            return {"verdict":v,"confidence":max(0,min(100,int(r.get("confidence",0)))),"analysis":str(r.get("analysis",""))[:600]}
        def validate(x:gl.vm.Result)->bool:
            if not isinstance(x,gl.vm.Return): return False
            try:
                own=assess()
            except Exception:
                return False
            return own["verdict"]==x.calldata["verdict"]
        r=gl.vm.run_nondet_unsafe(assess,validate)
        a.verdict=r["verdict"]; a.confidence=u32(r["confidence"]); a.analysis=r["analysis"]; a.status="RESOLVED"
        o.status={"FULFILLED":"FULFILLED","REMEDY":"REMEDY","BREACHED":"BREACHED"}[a.verdict]
        party=self.parties[o.responsible_party]; party.reputation=u32(max(0,min(100,int(party.reputation)+(5 if a.verdict=="FULFILLED" else -5 if a.verdict=="REMEDY" else -18))))
        self.attestations[a.id]=a; self.obligations[o.id]=o; self.parties[party.id]=party

    @gl.public.view
    def get_overview(self)->dict:
        return {"parties":len(self.party_ids),"agreements":len(self.agreement_ids),"active_agreements":sum(1 for i in self.agreement_ids if self.agreements[i].status=="ACTIVE"),"clauses":len(self.clause_ids),"proposals":len(self.proposal_ids),"pending_proposals":sum(1 for i in self.proposal_ids if self.proposals[i].status=="PENDING"),"obligations":len(self.obligation_ids),"open_obligations":sum(1 for i in self.obligation_ids if self.obligations[i].status in ("OPEN","REMEDY")),"attestations":len(self.attestation_ids)}
    @gl.public.view
    def get_parties(self)->list: return [self.parties[i] for i in self.party_ids]
    @gl.public.view
    def get_agreements(self)->list: return [self.agreements[i] for i in self.agreement_ids]
    @gl.public.view
    def get_clauses(self)->list: return [self.clauses[i] for i in self.clause_ids]
    @gl.public.view
    def get_proposals(self)->list: return [self.proposals[i] for i in self.proposal_ids]
    @gl.public.view
    def get_obligations(self)->list: return [self.obligations[i] for i in self.obligation_ids]
    @gl.public.view
    def get_attestations(self)->list: return [self.attestations[i] for i in self.attestation_ids]
