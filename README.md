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
| Intelligent Contract | [`0xf6Db65588E6Ce494F97DBae4618fCdf23d94a7b9`](https://explorer-studio.genlayer.com/address/0xf6Db65588E6Ce494F97DBae4618fCdf23d94a7b9) |
| Deployment transaction | [`0xd998fc...dccbe8b`](https://explorer-studio.genlayer.com/transactions/0xd998fc3ed16c8d185705093e40885b3fd5e4827c82e681b27397f00badccbe8b) |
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
| Evidence attestations | 1 |

Twelve successful post-deployment writes produced this register: two party
registrations, one new agreement, three redline proposals, two intelligent
resolutions, two countersignatures, one attestation, and one intelligent
evidence review. The complete receipt manifest is committed at
[`deployments/seed-studionet.json`](deployments/seed-studionet.json).

## Operative Clauses

**1. Negotiation.** A wallet proposes replacement language against a named
canonical clause and supplies a rationale.

**2. Interpretation.** Validators compare the proposed language with the
agreement and normalize the result to `ACCEPT`, `COUNTER`, or `REJECT`.

**3. Canonical effect.** An accepted proposal versions the clause. Rejected or
countered language remains visible in the docket without silently changing the
execution copy.

**4. Obligation creation.** Accepted language identifies a responsible party,
due interval, and independently reproducible evidence standard.

**5. Countersignature.** Two signatures activate a negotiating agreement.
Signature count and status persist on-chain.

**6. Evidence review.** Validators classify an attestation as `FULFILLED`,
`REMEDY`, or `BREACH`. The verdict changes obligation status and party
reputation.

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
| Party and agreement creation | `register_party`, `open_agreement` |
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

Verified baseline: GenVM lint and schema validation passed; all `7` direct tests
passed; the production frontend builds successfully against the public
StudioNet address.

`corepack pnpm run seed` is reserved for initializing a fresh deployment
because it creates real parties, agreements, proposals, and evidence records.

## Confidential Material

No secret is included in this repository. Deployment tools read
`GENLAYER_PRIVATE_KEY_1` from the ignored workspace `.env`. The browser bundle,
README, deployment manifests, and tracked environment example contain only
public addresses and explorer URLs.

Released under MIT.
