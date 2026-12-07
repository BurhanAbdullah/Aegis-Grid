# Comparison Methodology Audit

**Audit date:** 2026-12-04  
**Scope:** EXP-009 protocol comparison, EXP-013 TLS chain follow-up, and the supporting traffic-analysis and detector evaluations.  
**Evidence boundary:** This is a source/configuration audit of the committed experiment design. It is not a fresh execution or independent replication of the measurements.

## Executive finding

The repository contains meaningful comparative measurements, but they do **not** support treating every row as a single controlled, end-to-end protocol bake-off. EXP-009 holds the offered application payload size and nominal message cadence constant, and it includes mutually authenticated TLS configurations. However, it compares different transport and processing paths: TLS over TCP, AGP/1 handshake over TCP followed by UDP records and optional Reed–Solomon/AONT processing, and a simplified HMAC-only UDP baseline. Those differences are part of the evaluated architectures, but they prevent attributing observed latency or byte differences solely to cryptographic protocol overhead.

The manuscript should therefore describe EXP-009 as a **matched-workload, implementation-level comparison across distinct protocol stacks**, not a transport-neutral or cryptographic-only benchmark.

## 1. Workload and configuration equivalence

EXP-009 configures 300 handshakes, 3,000 application messages, 96 random payload bytes per message, a nominal 5 ms inter-message gap, and a 100 ms deadline. This gives the compared runners a common offered application payload and nominal offered rate.

The equivalence is incomplete:

- TLS carries a timestamp plus the 96-byte payload in a TCP/TLS stream.
- AGP/1 carries a timestamp plus payload in protected records, can fragment each message using the configured (k,n), and performs receiver reconstruction/decryption before delivery.
- HMAC uses a pre-shared group key, UDP datagrams, integrity/authentication but **no confidentiality**, and no public-key handshake.
- The HMAC baseline is therefore a lower-functionality reference, not a security-equivalent replacement for mutually authenticated, confidential AGP/1.
- AGP/1 handshake records are framed over TCP, while its application records use UDP; TLS application data uses TCP; HMAC uses UDP.
- The runner uses a single sender process and receiver process for the socket workload, but per-protocol buffering, scheduling, framing and transport semantics remain different.

**Interpretation:** workload payload and nominal send cadence are aligned; security services, transport, framing, fragmentation, receiver work and delivery semantics are not fully equivalent.

## 2. Authentication and cryptographic matching

EXP-009 contains both server-authenticated and mutually authenticated TLS cases. Only mutual-auth TLS is the appropriate authentication-level comparator for AGP/1, which authenticates both endpoints. Server-only TLS rows must remain labelled as weaker-authentication references and must not be used to claim an apples-to-apples handshake advantage.

The mutual TLS configurations cover:
- X25519 + ML-DSA-65,
- ML-KEM-768 + ML-DSA-65,
- X25519MLKEM768 + ML-DSA-65,
- classical X25519 + ECDSA-P256.

AGP/1 configurations include ML-KEM-768/ML-DSA-65, hybrid X25519+ML-KEM-768/ML-DSA-65, an RS(5,7) variant, and an ML-DSA-44 variant. Consequently, only selected configurations are close in primitive/security-level intent; the whole matrix is not a strict one-to-one pairing.

EXP-013 addresses a specific certificate-chain byte mismatch by measuring mutual TLS with default and leaf-only chains. The leaf-only TLS variant uses peer leaf pinning / partial-chain trust and changes trust semantics. The repository's decision log correctly restricts EXP-013 to byte and CPU comparison, not as a deployable CA-path-validation configuration. It is an informative sensitivity analysis, not a fully equivalent production PKI comparison.

## 3. Transport, latency and delivery semantics

EXP-009 latency is not measured over a common transport:
- TLS: TCP with TCP_NODELAY; application receive after stream framing.
- AGP/1: TCP handshake, UDP records; receive timestamp is associated with the message after k fragments have arrived and the receiver has reconstructed/decrypted it.
- HMAC: UDP; message accepted after HMAC verification.

Thus one-way latency includes different transport reliability/ordering behaviour and different receiver-side work. TLS's TCP retransmission/ordering semantics are not equivalent to AGP/1/HMAC UDP datagrams. The 100 ms configured deadline is not sufficient by itself to make these delivery semantics equivalent.

For AGP/1 RS(5,7), wire bytes are calculated from n transmitted datagrams and include IPv4+UDP headers. TLS wire bytes use a TLS record overhead estimate plus IPv4+TCP headers, not a packet capture of actual TCP segmentation, acknowledgements, retransmissions or options. The byte values are therefore modelled per-message wire estimates, not complete observed link-layer traffic totals. HMAC byte count is derived from the generated datagram plus IPv4+UDP header.

**Required reporting language:** distinguish application payload, protocol/record bytes, estimated IP-layer bytes, and measured total network bytes. Do not call these estimates packet-capture totals.

