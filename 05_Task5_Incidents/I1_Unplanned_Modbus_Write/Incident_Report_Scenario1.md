# Incident Report – Scenario 1
## Unplanned Modbus Write to PLC Outside Approved Change Window

### 1. Incident Information

- Incident ID: I1
- Scenario: Unplanned Modbus Write to PLC
- Exercise Date: 4 December 2026
- Environment: GRFICSv3 ICS Security Lab
- Source Device: HMI – 192.168.90.107
- Destination Device: PLC – 192.168.95.2
- Protocol: Modbus TCP (Port 502)
- Change Request: CR-T5-I1-01
- Exercise Status: Completed
- Overall Result: Detection and recovery successful

This was an authorized, controlled lab exercise under CR-T5-I1-01. It simulated an unexpected Modbus write outside the normal operational change window. The test itself was approved by the project team.

### 2. Incident Description

A controlled Modbus Function Code 16 (Write Multiple Registers) request was sent from the HMI to the PLC. The request targeted the dedicated TEST_INT variable at Modbus holding register address 1054.

The original value was verified as 0. The test temporarily changed the value to 1, verified the write, and then restored the original value to 0.

The exercise was designed to validate whether the Suricata IDS could detect an HMI-originated FC16 write to the PLC.

### 3. Timeline of Events

| Local Time (UTC+3) | Event | Result |
|---|---|---|
| 15:40:59 | Pre-write register verification | TEST_INT = 0 |
| 15:41:01 | HMI sent FC16 write to register 1054 with value 1 | PLC acknowledged the write |
| 15:41:01 | Suricata generated SID 9900402 alert | Detection successful |
| 15:41:01 | GRFICS default SID 9000001 alert generated | Detection successful |
| 15:41:01 | FC03 read-back verification | TEST_INT = 1 |
| 15:41:55 | Recovery procedure started | Current value confirmed as 1 |
| 15:41:57 | HMI sent FC16 restoration request with value 0 | PLC acknowledged the write |
| 15:41:57 | Suricata generated SID 9900402 alert for restoration | Detection successful |
| 15:41:57 | Final FC03 verification | TEST_INT = 0 |

### 4. Detection

Suricata detected the test write using the custom rule:

- SID: 9900402
- Signature: CECY412: HMI Modbus Function Code 16 multiple register write
- Source: 192.168.90.107
- Destination: 192.168.95.2:502
- Function Code: 16
- Register Address: 1054
- Quantity: 1

The alert was recorded in eve.json and fast.log.

The default GRFICS signature SID 9000001 also detected the Modbus write.

Suricata recorded the alert action as "allowed". This confirms that the IDS detected the traffic but did not automatically block the request.

### 5. Evidence Collected

The following evidence was preserved:

1. T5-04B_FC16_Write_Execution.txt – Original value, FC16 request, PLC acknowledgement, and read-back value 1.
2. T5-04C_Recovery_Verification.txt – Recovery request and final verification that TEST_INT returned to 0.
3. T5-04D_Final_Capture_and_Alert_Check.txt – Capture summary and Suricata alert records.
4. T5-04E_FC16_PCAP_Payload_Verification.txt – Packet-level evidence of both FC16 requests.
5. Captures/T5-04A_Retry2_FC16.pcap – Network capture containing the test write and restoration traffic.
6. T5-03J_PreExecution_Suricata_Readiness.txt – Pre-execution Suricata status and custom rule configuration.

PCAP SHA256:

c55656fc01e0314933c5c577e96fac63ec2fc3e3b563783c6e849d7c64290503

Capture statistics:
- Packets captured: 839
- Packets received by filter: 839
- Packets dropped by kernel: 0

### 6. Containment Actions

- The test was limited to the dedicated TEST_INT register.
- No production setpoint was intentionally modified.
- No further test writes were performed beyond the initial test write and the restoration request.
- The original register value was restored immediately after verification.
- The IDS generated alerts but did not automatically block the Modbus traffic.
- No broad firewall or network changes were made during this exercise.

For a real operational incident, the OT security and operations teams should assess the source device and consider isolating or restricting unauthorized Modbus access through an approved containment procedure.

### 7. Recovery Actions

The recovery procedure was successful:

1. Read the current TEST_INT value and confirmed it was 1.
2. Sent an FC16 request to restore register 1054 to 0.
3. Received a successful PLC acknowledgement.
4. Performed a final FC03 read.
5. Verified that TEST_INT returned to its original value of 0.

Recovery Result: PASS.

### 8. Root Cause and Analysis

The exercise demonstrated that an HMI-originated Modbus FC16 write can reach the PLC and modify the targeted register.

The custom Suricata rule successfully identified the FC16 operation. However, the IDS operated in alert-only mode, allowing the request to reach the PLC.

The exercise also demonstrated the importance of correlating Modbus alerts with approved change records and operational change windows. A protocol alert alone does not establish whether a write was authorized.

### 9. Lessons Learned

- Modbus write operations should be monitored and associated with approved change records.
- HMI and engineering workstation access to PLCs should be restricted to authorized sources.
- Suricata custom rules can provide visibility into specific Modbus function codes.
- IDS alerts do not automatically prevent unauthorized writes.
- OT containment procedures must account for operational availability and safety.
- Recovery procedures should verify the original PLC register value after a test or incident.
- Evidence should include packet captures, IDS alerts, request details, and recovery verification.

### 10. Final Assessment

Scenario 1 was completed successfully.

- Modbus FC16 write executed: PASS
- PLC acknowledgement received: PASS
- Read-back verification: PASS
- Suricata custom SID 9900402 detection: PASS
- Default SID 9000001 detection: PASS
- PCAP evidence collected: PASS
- Original TEST_INT value restored to 0: PASS

The exercise confirmed that the IDS detected the Modbus write, while also identifying that detection was not equivalent to automatic prevention.

Final Scenario Status: COMPLETED.
