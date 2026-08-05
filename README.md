# PACTLINE / EXECUTION COPY

**Instrument:** Intelligent bilateral agreement protocol  
**Network:** GenLayer StudioNet, chain `61999`  
**Public desk:** [madbenofficial.github.io/pactline](https://madbenofficial.github.io/pactline/)

![Pactline canonical agreement desk](screenshot.png)

## Recitals

WHEREAS a conventional redline records language but rarely binds interpretation
to execution; and WHEREAS an accepted clause should identify who acts, when the
duty matures, and what evidence can close it; Pactline establishes a canonical
agreement record governed by wallet countersignature and GenLayer consensus.

The protocol converts negotiated language into durable obligations. Validators
assess specificity, balance, compatibility, and testability. Accepted wording
versions the canonical clause and creates an executable duty. Public evidence
can then fulfill, remediate, or breach that duty and update party reputation.

## Schedule A: Deployed Instrument

| Record | Public reference |
| --- | --- |
| Intelligent Contract | [`0x78ed6b6c9978bbfB10Fd1098c04980eF6d18e4b4`](https://explorer-studio.genlayer.com/address/0x78ed6b6c9978bbfB10Fd1098c04980eF6d18e4b4) |
| Deployment transaction | [`0x48268c...c9014d`](https://explorer-studio.genlayer.com/tx/0x48268cb73b7ad281da95488f53f63ef031e8b7b9bf46695b3c86ce9ab0c9014d) |
| Deployer | `0x659718Bc33FB7CD9f7D111F5270EEbca58e18c3D` |
| Repository | [`MadBenOfficial/pactline`](https://github.com/MadBenOfficial/pactline) |
| Live application | [madbenofficial.github.io/pactline](https://madbenofficial.github.io/pactline/) |

## Schedule B: Live Register

The frontend reads the following state directly from the new contract:

| Register | Current state |
| --- | ---: |
| Parties | 5 |
| Agreements | 6 |
| Active agreements | 3 |
| Canonical clauses | 8 |
| Semantic proposals | 3 |
| Pending proposals | 1 |
| Executable obligations | 2 |
| Open obligations | 1 |
| Evidence attestations | 2 |
| Superseded attestations | 1 |

Thirteen successful post-deployment writes produced this register: two party
registrations, one new agreement, three redline proposals, two intelligent
resolutions, two party-bound countersignatures, two versioned attestations, and
one intelligent evidence review. The complete receipt manifest is committed at
[`deployments/seed-studionet.json`](deployments/seed-studionet.json).

## Operative Clauses

**1. Negotiation.** A wallet proposes replacement language against a named
canonical clause and supplies a rationale.

**2. Interpretation.** Validators compare the proposed language with the
agreement and normalize the result to `ACCEPT`, `COUNTER`, or `REJECT`.

**3. Canonical effect.** `ACCEPT` applies the proposed enforceable wording;
`COUNTER` applies the validator-produced safe merge; `REJECT` leaves the
execution copy unchanged. Every mutation checks the proposal's base version.

**4. Obligation creation.** Accepted language identifies a responsible party,
due interval, and independently reproducible evidence standard.

**5. Countersignature.** Each signature names either `party_a` or `party_b`, and
the contract verifies that the sender owns that exact party. A wallet cannot
fill the same signature slot twice.

**6. Evidence review.** Only the responsible party may submit evidence and only
the counterparty may initiate review. Validators independently fetch the HTTPS
artifact and compare `verdict`, evidence validity, standard coverage, and
confidence bands before storing `FULFILLED`, `REMEDY`, or `BREACHED`.

**7. Freshness.** Every obligation maintains an attestation sequence and a
single current attestation ID. A newer submission atomically marks the previous
pending record `STALE`; final reviews close the obligation and reputation can be
changed only by the current unresolved record.

## Authority Matrix

| Action | Required on-chain authority |
| --- | --- |
| Open agreement | Owner of the initiating `party_a` |
| Propose clause | Owner of either bound agreement party |
| Resolve clause | Owner of the counterparty to the proposer |
| Countersign | Owner of the explicitly named signature party |
| Submit attestation | Owner of the obligation's responsible party |
| Review attestation | Owner of the opposite agreement party |
| Transfer party | Current party owner |

The public StudioNet dataset is seeded from account 1 so a reviewer can execute
both sides of the demonstration without another wallet. This is a dataset
assumption, not an authorization shortcut: every call still carries an explicit
party identity, and `transfer_party` supports independent owners in production.

## Evidence Exhibit

The live `OBL-0001` sequence demonstrates the stale-record guard. `ATT-0001`
references an incomplete draft and became `STALE` when `ATT-0002` superseded it.
Validators fetched the [complete public evidence package](https://madbenofficial.github.io/pactline/evidence/recovered-steel-batch-rsm-2026-071.json),
confirmed its obligation and version identifiers, and finalized `ATT-0002` as
`FULFILLED` with substantive findings persisted on-chain.

## Transaction Docket

Every write uses a visible lifecycle:

1. Wallet signature requested.
2. StudioNet transaction submitted.
3. Validators evaluate the language or evidence.
4. The accepted or failed result remains visible with its transaction hash.

The application prevents duplicate writes while consensus is pending. Wallet
connection and terminal transaction state survive refreshes. Errors are
normalized into readable messages rather than `[object Object]`.

## Contract Surface

| Function group | Methods |
| --- | --- |
| Party and agreement identity | `register_party`, `transfer_party`, `open_agreement` |
| Semantic negotiation | `propose_clause`, `resolve_clause` |
| Execution | `countersign` |
| Evidence | `submit_attestation`, `review_attestation` |
| Read model | parties, agreements, clauses, proposals, obligations, attestations, overview |

Runner:
`py-genlayer:1jb45aa8ynh2a9c9xn3b7qqh8sm5q93hwfp7jqmwsfhh8jpz09h6`.

## Exhibits

| Exhibit | Contents |
| --- | --- |
| A | `contracts/pactline.py` intelligent execution logic |
| B | `tests/direct/` lifecycle, validation, and adversarial tests |
| C | `scripts/` account-1 deployment and live seeding |
| D | `deployments/` public contract and transaction proofs |
| E | `app/` responsive Vue execution desk |

## Independent Verification

```bash
genvm-lint check contracts/pactline.py
pytest tests/direct -q
cd app
corepack pnpm install
corepack pnpm run build
```

Verified baseline: GenVM lint and schema validation passed; all `12` direct
tests passed; the production frontend builds successfully; and `pnpm
verify:live` checks actor binding, bilateral signatures, stale evidence,
substantive verdict fields, final obligation state, and the single reputation
update against the public StudioNet contract.

`corepack pnpm run seed` is reserved for initializing a fresh deployment
because it creates real parties, agreements, proposals, and evidence records.

## Confidential Material

No secret is included in this repository. Deployment tools read
`GENLAYER_PRIVATE_KEY_1` from the ignored workspace `.env`. The browser bundle,
README, deployment manifests, and tracked environment example contain only
public addresses and explorer URLs.

Released under MIT.
