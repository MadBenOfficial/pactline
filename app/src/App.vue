<script setup>
import { computed,onMounted,ref } from "vue";
import { AlignLeft,ArrowRight,CheckCircle2,Clock3,ExternalLink,FileCheck2,FilePenLine,Files,LogOut,Menu,PenLine,RefreshCw,Scale,ShieldCheck,Sparkles,X } from "lucide-vue-next";
import PactLanding from "./components/PactLanding.vue";
import { connectWallet,contractAddress,explorerUrl,formatError,readContract,writeContract } from "./services/genlayer";
const KEY="pactline:wallet-connected";
const ready=ref(false),busy=ref(false),error=ref(""),wallet=ref(null),client=ref(null),loading=ref(false),dataError=ref("");
const tab=ref("agreements"),menu=ref(false),selected=ref("AGR-0001"),modal=ref(null),tx=ref({open:false,stage:"",title:"",hash:"",error:"",status:""});
const overview=ref({}),parties=ref([]),agreements=ref([]),clauses=ref([]),proposals=ref([]),obligations=ref([]),attestations=ref([]);
const proposal=ref({clause_id:"CLA-0001",proposer_party:"",proposed_text:"Supplier will publish batch-level recovery certificates, chain-of-custody records, testing laboratory identity, and a signed dispatch manifest before every shipment leaves the facility.",rationale:"This revision establishes a testable publication moment and named verification sources without weakening the allocation of responsibility."});
const resolution=ref({resolver_party:"",responsible_party:"PAR-0001",evidence_standard:"Public certificate URLs, signed dispatch manifest, batch identity, and named laboratory report must be independently reproducible.",due_days:30});
const attestation=ref({statement:"The responsible party completed every listed duty and published the required records with identifiers that connect each artifact to this obligation.",evidence_url:"https://github.com/MadBenOfficial/pactline"});
const short=(v="")=>`${v.slice(0,6)}…${v.slice(-4)}`, party=id=>parties.value.find(x=>x.id===id), clause=id=>clauses.value.find(x=>x.id===id);
const current=computed(()=>agreements.value.find(x=>x.id===selected.value)||agreements.value[0]);
const currentClauses=computed(()=>clauses.value.filter(x=>x.agreement_id===current.value?.id));
const currentProposals=computed(()=>proposals.value.filter(x=>x.agreement_id===current.value?.id));
const sameAddress=(a,b)=>String(a||"").toLowerCase()===String(b||"").toLowerCase();
const ownsParty=id=>sameAddress(party(id)?.owner,wallet.value);
const currentPartyIds=computed(()=>current.value?[current.value.party_a,current.value.party_b]:[]);
const ownedCurrentParties=computed(()=>currentPartyIds.value.filter(ownsParty));
const signableParties=computed(()=>currentPartyIds.value.filter(id=>ownsParty(id)&&!current.value?.[id===current.value.party_a?"party_a_signed":"party_b_signed"]));
const counterpartyId=(agreement,actor)=>actor===agreement?.party_a?agreement?.party_b:actor===agreement?.party_b?agreement?.party_a:"";
const resolverFor=p=>{const agreement=agreements.value.find(x=>x.id===p.agreement_id);const id=counterpartyId(agreement,p.proposer_party);return ownsParty(id)?id:""};
const reviewerFor=o=>{const agreement=agreements.value.find(x=>x.id===o.agreement_id);const id=counterpartyId(agreement,o.responsible_party);return ownsParty(id)?id:""};
async function restore(){if(localStorage.getItem(KEY)==="true")try{const s=await connectWallet({silent:true});if(s)enter(s)}catch{localStorage.removeItem(KEY)}ready.value=true}
async function connect(){busy.value=true;error.value="";try{const s=await connectWallet();if(!s)throw Error("Wallet connection was not approved.");localStorage.setItem(KEY,"true");enter(s)}catch(e){error.value=formatError(e)}finally{busy.value=false;ready.value=true}}
function enter(s){wallet.value=s.address;client.value=s.client;load()}function logout(){localStorage.removeItem(KEY);wallet.value=null;client.value=null}
async function load(){loading.value=true;dataError.value="";try{const v=[];for(const n of ["get_overview","get_parties","get_agreements","get_clauses","get_proposals","get_obligations","get_attestations"])v.push(await readContract(n));[overview.value,parties.value,agreements.value,clauses.value,proposals.value,obligations.value,attestations.value]=v}catch(e){dataError.value=formatError(e)}finally{loading.value=false}}
async function transact(title,functionName,args){tx.value={open:true,stage:"signature",title,hash:"",error:"",status:""};try{const r=await writeContract({client:client.value,functionName,args,onStage:(stage,hash,status)=>{tx.value.stage=stage;if(hash)tx.value.hash=hash;if(status)tx.value.status=status}});tx.value.hash=r.hash;tx.value.stage="accepted";tx.value.status=r.receipt?.statusName||"FINALIZED";modal.value=null;await load()}catch(e){if(e?.hash)tx.value.hash=e.hash;tx.value.stage="failed";tx.value.status=e?.receipt?.statusName||"ROLLBACK";tx.value.error=formatError(e)}}
const openProposal=id=>{proposal.value.clause_id=id||currentClauses.value[0]?.id;proposal.value.proposer_party=ownedCurrentParties.value[0]||"";modal.value="propose"};
const openResolution=p=>{resolution.value.resolver_party=resolverFor(p);resolution.value.responsible_party=p.proposer_party;modal.value={type:"resolve",proposal:p}};
const propose=()=>transact("File clause revision","propose_clause",[current.value.id,proposal.value.clause_id,proposal.value.proposer_party,proposal.value.proposed_text,proposal.value.rationale]);
const resolve=p=>transact("Resolve semantic compatibility","resolve_clause",[p.id,resolution.value.resolver_party,resolution.value.responsible_party,resolution.value.evidence_standard,Number(resolution.value.due_days)]);
const countersign=partyId=>transact(`Countersign as ${party(partyId)?.name||partyId}`,"countersign",[current.value.id,partyId]);
const submitEvidence=o=>transact("Submit obligation evidence","submit_attestation",[o.id,attestation.value.statement,attestation.value.evidence_url]);
const review=(a,o)=>transact("Review fulfillment evidence","review_attestation",[a.id,reviewerFor(o)]);
onMounted(restore);
</script>
<template>
  <div v-if="!ready" class="boot"><PenLine/><span>Restoring countersignature</span></div>
  <PactLanding v-else-if="!wallet" :busy="busy" :error="error" @connect="connect"/>
  <div v-else class="pact-app">
    <aside class="side-dock">
      <a class="dock-mark" href="#" @click.prevent="tab='agreements'"><b>P</b><span>PACTLINE</span></a>
      <nav>
        <button title="Agreement archive" :class="{active:tab==='agreements'}" @click="tab='agreements'"><Files/><span>ARCHIVE</span></button>
        <button title="Negotiation desk" :class="{active:tab==='negotiations'}" @click="tab='negotiations'"><FilePenLine/><span>REDLINE</span><i>{{overview.pending_proposals||0}}</i></button>
        <button title="Obligation register" :class="{active:tab==='obligations'}" @click="tab='obligations'"><FileCheck2/><span>DUTIES</span><i>{{overview.open_obligations||0}}</i></button>
      </nav>
      <div class="dock-tools"><a :href="`${explorerUrl}/address/${contractAddress}`" target="_blank"><ExternalLink/></a><button :class="{spin:loading}" @click="load"><RefreshCw/></button><button @click="logout"><LogOut/></button><i></i><small>{{short(wallet)}}</small></div>
    </aside>
    <div v-if="dataError" class="rpc-error">{{dataError}}<button @click="load">Retry</button></div>
    <div v-if="loading" class="pact-loader"><div class="typing-bars consensus"><i v-for="n in 7" :key="n"></i></div><small>READING CANONICAL STATE FROM STUDIONET</small></div>
    <main v-else-if="tab==='agreements'" class="agreement-stage">
      <div class="stage-caption"><span>EXECUTION ARCHIVE</span><b>{{current?.id}}</b><small>{{agreements.length}} DOCUMENTS / LIVE STUDIONET</small></div>
      <aside class="agreement-film"><header><small>AGREEMENT REGISTER</small><b>{{agreements.length.toString().padStart(2,"0")}}</b></header><button v-for="(a,i) in agreements" :key="a.id" :class="{active:selected===a.id}" @click="selected=a.id"><i>{{String(i+1).padStart(2,'0')}}</i><small>{{a.id}}</small><strong>{{a.title}}</strong><span>{{a.status}} · {{a.clause_count}} clauses</span></button></aside>
      <article v-if="current" class="document-orbit">
        <div class="paper">
          <header><span>PACTLINE / EXECUTION COPY</span><span>{{current.id}}</span></header>
          <p class="doc-status">{{current.status}} / {{current.signature_count}} OF 2 SIGNATURES</p><h1>{{current.title}}</h1><p class="recital">{{current.summary}}</p>
          <section class="parties"><div><small>PARTY A</small><b>{{party(current.party_a)?.name}}</b><span>{{party(current.party_a)?.jurisdiction}} / REP {{party(current.party_a)?.reputation}}</span></div><Scale/><div><small>PARTY B</small><b>{{party(current.party_b)?.name}}</b><span>{{party(current.party_b)?.jurisdiction}} / REP {{party(current.party_b)?.reputation}}</span></div></section>
          <ol class="clause-list"><li v-for="(c,i) in currentClauses" :key="c.id"><span>§ {{i+1}}.0</span><div><header><b>{{c.heading}}</b><small>V{{c.version}} / {{c.status}}</small></header><p>{{c.canonical_text}}</p><button v-if="ownedCurrentParties.length" @click="openProposal(c.id)"><PenLine/> Propose revision</button></div></li></ol>
          <footer class="signature-block"><div><small>CANONICAL CLAUSES</small><b>{{current.clause_count}}</b></div><div><small>COUNTERSIGNATURES</small><b>{{current.signature_count}} / 2</b></div><div class="signature-actions"><button v-for="id in signableParties" :key="id" @click="countersign(id)"><PenLine/> SIGN AS {{party(id)?.name}}</button><button v-if="!signableParties.length" disabled><ShieldCheck/> {{current.signature_count>=2?"FULLY EXECUTED":"COUNTERPARTY SIGNATURE REQUIRED"}}</button></div></footer>
        </div>
      </article>
      <aside class="floating-docket"><small>REVISION DOCKET</small><article v-for="p in currentProposals" :key="p.id"><span>{{p.id}}</span><b>{{p.verdict||p.status}}</b><p>{{p.analysis||"Awaiting validator interpretation."}}</p><i :style="{width:`${p.compatibility||8}%`}"></i></article><p v-if="!currentProposals.length">Canonical copy. No redlines filed.</p></aside>
    </main>
    <main v-else-if="tab==='negotiations'" class="ledger-page">
      <header><div><small>SEMANTIC REDLINE QUEUE</small><h1>Negotiations</h1></div><button v-if="ownedCurrentParties.length" class="accent" @click="openProposal()"><PenLine/> File revision</button></header>
      <section class="negotiation-list"><article v-for="p in proposals" :key="p.id"><div class="line-no">{{p.id}}</div><div><small>{{p.agreement_id}} / {{p.clause_id}} / FILED AS {{party(p.proposer_party)?.name||p.proposer_party}}</small><h2>{{clause(p.clause_id)?.heading}}</h2><p><del>{{clause(p.clause_id)?.canonical_text}}</del></p><p class="insert">{{p.proposed_text}}</p></div><div class="verdict"><span>{{p.verdict||p.status}}</span><b>{{p.compatibility||"—"}}</b><small>compatibility</small><button v-if="p.status==='PENDING'&&resolverFor(p)" @click="openResolution(p)"><Sparkles/> Resolve as counterparty</button></div></article></section>
    </main>
    <main v-else class="ledger-page obligations">
      <header><div><small>DUTY EXECUTION REGISTER</small><h1>Obligations</h1></div><p>Canonical language becomes accountable work. Evidence changes durable status.</p></header>
      <section class="obligation-line"><article v-for="o in obligations" :key="o.id"><div class="node" :class="o.status"><CheckCircle2/></div><div class="duty"><small>{{o.id}} / {{o.agreement_id}} / CLAUSE V{{o.clause_version}}</small><h2>{{clause(o.clause_id)?.heading}}</h2><p>{{o.description}}</p><div><span>RESPONSIBLE {{party(o.responsible_party)?.name}}</span><span>DUE {{o.due_days}} DAYS</span></div></div><div class="evidence"><b>{{o.status}}</b><p>{{o.evidence_standard}}</p><button v-if="['OPEN','REMEDY'].includes(o.status)&&ownsParty(o.responsible_party)" @click="modal={type:'evidence',obligation:o}"><FileCheck2/> Submit as responsible party</button><button v-if="o.attestation_id && attestations.find(a=>a.id===o.attestation_id)?.status==='PENDING' && reviewerFor(o)" @click="review(attestations.find(a=>a.id===o.attestation_id),o)"><Sparkles/> Review as counterparty</button></div></article></section>
    </main>
    <div v-if="modal" class="modal-layer" @click.self="modal=null"><section class="modal">
      <header><div><small>PACTLINE / WRITE ACTION</small><h2>{{modal==='propose'?"Propose revision":modal.type==='resolve'?"Set resolution terms":"Attest fulfillment"}}</h2></div><button @click="modal=null"><X/></button></header>
      <template v-if="modal==='propose'"><label>Acting party<select v-model="proposal.proposer_party"><option v-for="id in ownedCurrentParties" :value="id">{{party(id)?.name}}</option></select></label><label>Clause<select v-model="proposal.clause_id"><option v-for="c in currentClauses" :value="c.id">{{c.heading}}</option></select></label><label>Proposed language<textarea v-model="proposal.proposed_text" rows="7"></textarea></label><label>Rationale<textarea v-model="proposal.rationale"></textarea></label><button class="accent wide" :disabled="!proposal.proposer_party" @click="propose">FILE AS {{party(proposal.proposer_party)?.name}} <ArrowRight/></button></template>
      <template v-else-if="modal.type==='resolve'"><label>Resolving counterparty<select v-model="resolution.resolver_party"><option :value="resolution.resolver_party">{{party(resolution.resolver_party)?.name}}</option></select></label><label>Responsible party<select v-model="resolution.responsible_party"><option v-for="id in [agreements.find(a=>a.id===modal.proposal.agreement_id)?.party_a,agreements.find(a=>a.id===modal.proposal.agreement_id)?.party_b]" :value="id">{{party(id)?.name}}</option></select></label><label>Evidence standard<textarea v-model="resolution.evidence_standard"></textarea></label><label>Due days<input v-model.number="resolution.due_days" type="number"></label><button class="accent wide" :disabled="!resolution.resolver_party" @click="resolve(modal.proposal)">RUN SUBSTANTIVE CONSENSUS <Sparkles/></button></template>
      <template v-else><label>Fulfillment statement<textarea v-model="attestation.statement" rows="7"></textarea></label><label>Public evidence URL<input v-model="attestation.evidence_url"></label><button class="accent wide" @click="submitEvidence(modal.obligation)">SUBMIT EVIDENCE <ArrowRight/></button></template>
    </section></div>
    <aside v-if="tx.open" class="tx-docket"><button v-if="['accepted','failed'].includes(tx.stage)" @click="tx.open=false"><X/></button><div class="typing-bars" :class="tx.stage"><i v-for="n in 7" :key="n"></i></div><small>INTELLIGENT CONTRACT DOCKET / {{tx.status||tx.stage}}</small><h3>{{tx.stage==='accepted'?'Transaction applied':tx.stage==='failed'?'Transaction rolled back':tx.title}}</h3><p>{{tx.stage==='signature'?'Awaiting wallet signature.':tx.stage==='consensus'?'Validators are independently checking language, ownership, and fetched evidence.':tx.stage==='accepted'?'Success. The canonical record now includes this action.':tx.error}}</p><a v-if="tx.hash" :href="`${explorerUrl}/tx/${tx.hash}`" target="_blank">{{short(tx.hash)}} <ExternalLink/></a></aside>
  </div>
</template>
