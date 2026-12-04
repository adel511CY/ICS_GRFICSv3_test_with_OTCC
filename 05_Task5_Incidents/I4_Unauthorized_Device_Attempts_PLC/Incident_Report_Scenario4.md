# Incident Report – Scenario 4
## Unauthorized Device Attempts to Access the PLC

### 1. Incident Information

- Incident ID: I4
- Scenario: Unauthorized Device Attempts PLC
- Exercise Date: 4 December 2026
- Environment: GRFICSv3 ICS Security Lab
- Change Request: CR-T5-I4-01
- IDS Improvement: CR-T5-I4-02
- Source Device: Temporary DMZ test device – 192.168.90.150
- Destination Device: PLC – 192.168.95.2
- Protocol: TCP/502 (Modbus TCP)
- Exercise Operator: محمد الحسن الفرج
- Approval: The project team pre-approved all four Task 5 scenarios.
- Exercise Status: Completed
- Overall Result: Firewall blocking successful; initial IDS detection gap identified and subsequently addressed with a tested custom rule.

This was an authorized, controlled lab exercise. The test used one TCP connection attempt and did not send a Modbus application request or modify PLC process values.

### 2. Incident Description

A temporary test device was attached to the DMZ network using source IP 192.168.90.150. It attempted to establish a TCP connection to the PLC at 192.168.95.2 on port 502.

Only one application-level connection call was made. No Modbus payload, function code, register write, coil operation, or setpoint change was sent.

The connection did not establish successfully. The recorded result was error code 11 (EAGAIN). The TCP stack transmitted two SYN packets for the same connection attempt due to automatic retransmission. These packets do not represent two separate connection calls.

### 3. Timeline of Events

| Time | Event | Result |
|---|---|---|
| 19:38:26 UTC+3 | Scenario 4 exercise plan recorded | Plan documented before execution |
| 19:51:17.070 UTC+3 | One TCP connection call initiated from 192.168.90.150:50559 to 192.168.95.2:502 | No application payload |
| 19:51:17.073 UTC+3 | First TCP SYN observed | Firewall LOGDROP |
| 19:51:18.102 UTC+3 | Automatic TCP SYN retransmission observed | Firewall LOGDROP |
| 19:52:26 UTC+3 | Suricata flow event recorded | State syn_sent; alerted=false |
| 19:52:34 UTC+3 | Post-attempt evidence collected | Two packets captured; zero capture drops |
| After evidence collection | Temporary test device removed | DMZ membership restored and existing containers reported healthy |
| Later on 4 December | CR-T5-I4-02 implemented | SID 9900403 added and Suricata reload completed |

### 4. Firewall Detection and Containment

The router's FORWARD policy was DROP. The explicit TCP/502 allow rule permitted the authorized HMI source 192.168.90.107 to reach the PLC. The unauthorized source 192.168.90.150 did not match that allow rule.

The firewall evidence showed:

- LOGDROP counter: 2 packets and 120 bytes.
- Two NFLOG records with prefix FW DROP.
- Source: 192.168.90.150:50559.
- Destination: 192.168.95.2:502.
- Incoming interface: eth2.
- Outgoing interface: eth1.
- Both packets had the TCP SYN flag set.

The firewall therefore successfully blocked the unauthorized connection attempt.

### 5. Initial IDS Detection Result

During the original Scenario 4 attempt, Suricata did not generate a matching alert in alerts.json or fast.log.

The EVE flow event recorded:

- Source: 192.168.90.150:50559.
- Destination: 192.168.95.2:502.
- Packets to server: 2.
- Packets to client: 0.
- TCP state: syn_sent.
- Flow state: new.
- Alerted: false.

The existing custom SID 9900401 detected Modbus writes from non-HMI sources. The relevant Quickdraw Modbus signatures required Modbus request traffic. The initial TCP SYN packets did not contain a Modbus application request, so the existing rules did not generate an alert.

This was documented as an IDS visibility gap. The firewall prevention control worked, but the initial IDS signature coverage did not detect this connection-attempt pattern.

### 6. Evidence Collected

The following evidence was preserved:

