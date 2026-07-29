<script setup>
import { computed,onMounted,ref } from "vue";
import { AlignLeft,ArrowRight,CheckCircle2,Clock3,ExternalLink,FileCheck2,FilePenLine,Files,LogOut,Menu,PenLine,RefreshCw,Scale,ShieldCheck,Sparkles,X } from "lucide-vue-next";
import PactLanding from "./components/PactLanding.vue";
import { connectWallet,contractAddress,explorerUrl,formatError,readContract,writeContract } from "./services/genlayer";
const KEY="pactline:wallet-connected";
const ready=ref(false),busy=ref(false),error=ref(""),wallet=ref(null),client=ref(null),loading=ref(false),dataError=ref("");
const tab=ref("agreements"),menu=ref(false),selected=ref("AGR-0001"),modal=ref(null),tx=ref({open:false,stage:"",title:"",hash:"",error:""});
const overview=ref({}),parties=ref([]),agreements=ref([]),clauses=ref([]),proposals=ref([]),obligations=ref([]),attestations=ref([]);
const proposal=ref({clause_id:"CLA-0001",proposed_text:"Supplier will publish batch-level recovery certificates, chain-of-custody records, testing laboratory identity, and a signed dispatch manifest before every shipment leaves the facility.",rationale:"This revision establishes a testable publication moment and named verification sources without weakening the allocation of responsibility."});
const resolution=ref({responsible_party:"PAR-0001",evidence_standard:"Public certificate URLs, signed dispatch manifest, batch identity, and named laboratory report must be independently reproducible.",due_days:30});
const attestation=ref({statement:"The responsible party completed every listed duty and published the required records with identifiers that connect each artifact to this obligation.",evidence_url:"https://github.com/MadBenOfficial/pactline"});
const short=(v="")=>`${v.slice(0,6)}…${v.slice(-4)}`, party=id=>parties.value.find(x=>x.id===id), clause=id=>clauses.value.find(x=>x.id===id);
const current=computed(()=>agreements.value.find(x=>x.id===selected.value)||agreements.value[0]);
const currentClauses=computed(()=>clauses.value.filter(x=>x.agreement_id===current.value?.id));
const currentProposals=computed(()=>proposals.value.filter(x=>x.agreement_id===current.value?.id));
async function restore(){if(localStorage.getItem(KEY)==="true")try{const s=await connectWallet({silent:true});if(s)enter(s)}catch{localStorage.removeItem(KEY)}ready.value=true}
async function connect(){busy.value=true;error.value="";try{const s=await connectWallet();if(!s)throw Error("Wallet connection was not approved.");localStorage.setItem(KEY,"true");enter(s)}catch(e){error.value=formatError(e)}finally{busy.value=false;ready.value=true}}
function enter(s){wallet.value=s.address;client.value=s.client;load()}function logout(){localStorage.removeItem(KEY);wallet.value=null;client.value=null}
async function load(){loading.value=true;dataError.value="";try{const v=[];for(const n of ["get_overview","get_parties","get_agreements","get_clauses","get_proposals","get_obligations","get_attestations"])v.push(await readContract(n));[overview.value,parties.value,agreements.value,clauses.value,proposals.value,obligations.value,attestations.value]=v}catch(e){dataError.value=formatError(e)}finally{loading.value=false}}
async function transact(title,functionName,args){tx.value={open:true,stage:"signature",title,hash:"",error:""};try{const r=await writeContract({client:client.value,functionName,args,onStage:(stage,hash)=>{tx.value.stage=stage;if(hash)tx.value.hash=hash}});tx.value.hash=r.hash;await load()}catch(e){tx.value.stage="failed";tx.value.error=formatError(e)}}
const propose=()=>transact("File clause revision","propose_clause",[current.value.id,proposal.value.clause_id,proposal.value.proposed_text,proposal.value.rationale]);
const resolve=p=>transact("Resolve semantic compatibility","resolve_clause",[p.id,resolution.value.responsible_party,resolution.value.evidence_standard,Number(resolution.value.due_days)]);
const countersign=()=>transact("Countersign agreement","countersign",[current.value.id]);
const submitEvidence=o=>transact("Submit obligation evidence","submit_attestation",[o.id,attestation.value.statement,attestation.value.evidence_url]);
const review=a=>transact("Review fulfillment evidence","review_attestation",[a.id]);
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
    <main v-if="tab==='agreements'" class="agreement-stage">
      <div class="stage-caption"><span>EXECUTION ARCHIVE</span><b>{{current?.id}}</b><small>{{agreements.length}} DOCUMENTS / LIVE STUDIONET</small></div>
      <aside class="agreement-film"><header><small>AGREEMENT REGISTER</small><b>{{agreements.length.toString().padStart(2,"0")}}</b></header><button v-for="(a,i) in agreements" :key="a.id" :class="{active:selected===a.id}" @click="selected=a.id"><i>{{String(i+1).padStart(2,'0')}}</i><small>{{a.id}}</small><strong>{{a.title}}</strong><span>{{a.status}} · {{a.clause_count}} clauses</span></button></aside>
      <article v-if="current" class="document-orbit">
        <div class="paper">
          <header><span>PACTLINE / EXECUTION COPY</span><span>{{current.id}}</span></header>
          <p class="doc-status">{{current.status}} / {{current.signature_count}} OF 2 SIGNATURES</p><h1>{{current.title}}</h1><p class="recital">{{current.summary}}</p>
          <section class="parties"><div><small>PARTY A</small><b>{{party(current.party_a)?.name}}</b><span>{{party(current.party_a)?.jurisdiction}} / REP {{party(current.party_a)?.reputation}}</span></div><Scale/><div><small>PARTY B</small><b>{{party(current.party_b)?.name}}</b><span>{{party(current.party_b)?.jurisdiction}} / REP {{party(current.party_b)?.reputation}}</span></div></section>
          <ol class="clause-list"><li v-for="(c,i) in currentClauses" :key="c.id"><span>§ {{i+1}}.0</span><div><header><b>{{c.heading}}</b><small>V{{c.version}} / {{c.status}}</small></header><p>{{c.canonical_text}}</p><button @click="proposal.clause_id=c.id;modal='propose'"><PenLine/> Propose revision</button></div></li></ol>
          <footer class="signature-block"><div><small>CANONICAL CLAUSES</small><b>{{current.clause_count}}</b></div><div><small>COUNTERSIGNATURES</small><b>{{current.signature_count}} / 2</b></div><button :disabled="current.signature_count>=2" @click="countersign"><PenLine/> {{current.signature_count>=2?"FULLY EXECUTED":"COUNTERSIGN"}}</button></footer>
        </div>
      </article>
      <aside class="floating-docket"><small>REVISION DOCKET</small><article v-for="p in currentProposals" :key="p.id"><span>{{p.id}}</span><b>{{p.verdict||p.status}}</b><p>{{p.analysis||"Awaiting validator interpretation."}}</p><i :style="{width:`${p.compatibility||8}%`}"></i></article><p v-if="!currentProposals.length">Canonical copy. No redlines filed.</p></aside>
    </main>
    <main v-else-if="tab==='negotiations'" class="ledger-page">
      <header><div><small>SEMANTIC REDLINE QUEUE</small><h1>Negotiations</h1></div><button class="accent" @click="modal='propose'"><PenLine/> File revision</button></header>
      <section class="negotiation-list"><article v-for="p in proposals" :key="p.id"><div class="line-no">{{p.id}}</div><div><small>{{p.agreement_id}} / {{p.clause_id}}</small><h2>{{clause(p.clause_id)?.heading}}</h2><p><del>{{clause(p.clause_id)?.canonical_text}}</del></p><p class="insert">{{p.proposed_text}}</p></div><div class="verdict"><span>{{p.verdict||"PENDING"}}</span><b>{{p.compatibility||"—"}}</b><small>compatibility</small><button v-if="p.status==='PENDING'" @click="modal={type:'resolve',proposal:p}"><Sparkles/> Run consensus</button></div></article></section>
    </main>
    <main v-else class="ledger-page obligations">
      <header><div><small>DUTY EXECUTION REGISTER</small><h1>Obligations</h1></div><p>Canonical language becomes accountable work. Evidence changes durable status.</p></header>
      <section class="obligation-line"><article v-for="o in obligations" :key="o.id"><div class="node" :class="o.status"><CheckCircle2/></div><div class="duty"><small>{{o.id}} / {{o.agreement_id}}</small><h2>{{clause(o.clause_id)?.heading}}</h2><p>{{o.description}}</p><div><span>RESPONSIBLE {{party(o.responsible_party)?.name}}</span><span>DUE {{o.due_days}} DAYS</span></div></div><div class="evidence"><b>{{o.status}}</b><p>{{o.evidence_standard}}</p><button v-if="['OPEN','REMEDY'].includes(o.status)" @click="modal={type:'evidence',obligation:o}"><FileCheck2/> Submit evidence</button><button v-if="o.attestation_id && attestations.find(a=>a.id===o.attestation_id)?.status==='PENDING'" @click="review(attestations.find(a=>a.id===o.attestation_id))"><Sparkles/> Review evidence</button></div></article></section>
    </main>
    <div v-if="modal" class="modal-layer" @click.self="modal=null"><section class="modal">
      <header><div><small>PACTLINE / WRITE ACTION</small><h2>{{modal==='propose'?"Propose revision":modal.type==='resolve'?"Set resolution terms":"Attest fulfillment"}}</h2></div><button @click="modal=null"><X/></button></header>
      <template v-if="modal==='propose'"><label>Clause<select v-model="proposal.clause_id"><option v-for="c in currentClauses" :value="c.id">{{c.heading}}</option></select></label><label>Proposed language<textarea v-model="proposal.proposed_text" rows="7"></textarea></label><label>Rationale<textarea v-model="proposal.rationale"></textarea></label><button class="accent wide" @click="propose">FILE ON STUDIONET <ArrowRight/></button></template>
      <template v-else-if="modal.type==='resolve'"><label>Responsible party<select v-model="resolution.responsible_party"><option v-for="p in parties" :value="p.id">{{p.name}}</option></select></label><label>Evidence standard<textarea v-model="resolution.evidence_standard"></textarea></label><label>Due days<input v-model.number="resolution.due_days" type="number"></label><button class="accent wide" @click="resolve(modal.proposal)">RUN INTELLIGENT CONSENSUS <Sparkles/></button></template>
      <template v-else><label>Fulfillment statement<textarea v-model="attestation.statement" rows="7"></textarea></label><label>Public evidence URL<input v-model="attestation.evidence_url"></label><button class="accent wide" @click="submitEvidence(modal.obligation)">SUBMIT EVIDENCE <ArrowRight/></button></template>
    </section></div>
    <aside v-if="tx.open" class="tx-docket"><button v-if="['accepted','failed'].includes(tx.stage)" @click="tx.open=false"><X/></button><div class="typing-bars" :class="tx.stage"><i v-for="n in 7" :key="n"></i></div><small>INTELLIGENT CONTRACT DOCKET</small><h3>{{tx.title}}</h3><p>{{tx.stage==='signature'?'Awaiting wallet countersignature.':tx.stage==='consensus'?'Validators are comparing language, duties, and evidence.':tx.stage==='accepted'?'Accepted. The canonical record has changed.':tx.error}}</p><a v-if="tx.hash" :href="`${explorerUrl}/transactions/${tx.hash}`" target="_blank">{{short(tx.hash)}} <ExternalLink/></a></aside>
  </div>
</template>