## 4. Handshake measurement and uncertainty

EXP-009 reports handshake wall-time summaries (including median and p99) from 300 handshakes per TLS/AGP configuration. The worker's summary function also calculates mean, p95, minimum and maximum, but the EXP-009 CSV output retains only median and p99. The current summary table does not provide standard deviation, confidence intervals, bootstrap intervals, or repeated independent-run variation.

EXP-013 measures TLS handshakes in memory, in one process, and reports median/p99 CPU time for 300 handshakes after warm-up. This is not the same measurement boundary as EXP-009's socket-level wall time. The two should not be placed in the same latency column or interpreted as interchangeable.

The timing runs are documented as measurements on one virtualised x86-64 VM. Reproducibility is appropriately described as in-distribution rather than byte-identical for timing studies. No evidence in the audited runner/configuration establishes cross-machine variance or independent replication.

**Required reporting language:** provide n, median, p95/p99, and a clearly defined uncertainty interval at the independent-run or session/handshake level where raw observations permit it. Avoid treating individual messages from one run as independent replicates. If no suitable interval exists in the committed raw data, state that it was not estimated.

## 5. Traffic-analysis and detector comparison

EXP-006 has a stronger split discipline than a random per-window split: sessions are separated into train, validation and held-out test groups; model selection uses validation sessions; final evaluation is on held-out test sessions; uncertainty is estimated by cluster bootstrap over test sessions; and a permutation test is recorded. This is a sounder basis than treating correlated windows as independent samples.

Limitations remain explicit:
- the attacker uses 33 hand-designed features and four classical model families;
- window alignment is known;
- there is no target-network training or deep sequence attacker;
- one captured workload and one VM/loopback setup underpin the traces;
- the reported AUC is evidence against the tested shaper under the tested attacker, not a universal bound on attacker capability.

EXP-007 calibrates thresholds on benign sessions and tests held-out attack families, but the register records that all detectors alarm during benign congestion and that Shewhart's discrete score prevented perfectly matched calibration. The detector comparison must retain these caveats; no claim of CAP superiority is supported.

## 6. Reproducibility and provenance

The repository has useful safeguards:
- experiment configs are committed;
- run directories record config, environment and status;
- seeded stochastic studies are documented as exactly reproducible on pinned versions;
- timing studies are correctly described as reproducible in distribution;
- manuscript values and figures have dedicated regeneration checks;
- failed experiments and negative results are retained in the register.

The historical validation report records successful runs on a reference environment, but this audit did not rerun those experiments. Historical report statements are not evidence of a new CI pass for this PR.

## 7. Required claim boundaries

The following distinctions must be maintained in the paper and artifact:

1. **EXP-009:** matched offered workload / implementation-level comparison; not transport-neutral and not a pure cryptographic overhead comparison.
2. **Mutual TLS:** use mutual-auth rows for authentication-matched discussion; server-only rows are secondary references.
3. **HMAC:** integrity/authentication-only, pre-shared-key baseline; no confidentiality or public-key handshake.
4. **EXP-013:** in-memory TLS CPU/bytes and altered leaf-only trust semantics; do not present as a deployable equivalent PKI configuration.
5. **Bytes:** distinguish calculated per-message IP-layer estimates from measured complete network traffic.
6. **Latency:** distinguish TCP stream delivery from UDP fragment reconstruction; do not imply identical delivery guarantees.
7. **Uncertainty:** do not invent confidence intervals absent raw independent replicates; report the available n and quantiles and identify missing uncertainty.
8. **Deployment:** all network timings remain VM loopback measurements; no WAN, TSN, switching, wireless or embedded-device validation is established.
9. **Plant:** cyber-physical validation remains one simulated IEEE 14-bus dynamic case, not a field or multi-system validation.

## 8. Follow-up work before stronger comparative claims

- Add repeated independent timing runs with recorded run-level seeds/configuration and summarize between-run variation.
- Preserve per-handshake/per-message raw timing samples and compute uncertainty using run/session clusters, not naïve message-level resampling.
- Add a common-transport sensitivity study (e.g. all UDP where semantically possible, or all stream-based where semantics permit) while retaining a separate architecture-realistic comparison.
- Capture actual packet traces if claiming total network bytes; otherwise retain the current estimate terminology.
- Make the HMAC baseline's missing confidentiality and pre-shared-key assumption prominent in every comparison table.
- Add a paired table mapping each AGP/1 row to its closest TLS row and explicitly mark non-paired rows.
- Keep embedded hardware, real network, formal verification and broader plant validation marked as not established until measured.

## Audit conclusion

The comparison methodology is **partially controlled and transparently documented, but not fully apples-to-apples**. The current evidence supports scoped implementation-level trade-off statements. It does not establish general protocol superiority, deployment readiness, or production assurance.
