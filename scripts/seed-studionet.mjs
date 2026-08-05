import { readFileSync, writeFileSync } from "node:fs";
import { resolve } from "node:path";
import { createAccount, createClient } from "genlayer-js";
import { studionet } from "genlayer-js/chains";
import { ExecutionResult, TransactionStatus } from "genlayer-js/types";

const root=process.cwd();
const deployment=JSON.parse(readFileSync(resolve(root,"deployments/studionet.json"),"utf8"));
const env=readFileSync(resolve(root,"../.env"),"utf8");
const key=env.split(/\r?\n/).find(x=>x.startsWith("GENLAYER_PRIVATE_KEY_1="))?.split("=")[1]?.trim();
if(!key)throw new Error("GENLAYER_PRIVATE_KEY_1 is missing");
const account=createAccount(key),client=createClient({chain:studionet,account}),address=deployment.contractAddress;
let transactions=[];
try{
  const previous=JSON.parse(readFileSync(resolve(root,"deployments/seed-studionet.json"),"utf8"));
  if(previous.contractAddress===address)transactions=previous.transactions||[];
}catch{}
const leader=r=>r.consensus_data?.leader_receipt?.[0];
const read=(functionName)=>client.readContract({address,functionName,args:[],jsonSafeReturn:true});
function checkpoint(){
  writeFileSync(resolve(root,"deployments/seed-studionet.json"),`${JSON.stringify({seededAt:new Date().toISOString(),account:account.address,contractAddress:address,transactions},null,2)}\n`);
}
async function write(functionName,args=[]){
  console.log(`Submitting ${functionName}...`);
  const hash=await client.writeContract({address,functionName,args});
  const receipt=await client.waitForTransactionReceipt({hash,status:TransactionStatus.ACCEPTED,retries:180,interval:3000});
  const ok=receipt.txExecutionResultName===ExecutionResult.FINISHED_WITH_RETURN||leader(receipt)?.execution_result==="SUCCESS";
  transactions.push({functionName,hash,succeeded:ok});checkpoint();if(!ok)throw new Error(`${functionName} failed ${JSON.stringify(receipt)}`);return hash;
}
const proposals=[
 ["AGR-0001","CLA-0001","PAR-0001","Supplier will publish batch-level recovery certificates, chain-of-custody records, testing laboratory identity, and a signed dispatch manifest before every shipment leaves the facility.","The revision adds a testable publication deadline and named verification sources without weakening the existing provenance duty."],
 ["AGR-0002","CLA-0004","PAR-0002","When monthly route emissions vary by more than eight percent from baseline, the responsible operator must publish a named owner, corrective plan, milestones, and independently checkable verification within thirty days.","The existing clause needs explicit ownership, milestones, and a public verification path so corrective action cannot remain merely aspirational."],
 ["AGR-0003","CLA-0005","PAR-0001","Supplier must maintain current repair manuals, diagnostic specifications, parts identifiers, and a documented response channel for seven years after the final unit is delivered.","This clarifies which service artifacts remain available and gives buyers a practical route to obtain them during the full support period."]
];
let parties=await read("get_parties");
if(parties.length<4)await write("register_party",["Atlas Repair Guild","MAINTAINER","Morocco"]);
parties=await read("get_parties");
if(parties.length<5)await write("register_party",["Civic Procurement Forum","BUYER","European Union"]);
let agreements=await read("get_agreements");
if(agreements.length<6)await write("open_agreement",[
  "Circular equipment maintenance charter",
  "Shared documentation, parts access, and repair response duties for public equipment maintained across multiple jurisdictions.",
  "PAR-0004","PAR-0005"
]);
let existingProposals=await read("get_proposals");
for(let index=existingProposals.length;index<proposals.length;index++)await write("propose_clause",proposals[index]);
existingProposals=await read("get_proposals");
if(existingProposals[0]?.status==="PENDING")await write("resolve_clause",["PRO-0001","PAR-0002","PAR-0001","Public certificate URLs, signed dispatch manifest, batch identity, and named laboratory report must be independently reproducible.",30]);
existingProposals=await read("get_proposals");
if(existingProposals[1]?.status==="PENDING")await write("resolve_clause",["PRO-0002","PAR-0003","PAR-0003","Published emissions register, named corrective owner, dated milestones, and a public verification report.",30]);
agreements=await read("get_agreements");
const firstAgreement=agreements.find(item=>item.id==="AGR-0001");
if(!firstAgreement.party_a_signed)await write("countersign",["AGR-0001","PAR-0001"]);
agreements=await read("get_agreements");
if(!agreements.find(item=>item.id==="AGR-0001").party_b_signed)await write("countersign",["AGR-0001","PAR-0002"]);
let attestations=await read("get_attestations");
if(attestations.length<1)await write("submit_attestation",["OBL-0001","The supplier uploaded an initial recovery certificate package for batch RSM-2026-071; this draft is intentionally superseded by the complete custody and laboratory record before counterparty review.","https://madbenofficial.github.io/pactline/evidence/recovered-steel-batch-rsm-2026-071-draft.json"]);
attestations=await read("get_attestations");
if(attestations.length<2)await write("submit_attestation",["OBL-0001","The supplier published the complete batch certificate package before dispatch, including recovery source, chain-of-custody signatures, laboratory identity, and the signed shipment manifest.","https://madbenofficial.github.io/pactline/evidence/recovered-steel-batch-rsm-2026-071.json"]);
attestations=await read("get_attestations");
if(attestations[1]?.status==="PENDING")await write("review_attestation",["ATT-0002","PAR-0002"]);
const overview=await read("get_overview");
const manifest={seededAt:new Date().toISOString(),account:account.address,contractAddress:address,overview,transactions};
writeFileSync(resolve(root,"deployments/seed-studionet.json"),`${JSON.stringify(manifest,null,2)}\n`);console.log(JSON.stringify(manifest,null,2));
