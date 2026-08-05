import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { createClient } from "genlayer-js";
import { studionet } from "genlayer-js/chains";

const root = process.cwd();
const deployment = JSON.parse(readFileSync(resolve(root, "deployments/studionet.json"), "utf8"));
const seed = JSON.parse(readFileSync(resolve(root, "deployments/seed-studionet.json"), "utf8"));
const client = createClient({ chain: studionet });
const address = deployment.contractAddress;
const wait = (ms) => new Promise((done) => setTimeout(done, ms));

async function read(functionName) {
  for (let attempt = 1; attempt <= 12; attempt += 1) {
    try {
      return await client.readContract({ address, functionName, args: [], jsonSafeReturn: true });
    } catch (error) {
      const message = String(error?.details || error?.message || error);
      const retryable = message.includes("Server busy") || message.includes("-32028") || message.includes("429") || message.includes("fetch failed");
      if (!retryable || attempt === 12) throw error;
      await wait(attempt * 1_500);
    }
  }
}

const [overview, parties, agreements, proposals, obligations, attestations] = await Promise.all([
  read("get_overview"), read("get_parties"), read("get_agreements"),
  read("get_proposals"), read("get_obligations"), read("get_attestations"),
]);
const failures = [];
const expect = (condition, message) => { if (!condition) failures.push(message); };
const resolved = attestations.find((item) => item.id === "ATT-0002");
const stale = attestations.find((item) => item.id === "ATT-0001");
const firstAgreement = agreements.find((item) => item.id === "AGR-0001");

expect(address === seed.contractAddress, "Deployment and seed addresses differ");
expect(seed.transactions.length === 13, "Expected thirteen post-deployment writes");
expect(seed.transactions.every((item) => item.succeeded), "Seed receipt failure found");
expect(overview.parties === 5 && overview.agreements === 6, "Unexpected party or agreement count");
expect(overview.proposals === 3 && overview.obligations === 2, "Unexpected negotiation state");
expect(overview.stale_attestations === 1, "Expected one superseded attestation");
expect(firstAgreement.party_a_signed && firstAgreement.party_b_signed, "Bilateral signatures are incomplete");
expect(proposals[0].proposer_party === "PAR-0001" && proposals[0].resolver_party === "PAR-0002", "Proposal actors are not bound");
expect(stale?.status === "STALE", "Older evidence was not made stale");
expect(resolved?.status === "RESOLVED" && resolved?.verdict === "FULFILLED", "Latest evidence was not resolved");
expect(resolved?.reviewer_party === "PAR-0002", "Review was not bound to the counterparty");
expect(resolved?.evidence_valid && resolved?.standard_met, "Fetched evidence did not satisfy substantive checks");
expect(parties[0].reputation === 81, "Responsible party reputation was not updated exactly once");
expect(obligations[0].attestation_id === "ATT-0002" && obligations[0].status === "FULFILLED", "Obligation points to stale or unresolved evidence");

if (failures.length) throw new Error(`Live verification failed:\n- ${failures.join("\n- ")}`);
console.log(JSON.stringify({ verifiedAt: new Date().toISOString(), network: deployment.network, contractAddress: address, overview, resolvedAttestation: resolved, acceptedSeedTransactions: seed.transactions.length }, null, 2));
