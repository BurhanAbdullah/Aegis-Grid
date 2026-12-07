# Manuscript Forensic Audit — 2026-12-06

## Scope and evidence

This audit compares:
- the uploaded 26-page candidate manuscript, `Manuscript_AegisGrid_Revised.pdf` (uploaded 2026-12-04);
- the original five-author `Manuscript_R0.docx` (uploaded 2026-12-02);
- the uploaded Reviewer 1 report (long-titled DOCX, 13 paragraphs);
- the verbatim Reviewer 2 comments preserved in the user's 2026-11-25 project conversation;
- the repository at `main@af9c5136fca5a7766510e0183e7d3912b8783835`, plus the current PR #12 branch.

The candidate manuscript is not committed in the repository. The repository's `check_manuscript_numbers.py` verifies that `results/paper_values.json` is regenerated from raw result directories; it does **not** parse the submitted PDF or prove that each displayed manuscript occurrence equals its mapped result key. The historical report's manual 288-number/52-number crosscheck is a separate historical assertion, not an automated check of the PDF uploaded on 2026-12-04.

## Critical manuscript/repository discrepancies

1. **Reference list is not in the state claimed by the historical validation report.** The candidate PDF still contains duplicate bibliography entries: [1] and [30] are the same Chawla et al. paper; [13] and [20] are the same NIST announcement; [22] and [33] are the same Naz et al. paper. The PDF also cites Gu et al. as the 2022 arXiv preprint at [24], whereas the repository's final validation report says the journal version was substituted. The verified journal record is IEEE Transactions on Information Theory, vol. 68, no. 10, pp. 6904–6914, Oct. 2022, DOI 10.1109/TIT.2022.3174008. The uploaded PDF therefore does not match that report.
2. **Authorship metadata is not cleanly mapped.** The PDF retains five authors and both corresponding-author markers, consistent with the original. However, the affiliation list uses marker 3 twice while the author line has only one superscript 3 for Mohit Bajaj; the mapping of the additional University of Business and Technology address is ambiguous. Do not silently change author order, affiliations or corresponding authors. The original source must be used to resolve the marker mapping.
3. **Branding remains in the paper.** The PDF uses “Aegis-Grid” in the abstract, body, figure caption, Table 12 and conclusion, and uses “AGP/1” throughout. The clean-room instruction in the project conversation requires an unbranded research manuscript and a neutral title. This is not yet satisfied.
4. **The abstract contains a materially mismatched TLS comparison.** “a package-transform all-or-nothing transform” is repetitive. More importantly, it compares the AGP/1 ML-KEM-768/ML-DSA-65 socket handshake (5.74 ms) with the TLS hybrid X25519+ML-KEM-768/ML-DSA-65 result (4.79 ms), while calling them the same primitives. Table 11 and Section 4.9 show the correct same-suite comparison: AGP/1 ML-KEM-768/ML-DSA-65 5.74 ms vs mutual TLS ML-KEM-768/ML-DSA-65 3.55 ms; for the hybrid suite, AGP/1 5.68 ms vs mutual TLS 4.79 ms. The abstract must state both pairs and keep EXP-002 CPU time (3.72 ms) separate from EXP-009 socket wall time and EXP-013 in-memory TLS CPU time.
5. **The Data and Code Availability statement is incomplete for archival publication.** It points to commit `af9c513` and branch `main`, says there is no archival identifier, and acknowledges restrictions on redistribution/derivative use. It must be updated only after the final reviewed commit is established; do not claim a DOI or unrestricted reuse.
6. **The historical validation report is stale on author count and reference status.** It says the manuscript lists one author and that Gu et al. was changed to the journal version. The uploaded PDF lists five authors and still cites the arXiv version. This requires a dated addendum/correction to the audit record; do not overwrite the historical report.
7. **Figure-check CI failure was real.** GitHub run #113 (PR #12 initial head) passed environment, compile, 102 tests, four mutation checks, provenance, 1,172 paper-value derivations and all nine smoke runners, but failed because cross-environment PNG/PDF renders were compared byte-for-byte. The fix now checks data/source/diagram files strictly and makes image byte comparison opt-in via `AEGIS_STRICT_FIGURES=1`. It does not relax numerical or CSV checks.

