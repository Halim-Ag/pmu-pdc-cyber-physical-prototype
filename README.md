# PMU–PDC Cyber-Physical Monitoring and Control Prototype

## Overview

This project is a **research-oriented cyber–physical system prototype** for real-time power grid monitoring and active control using **PMU–PDC architectural principles**. The system integrates a power system digital twin, real-time communication, synchronized data processing, lightweight cybersecurity, and closed-loop protection logic.

The primary objective is to study **time-deterministic monitoring, communication integrity, and cyber–physical interaction** in modern power systems rather than offline analysis or static simulations.

---

## What This Project Implements

✔ PMU-like synchrophasor stream generation from a digital twin  
✔ Bidirectional PMU–PDC communication using UDP  
✔ Lightweight encryption for telemetry confidentiality  
✔ Real-time frequency and voltage disturbance detection  
✔ Closed-loop breaker trip control (PDC → grid model)  
✔ Multithreaded architecture for latency-safe operation  
✔ Event-triggered forensic data logging for post-analysis  

---

## System Architecture

### 1. Power System Simulation (Digital Twin)

- A transmission-level power system modeled in **MATLAB/Simulink**
- Generates PMU-like measurements including:
  - Voltage magnitude
  - System frequency
  - Sequence identifiers
- Includes a UDP receiver block to accept **external trip commands**
- Electrical disturbances (load loss, short circuits) are introduced manually to test stability

This simulation environment acts as a **real-time digital twin** of the grid.

---

### 2. Communication Layer (Cyber Layer)

- **Bidirectional UDP communication**
  - Uplink: Measurement telemetry (Simulink → PDC)
  - Downlink: Protection control signals (PDC → Simulink)
- **Lightweight Encryption**
  - XOR-based cipher applied at the presentation layer
  - Prevents exposure of raw grid measurements during packet capture
  - Ensures intercepted packets appear unintelligible without the encryption key



Example encryption logic:
```python
decrypted_bytes[i] = encrypted_bytes[i] ^ ENCRYPTION_KEY

The system continuously monitors communication-layer behavior to assess data quality and cyber-health.

**Metrics observed:**
- Packet arrival timing
- Latency variation (jitter)
- Packet continuity (loss, reordering)

These metrics are correlated with power system measurements to detect cyber-induced anomalies affecting grid observability.

---

## Software PDC

### 3.1 Ingestion & Synchronization

The Python-based Phasor Data Concentrator (PDC):

- Receives and decrypts incoming telemetry streams
- Aligns measurements using simulation timestamps
- Handles non-deterministic packet arrival without blocking execution

The design tolerates packet jitter and out-of-order delivery while preserving time coherence.

### 3.2 Monitoring & Detection

The PDC performs continuous real-time evaluation of:

- Frequency deviation from nominal
- Voltage threshold violations

Detection logic is designed for **early fault awareness**, not post-event analysis.  
The focus is on **fast detection under imperfect communication**, not offline accuracy.

## Protection Logic

### 3.3 Closed-Loop Protection

Upon detection of abnormal grid conditions, the PDC issues a **trip command** back to the Simulink breaker model.

This completes an active **cyber–physical control loop**, enabling software-driven intervention.

**Example control signal:**

```python
sock.sendto(struct.pack('!d', 0.0), (UDP_IP, SEND_PORT))



## Data Logging

When abnormal behavior is detected:
- Time-stamped measurements are stored
- Frequency and ROCOF values are preserved
- Packet arrival timing is logged

This creates a basic **event record** that can be analyzed offline to determine whether observed behavior was:
- Electrical in nature
- Influenced by communication artifacts

---

## Tools & Technologies

- MATLAB / Simulink — power system modeling
- Python — stream processing and analysis
- NumPy / Matplotlib — numerical computation and visualization
- UDP sockets — real-time data transmission
- Wireshark — packet-level inspection (external)

---

## Current Limitations

- No automated multi-page incident report generation
- No formal root-cause classification engine
- No hardware PMU or HIL integration
- Simplified synchrophasor data format (research prototype)

---

## Planned Extensions (Not Yet Implemented)

- Automated fault window extraction (pre / during / post event)
- Structured incident report generation (PDF)
- Separation of electrical vs communication-induced anomalies
- Multi-PMU data aggregation and alignment
- Hardware-in-the-loop experimentation

---

## Disclaimer

This project is an **educational and research prototype**.  
It is not intended for operational grid protection or control.

---

## Author Notes

This work was developed to deepen understanding of:
- Time-deterministic monitoring
- Cyber–physical system behavior
- Practical challenges in real-time power system data pipelines

