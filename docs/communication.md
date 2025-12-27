# Communication Layer

This document describes the communication design of the **PMU–PDC Cyber-Physical Monitoring and Control Prototype**.  
The communication layer is treated as a **first-class system component**, not a transparent transport mechanism.

The goal is to study how **non-deterministic network behavior** affects real-time power system monitoring and control.

---

## Design Philosophy

In real-world wide-area monitoring systems, communication is:
- Non-deterministic
- Subject to latency, jitter, and packet loss
- Often the limiting factor in time-critical applications

This project intentionally exposes these effects instead of abstracting them away.

---

## Transport Protocol

### UDP-Based Communication

The system uses **User Datagram Protocol (UDP)** for both telemetry and control signals.

**Why UDP:**
- Minimal overhead
- No retransmission delays
- Exposes timing variability directly
- Commonly used in time-critical monitoring systems

**Trade-off:**
- No delivery guarantees
- No ordering guarantees
- Application layer must tolerate imperfections

---

## Bidirectional Data Flow

### Uplink: Telemetry Stream

- Source: Power System Digital Twin (Simulink)
- Destination: Software PDC (Python)
- Contents:
  - Voltage magnitude
  - System frequency
  - Sequence identifier
  - Simulation timestamp

Telemetry packets are transmitted at a fixed reporting rate defined by the simulation.

---

### Downlink: Control Commands

- Source: Software PDC
- Destination: Power System Digital Twin
- Purpose: Breaker actuation (trip command)

Control packets are transmitted only when abnormal conditions are detected.

---

## Data Confidentiality

### Lightweight Encryption

To prevent exposure of raw grid measurements during packet capture, telemetry packets are encrypted using a **lightweight XOR-based cipher**.

## Purpose:
- Demonstrate data confidentiality concept
- Prevent passive inspection of voltage and frequency values
- Emphasize cybersecurity awareness in smart grid communication

## Scope Note:
This encryption method is used for research demonstration only and is not intended to provide cryptographic security.

### Timing Behavior & Observability

The communication layer is continuously monitored to capture:
- Packet arrival time
- Inter-packet delay variation (jitter)
- Packet continuity (loss or reordering)

These metrics are evaluated alongside electrical measurements to determine whether observed anomalies originate from:
- The physical power system
- Communication-layer degradation
- Combined cyber–physical interaction

### Non-Determinism Handling
The Software PDC is designed to tolerate:
- Variable packet arrival times
- Out-of-order delivery
- Short communication gaps
- No assumptions are made about:
- Perfect periodicity
- Guaranteed delivery
- Constant latency
This design reflects real-world wide-area monitoring conditions.

### Research Insight Enabled
By exposing communication imperfections, the system allows investigation of:
- Timing sensitivity of monitoring logic
- Effects of application-layer scheduling jitter
- Relationship between communication quality and observability reliability
The communication layer is therefore treated as an active participant in system behavior rather than a passive transport mechanism.

### Design Limitations
- No Quality-of-Service (QoS) enforcement
- No time synchronization protocol (e.g., GPS, PTP)
- Simplified packet framing
- Single-PMU data stream
These limitations are intentional and documented to maintain experimental clarity.

### Summary
The communication layer is designed to:
- Preserve real-time characteristics
- Expose non-deterministic behavior
- Enable cyber–physical interaction analysis
- Support closed-loop control under imperfect conditions