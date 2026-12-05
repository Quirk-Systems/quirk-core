# Creative portability invariants — candidate discussion v0.1

Status: candidate review only. Authority effect: none. This is not an amendment to contracts/v0.2, a new frozen tranche, or a declaration of adoption.

## Proposed invariants

- Stable creative identity is distinct from file digest, revision, projection ID, local engine ID and authorization. A different representation may preserve identity; a changed byte sequence requires new content evidence.
- Native source and authored choices survive independently of convenient runtime exports. Preserve a traceable predecessor and do not destructively overwrite the source when translating.
- Authored choices designated protected must be inventoried in the source baseline, not reconstructed from a destination's self-reported list. A downstream representation cannot delete, redefine or waive them to appear conformant.
- Portability covers asset, composition, behavior, expression, intent and production capability. Distinguish verified preservation, known loss, unknown preservation and justified nonapplicability. Unknown is never a preservation claim. An inapplicable dimension may be defensible; an inapplicable protected choice is not preservation.
- File integrity, format conformance, semantic equivalence, rights, independent review and authority are distinct findings. Rights and evidence assertions are not their verification.
- A declared nonprotected loss may be accepted only through the appropriate human disposition. Missing, changed, lost or unverifiable protected choices hold any claim of successful transfer.
- A portable behavior graph carries capability and authored constraints, not runtime authorization. Human approval is narrow, revision- and effect-specific; importing, validating or previewing never grants publish, execution or modification authority.
- Every consequential transformation has source-bound evidence, including exact bytes, tool and destination versions, parameters, observed losses and unresolved checks; provenance must survive independently of one vendor's UI.

## Relationship to existing contracts

This proposal extends discussion of source/evidence/decision separation without changing existing constitutional or quality invariants. Quirk OS artifact, asset, media-derivative and source-binding contracts remain the responsible operational objects. A package is an exchange envelope, not an alternate owner or admission path. See Quirk OS candidate [PR #160](https://github.com/Quirk-Systems/quirk-os/pull/160).

## Before amendment

Identify exact impacted frozen contracts and consumer inventory; review positive, negative and adversarial examples, source-baseline omission and revision-drift cases; test independent resumption and the Human Gate; propose a separate compatible version/migration only if required; preserve historical tranche and digest; follow existing contract governance, independent review and human approval. Do not modify frozen files as part of this proposal.
