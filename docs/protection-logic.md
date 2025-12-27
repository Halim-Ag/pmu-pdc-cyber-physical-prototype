# Protection Logic

This document describes the protection and decision-making logic implemented in the **PMU–PDC Cyber-Physical Monitoring and Control Prototype**.

The protection logic is intentionally designed to be **simple, fast, and observable**, allowing the effects of communication timing and cyber–physical interaction to be studied without algorithmic complexity obscuring system behavior.

---

## Design Intent

The objective of the protection logic is **not** to replicate utility-grade relays or advanced protection schemes.

Instead, it is designed to:
- Enable **early fault awareness**
- Operate under **non-deterministic communication**
- Demonstrate **closed-loop cyber–physical control**
- Remain interpretable during post-event analysis

This approach isolates timing and communication effects from complex protection heuristics.

---

## Monitored Electrical Quantities

The Software PDC continuously monitors the following quantities:

- **System frequency**
- **Voltage magnitude**

These measurements are received as time-stamped telemetry from the power system digital twin.

---

## Detection Strategy

### Threshold-Based Detection

Abnormal system behavior is detected using predefined thresholds on:

- Frequency deviation from nominal
- Voltage magnitude violations

This logic prioritizes:
- Deterministic execution
- Low computational overhead
- Predictable response timing

The thresholds are chosen to clearly indicate unstable operating conditions rather than marginal disturbances.

---

## Real-Time Constraints

Protection decisions are made under the following constraints:

- Telemetry arrives over UDP with variable timing
- Packet loss and jitter may be present
- Processing must not block the telemetry stream

The logic therefore avoids:
- Sliding-window buffering
- Retrospective analysis
- Multi-stage decision pipelines

This ensures timely reaction under imperfect communication conditions.

---

## Closed-Loop Actuation

Upon detection of abnormal conditions, the Software PDC issues a **trip command** back to the power system model.

### Actuation Characteristics

- Control commands are transmitted via UDP
- A single control value is sufficient to trigger breaker operation
- Actuation occurs during the same simulation runtime

This completes a **cyber–physical feedback loop**, where software-based monitoring directly influences physical system dynamics.

---

## Scope and Limitations

The protection logic intentionally excludes:

- Adaptive protection schemes
- ROCOF-based prediction
- State estimation
- Coordination with other relays

These exclusions are deliberate and documented to avoid over-claiming system capability.

---

## Research Value

This protection design enables focused study of:

- Control responsiveness under communication delay
- Impact of packet jitter on decision timing
- Interaction between cyber monitoring and physical actuation
- Failure modes caused by cyber-layer degradation

By keeping the logic simple, observed system behavior can be attributed with higher confidence to **cyber–physical effects rather than algorithmic complexity**.

---

## Summary

The protection logic serves as a:
- Minimal but functional control mechanism
- Demonstration of active monitoring systems
- Tool for studying real-time constraints in cyber–physical power systems

Its simplicity is a feature, not a limitation.
