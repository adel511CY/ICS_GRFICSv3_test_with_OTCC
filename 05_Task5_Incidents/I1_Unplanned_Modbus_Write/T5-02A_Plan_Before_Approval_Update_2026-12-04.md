# Scenario 1 - Unplanned Modbus Write

## 1. Exercise Objective
Simulate an unplanned Modbus write reaching the PLC outside
the approved operational change window and validate detection
using custom Suricata IDS rules.

## 2. Approval
Team approval: Obtained (confirmed by project operator).
Approval evidence: To be cross-referenced with the team's
existing approval record.
Change Request ID: CR-T5-I1-01 (proposed; verify against Change Log).

## 3. Test Scope
Source: HMI - 192.168.90.107
Destination: PLC - 192.168.95.2
Protocol: Modbus TCP
Destination Port: 502
Function Code: 16 (Write Multiple Registers)
Register: 1054 (PLC variable %MW30 - TEST_INT)
Quantity: 1 register
Original value: 0

## 4. Detection
Expected Suricata rule:
SID 9900402 - HMI Modbus Function Code 16 multiple register write.

Monitoring interface: Router eth2.
Expected source: 192.168.90.107
Expected destination: 192.168.95.2:502

SID 9900401 is not expected for this source because its rule
excludes the HMI address.

The IDS alert alone does not establish whether the write was
outside an approved change window. The incident timeline and
Change Log must establish that context.

## 5. Safety Conditions
- Restrict the test to TEST_INT at Modbus address 1054.
- Write exactly one register in one transaction.
- Do not write to process setpoints, coils, or output variables.
- Do not modify PLC logic, firewall rules, or IDS rules.
- Do not restart PLC, HMI, or router.
- Record the original value before execution.
- Stop immediately if unexpected process behavior or alarms occur.

## 6. Containment
Stop the test client immediately after the single transaction.
Close the Modbus TCP connection.
Do not disconnect operational devices or modify firewall rules
as part of this exercise.

## 7. Recovery
Restore TEST_INT to its recorded original value: 0.
Verify the restored value using Modbus Function Code 03.
Verify that the plant remains operational.
If restoration fails, stop the exercise and follow the
separately approved PLC recovery procedure.

## 8. Evidence
- Pre-exercise TEST_INT read.
- Modbus request and response.
- Suricata fast.log alert.
- Suricata eve.json alert.
- Incident timestamps.
- Post-recovery TEST_INT read.
- Operational status verification.

## 9. Stop Conditions
- Unexpected process alarm or operational change.
- More than one register is addressed.
- Unexpected Modbus response.
- PLC communication loss.
- Original value cannot be restored.
- Suricata monitoring is unavailable.

## 10. Execution Status
PLANNING ONLY - NOT EXECUTED.

Execution is prohibited until the proposed Change Request
is verified and recorded in the official Change Log,
the existing team approval evidence is cross-referenced,
and Suricata logging readiness is confirmed.