## Reviewer 1 traceability

The uploaded Reviewer 1 report contains five technical comments, a scientific-contribution assessment, and presentation comments. The paper addresses some of these, but not all are fully closed.

| Reviewer 1 request | Current manuscript evidence | Status |
|---|---|---|
| Explain timing side channels in power-system networks and attacker scenarios | Introduction and traffic-analysis sections describe timing/volume inference; EXP-006/011 use held-out multivariate attackers | Addressed, but should add a concrete operational scenario and avoid implying broad threat coverage |
| Expand related work on timing vulnerabilities and PQC transition | References include encrypted traffic analysis, IEC 62351 and PQC transition sources; no clearly delineated related-work section | Partial; strengthen synthesis and verify incomplete entries |
| Conduct empirical PQC benchmarks and relate them to CPS/OT devices | EXP-002 measures primitives and handshake on one x86-64 VM; Cortex-M4 figures are external estimates | Partial; embedded/OT device cost remains unmeasured and must remain explicit |
| Quantify initial KEM handshake overhead against a sub-50 ms window | EXP-009 measures loopback handshake wall time; EXP-002 measures CPU time; handshake network round trip excluded in limitations | Partial; no end-to-end startup test under representative network/OT conditions |
| Specify parameter sets and native/hybrid deployment | Protocol sections list ML-KEM/ML-DSA suites and hybrid X25519; ML-KEM-512 unavailable | Addressed with limitation; verify negotiation wording against actual suite-selection code |
| Reduce overlap between Figures 1 and 2 and show L1 interaction | Figure 1 is end-to-end architecture; Figure 2 is layer/module/evidence map; L1 handshake appears in Figure 1 | Mostly addressed; visual redundancy is reduced but both figures remain similar in layout |
| Correct capitalization, missing “(AA)” and typographical defects | Several wording and metadata defects remain, including repeated phrase in abstract and affiliation-marker ambiguity | Partial; proofread required |
| Add N=30 to the fragmentation figure and improve figure/caption sizing | PDF contains N=30 in text, but the exact reviewer-referenced figure must be checked against the source artwork; figures/captions fit on the inspected pages | Not conclusively verified; inspect figure source and all pages at final typesetting |

The scientific-contribution paragraph is positive assessment, not a requested change.

## Reviewer 2 traceability

The verbatim Reviewer 2 report has 13 numbered requests. The following status is based on the candidate PDF and repository evidence, not on the candidate response letter.

| Reviewer 2 request | Current evidence | Status |
|---|---|---|
| R2.1 Scope title/abstract/conclusion to supported traffic classes | Supervisory and wide-area scope; protection-class traffic explicitly excluded | Addressed |
| R2.2 Complete protocol details and full costs | AGP/1 protocol, ML-KEM/ML-DSA, AES-GCM, certificates, replay, deadline, key update and costs documented | Partial: revocation, anti-DoS cookie, explicit handshake timeout/termination and formal verification remain absent |
| R2.3 Define AONT, valid bound, distinguish from AEAD | Package-transform AONT and computational bound; legacy XOR leakage retained as comparison | Addressed with limitation: bound weak for short shards and applies only under stated key-exposure model |
| R2.4 Multivariate traffic attacker, held-out traces, effect sizes and power | EXP-006/011 with session split, cluster bootstrap, permutation test and MDE | Addressed within the limited attacker/sample/network scope |
| R2.5 Define CAP and compare change-detection baselines | CAP equation/policy and EWMA/CUSUM/Shewhart comparison in EXP-007 | Addressed; paper correctly says CAP is EWMA-type and not superior |
| R2.6 Plant model, invariant analysis, actuator limits and fallback duration | IEEE 14-bus, EXP-014 actuator headroom, 176.5 s simulated crossing at 0.1 pu/min | Partial: no formal invariant/safe-set proof or general maximum fallback rule |
| R2.7 Fragment-loss DoS, erasure coding/multipath trade-off | Reed–Solomon k-of-n, independent/burst loss, multipath result reported | Addressed with residual burst-loss limitation |
| R2.8 Implement on representative hardware or strictly label simulation | One virtualised x86-64 VM; no RTU/IED/relay hardware | Partial by explicit scope restriction; no hardware evidence |
| R2.9 Fair IEC 62351/TLS baselines and release reproducibility materials | TLS 1.3 and HMAC-style baseline; configs/raw results/seeds in repository | Partial: HMAC is not conformant IEC 62351; transports and security services differ; comparison audit added in PR #12 |
| R2.10 Remove unsupported safety, indistinguishability and determinism claims | Manuscript qualifies null attacker result, bounded hold, no protection-class claim | Mostly addressed; retain strict terminology review |
| R2.11 Correct numbering, tables, notation, duplicate references and AONT citation | Duplicate references remain in candidate PDF; Gu et al. remains arXiv citation | Not fully addressed |
| R2.12 Audit references and add foundational works | Relevant literature added, but bibliography duplicates and incomplete metadata remain | Partial; full bibliographic verification required |
| R2.13 Rewrite abstract and proofread incomplete claims/captions | Abstract is substantially rewritten but has repetitive phrase and timing-boundary ambiguity | Partial |