1. Captures/T5-I4_Unauthorized_Device_to_PLC.pcap – Two TCP SYN packets from the unauthorized DMZ test device.
2. Command_Logs/T5-I4_Single_TCP_Attempt.txt – Source, destination, one connect call, result code, and timestamps.
3. Command_Logs/T5-I4_PostAttempt_Evidence.txt – Firewall counters, PCAP packet contents, NFLOG records, and Suricata output.
4. Command_Logs/T5-I4_Suricata_Flow_Event.json – Initial Suricata flow event with alerted=false.
5. Command_Logs/T5-I4_PreTest_Baseline.txt – Pre-test baseline.
6. Command_Logs/T5-I4_Immediate_PreAttempt.txt – Immediate pre-attempt evidence.
7. Scenario4_Exercise_Plan.md – Approved exercise plan and scope.

The PCAP contained two packets, 204 bytes, with zero packets dropped by the capture process.

### 7. IDS Improvement and Validation – CR-T5-I4-02

Following the identified detection gap, the project team approved CR-T5-I4-02 to improve Suricata visibility for TCP SYN attempts directed to the PLC Modbus TCP service.

The new alert-only rule was SID 9900403:

alert tcp !192.168.90.107 any -> 192.168.95.2 502 (msg:"CECY412: Unauthorized TCP SYN attempt to PLC from non-HMI source"; flags:S; flow:to_server,stateless; classtype:attempted-recon; sid:9900403; rev:1;)

The rule excludes the authorized HMI source 192.168.90.107. It generates an alert and does not block traffic. Firewall policy remains responsible for enforcement.

Offline validation against preserved PCAP files produced the following results:

| Validation | Result |
|---|---|
| Suricata syntax validation | PASS |
| Unauthorized-device PCAP replay | PASS – 2 SID 9900403 alerts |
| Authorized HMI PCAP replay | PASS – 0 SID 9900403 alerts across 839 packets |
| Live local.rules verification | PASS – SIDs 9900401, 9900402, and 9900403 present |
| Suricata reload log | PASS – rule reload complete |

The two alerts in the unauthorized PCAP correspond to the original SYN and its automatic retransmission from one connection attempt.

The rule was applied through the IDS interface. No additional live unauthorized connection was generated after deployment; post-deployment detection was validated by offline PCAP replay.

### 8. Deployment Limitations

The Suricata reload log reported 410 successfully loaded rules and 33 failed rules. The reported failures were in the existing Quickdraw rule set and included duplicate signatures, undefined variables, and a PCRE issue.

The new SID 9900403 passed individual syntax validation and generated the expected alerts during offline PCAP replay. The existing Quickdraw rule failures remain a separate technical issue and should be reviewed independently.

The Suricata Unix control socket file existed, but the ruleset-stats command returned Connection refused. Therefore, a live ruleset-statistics query could not be completed.

### 9. Recovery and Lessons Learned

Recovery and cleanup actions:

- The temporary test container was removed after evidence collection.
- The temporary device was no longer attached to the DMZ network.
- Existing project containers were reported healthy during post-cleanup checks.
- No PLC program, register, setpoint, or process logic was intentionally changed.
- No firewall enforcement policy was changed as part of CR-T5-I4-01.
- The IDS improvement was implemented separately under CR-T5-I4-02.

Lessons learned:

- Least-privilege firewall rules successfully prevented the unauthorized TCP connection.
- A firewall drop does not guarantee an IDS alert.
- An initial TCP SYN may not contain enough application-layer information for Modbus-specific signatures.
- IDS rules should cover both connection attempts and application-layer operations where appropriate.
- Authorized-source exclusions should be tested to reduce false positives.
- Offline PCAP replay provides a safe way to validate rule behavior without generating additional OT traffic.
- IDS alert-only rules provide visibility; they do not replace firewall enforcement.
- Existing IDS rule-set errors should be documented and remediated separately.

### 10. Final Assessment

Scenario 4 was completed successfully with an identified IDS monitoring gap and a subsequent approved improvement.

- One unauthorized TCP connection attempt performed: PASS
- No Modbus application payload sent: PASS
- Firewall LOGDROP evidence collected: PASS
- NFLOG evidence collected: PASS
- Initial IDS detection gap documented: PASS
- Temporary test device removed: PASS
- New SID 9900403 syntax validation: PASS
- Unauthorized PCAP detection test: PASS
- Authorized HMI exclusion test: PASS
- Rule deployed and reload completion recorded: PASS
- Incident report and supporting evidence preserved: PASS

Final Scenario Status: COMPLETED.

The firewall successfully blocked the original unauthorized connection attempt. The initial IDS gap was documented and addressed through CR-T5-I4-02. Existing Quickdraw rule failures and the unavailable control-socket statistics query remain documented limitations.
