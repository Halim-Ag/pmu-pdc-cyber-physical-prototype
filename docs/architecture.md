# System Architecture

This document describes the high-level architecture of the **PMU–PDC Cyber-Physical Monitoring and Control Prototype**.  
The system is designed to study **real-time measurement**, communication, and control interactions in modern power systems under non-ideal network conditions.

The architecture follows a **closed-loop cyber–physical design**, where software-based monitoring logic can directly influence the simulated power grid in real time.

---

## Architectural Overview

The system consists of three tightly coupled layers:

1. **Physical Layer (Power System Digital Twin)**
2. **Cyber Layer (Communication Infrastructure)**
3. **Control & Intelligence Layer (Software PDC)**

These layers operate concurrently to form a **time-critical feedback loop**.

---

## 1. Power System Digital Twin (Physical Layer)

The physical layer is implemented as a **real-time power system model** in MATLAB/Simulink.

### Key Characteristics
- Transmission-level power system representation
- Generates PMU-like measurements:
  - Voltage magnitude
  - System frequency
  - Sequence identifiers
- Executes continuously at a fixed simulation time step

### Actuation Capability
- Includes a UDP receiver block
- Accepts external **trip commands** from the PDC
- Breaker operation directly affects system dynamics

### Disturbances
- Electrical disturbance (faults) are introduced during simulation runtime
- Used to evaluate system observability and protection response

This layer represents the **physical process** in the cyber–physical system.

---

## 2. Communication Layer (Cyber Layer)

The communication layer connects the physical system and the control logic.

### Transport Mechanism
- **Bidirectional UDP**
  - Uplink: Measurement telemetry (Simulink → PDC)
  - Downlink: Control commands (PDC → Simulink)

UDP is intentionally used to expose:
- Packet loss
- Jitter
- Non-deterministic arrival timing

### Data Confidentiality
- Lightweight XOR-based encryption applied to telemetry
- Prevents raw grid measurements from being exposed during packet capture
- Designed for research demonstration, not production security

### Observability
The system continuously monitors:
- Packet arrival timing
- Latency variation
- Packet continuity

These cyber metrics are evaluated alongside electrical measurements to study **cyber–physical coupling effects**.

---

## 3. Software PDC & Control Layer

The control and intelligence layer is implemented in Python and functions as a **software-defined Phasor Data Concentrator**.

### Ingestion & Synchronization
- Receives and decrypts incoming telemetry
- Aligns measurements using simulation timestamps
- Tolerates out-of-order packets and timing variability

### Monitoring & Decision Logic
- Evaluates voltage and frequency in real time
- Detects abnormal operating conditions
- Designed for **fast awareness**, not offline accuracy

### Closed-Loop Control
- Upon detection of abnormal behavior, the PDC issues a trip command
- Control action is sent back to the power system model within the same runtime session

This completes a **cyber–physical feedback loop**.

---

## Asynchronous Event Handling

To preserve real-time behavior:
- Monitoring and control logic run in the main thread
- Event logging and report generation execute in background threads

This design prevents blocking during critical grid events and preserves data continuity.

---

## Architectural Design Intent

This architecture is intentionally designed to:
- Emphasize **timing and communication constraints**
- Expose cyber-induced observability issues
- Separate monitoring, control, and logging concerns
- Enable future extension toward HIL and multi-PMU systems

It is not intended to replicate a production PMU deployment, but to provide a **controlled experimental platform** for cyber–physical power system research.

---

## Scope Note

- Synchronization is simulation-time-based
- PMU framing is simplified
- No GPS time source or hardware PMU is used

These design choices are documented explicitly to avoid misinterpretation of results.