## Manuscript changes required before a clean final

- Rebuild the candidate manuscript from the original `Manuscript_R0.docx` so the five authors, original affiliations, both corresponding authors, author-contribution statement, funding and conflict-of-interest declarations are retained.
- Use a neutral, unbranded title and remove product branding from prose, figure captions and property tables, while describing the protocol generically.
- Correct bibliography duplicates and update the Gu et al. entry only after bibliographic verification.
- Correct the abstract's duplicated phrase and explicitly distinguish CPU, in-memory and loopback wall-time measurements.
- Add a concrete timing-side-channel scenario and a focused related-work synthesis.
- State exactly which parameter sets are supported and which are unavailable; describe suite selection only as implemented.
- Verify every figure request against the actual source diagram, including the N=30 label.
- Update the Data and Code Availability statement to a final immutable commit/release only after final CI and repository review.
- Run a PDF-to-evidence audit on the final rebuilt manuscript. The existing `check_manuscript_numbers.py` alone is not a manuscript-text checker.

## Execution boundary

This audit does not claim that full, registered experiments have been rerun on GitHub. PR #12's GitHub workflow run #113 executed the smoke configurations only. The 1,172-value check derives values from committed raw runs; it does not independently replicate the full data-collection experiments. Full experiment replication, external network validation, embedded hardware, formal safety proof and independent replication remain separate evidence requirements.


## Exact abstract corrections supported by the current evidence

The abstract should not present 3.72 ms CPU time as though it were directly comparable to the 5.74/4.79 ms socket wall-time values. The two correct matched-suite socket comparisons from Table 11 are:
- ML-KEM-768/ML-DSA-65: AGP/1 5.74 ms vs mutual TLS 3.55 ms.
- X25519+ML-KEM-768/ML-DSA-65 hybrid: AGP/1 5.68 ms vs mutual TLS 4.79 ms.

The CPU comparison in EXP-013 is a separate measurement boundary:
- AGP/1 ML-KEM-768/ML-DSA-65: 3.72 ms median CPU, both parties in memory (EXP-002).
- TLS ML-KEM-768/ML-DSA-65 leaf-only: 3.08 ms median CPU, both parties in memory (EXP-013).

The abstract should explicitly say that 0.977 delivery at 10% loss is for the independent/Bernoulli loss model; the burst-loss result is lower and must not be silently conflated with it.

## Verified bibliographic correction

Replace the current [24] arXiv-only entry with the journal publication:
Y. Gu, S. Akao, N. N. Esfahani, Y. Miao, and K. Sakurai, “On the Information-Theoretic Security of Combinatorial All-or-Nothing Transforms,” *IEEE Transactions on Information Theory*, vol. 68, no. 10, pp. 6904–6914, Oct. 2022, doi: 10.1109/TIT.2022.3174008.

This reference is foundational context for combinatorial AONTs; it must not be cited as a proof of the specific package-transform construction implemented here.
