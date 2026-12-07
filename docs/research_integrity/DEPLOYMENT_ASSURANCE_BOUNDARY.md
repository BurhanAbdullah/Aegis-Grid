# Deployment and Assurance Evidence Boundary

**Status as of 2026-12-04:** deployment assurance is **NOT ESTABLISHED**.

This record consolidates the evidence boundary already stated in the threat model, limitations, experiment register and validation report. It does not convert simulation or VM measurements into field evidence.

| Assurance dimension | Evidence currently available | What is not established |
|---|---|---|
| Cryptographic implementation | Tests of the Python implementation using pinned library primitives; protocol composition measurements | Independent cryptographic review, formal protocol proof, side-channel assessment, key-storage assurance, certificate revocation |
| Runtime hardware | Measurements on one virtualised x86-64 Linux VM | RTU, IED, PLC, ARM or microcontroller execution; CPU/memory/thermal limits on target devices |
| Network behaviour | Localhost/loopback socket measurements; modelled loss and delay | WAN, routed networks, switching, TSN, wireless, congestion, jitter and real operational network behaviour |
| Cyber-physical response | Andes simulation of one IEEE 14-bus dynamic case and AGC fallback scenarios | Field plant trials, multiple grid topologies, hardware-in-the-loop validation, formal safety invariants |
| Timing suitability | Measured implementation timing on the VM for selected workloads | Protection-class (approximately 3 ms) suitability; hard real-time guarantees or worst-case execution-time bounds |
| Operational security | Threat model and software tests for replay, authentication, freshness and malformed inputs | Production PKI lifecycle, HSM/TPM integration, secure boot, endpoint compromise resilience, clock-source attack protection |
| Independent assurance | Repository validation records and reproducibility scripts | Independent laboratory replication, third-party audit, certification or regulatory approval |

## Mandatory claim restrictions

1. Do not describe Aegis-Grid as production-ready, deployment-validated, certified, formally verified or safe for operational control.
2. All reported timing results must retain the qualification that they were measured on one virtualised x86-64 VM.
3. All network results must retain the qualification that socket measurements used loopback. Modelled channel impairment is not a substitute for a real network.
4. The plant evidence must be described as a simulation on one IEEE 14-bus dynamic case. It does not establish behaviour on an actual grid.
5. The approximately 3 ms protection class is a stress point only; no protection-class suitability claim is supported.
6. Hardware/RTU/IED validation remains **BLOCKED** until target hardware and a documented test setup are available.
7. The absence of detected attacks or failures in a finite test suite is not proof of security or safety.

## Evidence required to change this status

A future deployment-assurance programme would require, at minimum:
- target RTU/IED/PLC hardware tests with firmware, compiler, CPU, memory and thermal provenance;
- routed-network tests with measured delay, jitter, loss, reordering, congestion and failover under representative traffic;
- hardware-in-the-loop and multi-topology plant studies with documented controller and protection settings;
- independent protocol/cryptographic review and formal analysis of safety-critical state transitions;
- operational PKI, key storage, certificate rotation/revocation and time-synchronisation threat testing;
- independently reproducible test plans, raw traces, acceptance criteria and signed reports.

Until that evidence exists, the correct conclusion remains: **research prototype with bounded simulation and VM evidence; deployment and assurance not established.**
