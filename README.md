# CECY412 – Task 5: ICS Incident Handling

## Project Environment

This work was performed in the GRFICSv3 virtual ICS/OT training
environment. No real production plant or industrial process was involved.

## Scenario Outcomes

### Scenario 1 – Unplanned Modbus Write
A controlled Modbus Function Code 16 write was performed against a
dedicated test-only PLC variable. IDS detection was observed, and the
original test value was restored and verified.

### Scenario 2 – Default Credential Login Attempt
A controlled login attempt using legacy default credentials was rejected
by the HMI. Application access logs recorded the request. A dedicated
Wazuh authentication alert was not observed.

### Scenario 3 – Unauthorized PLC Program Change
A comment-only PLC program modification was compiled as a controlled
test. The original known-good program was restored, and operational
status was manually verified. Automated program-change alerting was
not confirmed.

### Scenario 4 – Unauthorized Device Attempts PLC
A temporary unauthorized DMZ test device made one TCP connection
attempt toward the simulated PLC Modbus TCP service. The firewall
blocked the attempt. The initial IDS rules did not alert on the TCP SYN
traffic because it contained no Modbus application payload.

An additional alert-only Suricata signature was implemented and
validated offline. The preserved unauthorized-source capture generated
alerts, while the authorized HMI capture generated no matching alert.

## Security and Validation Notes

- Firewall enforcement and IDS alerting are separate controls.
- The new IDS signature provides visibility; it does not block traffic.
- Existing Quickdraw rules reported pre-existing parsing/loading
  failures during reload. These were not resolved by this Task 5 change.
- The Suricata control-socket statistics query was unavailable, although
  the reload-completion event was recorded.
- Detailed evidence and limitations were documented in the internal
  project workspace.

## Publication Scope

This public summary intentionally excludes:
- Credentials and authentication artifacts.
- Device IP addresses and detailed network configuration.
- Raw PCAP captures and detailed traffic logs.
- Screenshots and PLC backups.
- PLC source files and operational database files.

Detailed evidence remains in the project's local working repository.
