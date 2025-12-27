# PMU–PDC Cyber-Physical Monitoring and Control Prototype

## Overview

This repository presents a **research-oriented cyber–physical system prototype** for real-time power grid monitoring and active control based on **PMU–PDC architectural principles**.

The system integrates:
- A power system digital twin
- Real-time communication
- Time-synchronized data processing
- Lightweight cybersecurity
- Closed-loop software-driven protection

The primary objective is to study **time-deterministic monitoring, communication integrity, and cyber–physical interaction** in modern power systems, rather than offline analysis or static simulations.

---

## What This Project Implements

✔ PMU-like synchrophasor stream generation from a digital twin  
✔ Bidirectional PMU–PDC communication using UDP  
✔ Lightweight encryption for telemetry confidentiality  
✔ Real-time voltage and frequency disturbance detection  
✔ Closed-loop breaker trip control (PDC → grid model)  
✔ Multithreaded architecture for latency-safe operation  
✔ Event-triggered forensic data logging for post-analysis  

---

## System Architecture

The system mirrors modern wide-area monitoring concepts by tightly coupling **synchronized measurement, communication, and control** within a single cyber–physical loop.

Detailed design documentation is available here:

- [System Architecture](docs/architecture.md)
- [Communication Layer](docs/communication.md)
- [Protection Logic](docs/protection-logic.md)

---



### Multithreaded Event Logging & Reporting

This design ensures the system continues operating at real-time rates while forensic data is captured asynchronously.

- Real-time monitoring executes in the main processing thread
- Heavy I/O operations (data archiving, report generation) are offloaded to background threads
- This prevents blocking behavior during critical grid events and preserves measurement continuity

Example threading pattern:

t = threading.Thread(target=generate_event_report, args=(...))
t.start()

### Data Logging

When abnormal behavior is detected, logging is performed asynchronously to avoid interrupting real-time monitoring:
- Time-stamped measurements are stored
- Communication performance metrics are recorded
- Packet arrival timing is logged

This creates a basic **event record** that can be analyzed offline to determine whether observed behavior was:
- Electrical in nature
- Influenced by communication artifacts

---

### How to Run the Project

This prototype consists of a **Simulink-based power system digital twin** and a **Python-based software PDC** communicating via UDP.  
Electrical disturbances are **automatically introduced when the Simulink model is running**.

---

### Prerequisites

- MATLAB with Simulink installed  
- Python 3.8 or newer  
- Install Python dependencies:

pip install -r requirements.txt

## Step 1 — Run the Power System Digital Twin
- Open MATLAB.
- Navigate to the Simulink/ directory.
- Open the main Simulink model.
- Click Run.

The model will:
- Begin streaming PMU-like telemetry over UDP
- Automatically introduce predefined electrical disturbances
- Listen for external trip commands from the software PDC

## Step 2 — Start the Software PDC
From the project root directory, run:

python src/dashboard.py

The PDC will:
- Receive and decrypt telemetry streams
- Monitor voltage and frequency in real time
- Track communication behavior (latency, jitter, packet continuity)
- Issue breaker trip commands when abnormal conditions are detected
- Log events asynchronously without interrupting real-time monitoring

## Step 3 — Observe System Behavior
- Monitor real-time dashboards for electrical and communication metrics
- Confirm closed-loop breaker actuation during disturbances @t=2s
- Review generated logs and reports for post-event analysis

This workflow demonstrates a complete cyber–physical monitoring and control loop under real-time conditions.

### Tools & Technologies

- MATLAB / Simulink — real-time power system modeling
- Python — stream processing and analysis
- NumPy / Matplotlib — numerical computation and visualization
- UDP sockets — real-time data transmission
- Wireshark — packet-level inspection and validation (external)
- Multithreading — latency-safe background processing

---

### Current Limitations

- Simplified synchrophasor framing for research purposes (not full IEEE C37.118 compliance)
- Protection logic is experimental and not utility-certified
- Incident reporting is prototype-level
- No formal root-cause classification engine
- No hardware PMU or HIL integration(No physical hardware)

---

### Planned Extensions (Not Yet Implemented)

- Automated fault window extraction (pre / during / post event)
- Time-synchronization stress testing
- Separation of electrical vs communication-induced anomalies
- Multi-PMU data aggregation and alignment
- Hardware-in-the-loop PMU experimentation

---

### Disclaimer

This project is an **educational and research prototype**.  
It is not intended for operational grid protection or control.

---

### Author Notes

This work was developed to deepen understanding of:
- Synchronized power system monitoring
- Closed-loop control under communication constraints
- Cyber–physical system behavior
- Practical challenges in real-time power system data pipelines