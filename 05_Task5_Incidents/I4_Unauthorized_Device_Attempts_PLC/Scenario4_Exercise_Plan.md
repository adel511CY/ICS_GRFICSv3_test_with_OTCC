# Scenario 4 – Unauthorized Device Attempts PLC

## 1. Exercise Information

- Change Request: CR-T5-I4-01
- Date and plan timestamp: 2026-12-04T19:38:26+03:00
- Scenario: A device that should not be on the plant network attempts to reach the PLC.
- Target: PLC – 192.168.95.2
- Protocol/port: TCP/502 (Modbus TCP)
- Control objectives: Firewall rules and Suricata IDS.
- Exercise operator: محمد الحسن الفرج
- Approval: The project team pre-approved all four Task 5 scenarios before execution. Approved by عادل عوض المقاطي، محمد الحسن الفرج، وأحمد عبدالمطلوب النخلى.

## 2. Objective

Verify that the least-privilege firewall blocks a device in the DMZ that is not authorized to communicate with the PLC, and determine whether the IDS produces an alert for the blocked connection attempt.

## 3. Pre-Execution Baseline

- DMZ: 192.168.90.0/24
- ICS: 192.168.95.0/24
- HMI: 192.168.90.107
- PLC: 192.168.95.2
- Router DMZ interface: 192.168.90.200 (eth2)
- Router ICS interface: 192.168.95.200 (eth1)
- Firewall FORWARD policy: DROP.
- Explicit TCP/502 allow rule: source 192.168.90.107 to destination 192.168.95.2.
- Unmatched traffic reaches LOGDROP before the later ICS-source allow rule.
- LOGDROP sends NFLOG group 1 events to `/var/log/ulog/netfilter_log.json`.
- Suricata is running on router interface eth2.
- Existing relevant Suricata rules include local SID 9900401 and Quickdraw SIDs 1111006/1111007.

## 4. Planned Safe Test

1. Verify that candidate DMZ address 192.168.90.150 is not allocated or in use.
2. Create one temporary test container on the DMZ network with that address, using the existing local workstation image and a minimal command only.
3. Preserve firewall counters and relevant NFLOG/Suricata log baselines before the attempt.
4. Make exactly one TCP connection attempt from 192.168.90.150 to 192.168.95.2:502, with a short timeout.
5. Do not send a Modbus application request, read/write request, function code, setpoint, coil, or register operation.
6. Preserve the connection result, firewall counters, NFLOG record, Suricata events, and timestamps before cleanup.
7. Remove the temporary container and verify that it is no longer attached to the DMZ network.
8. Verify PLC, HMI, simulation, and existing firewall rules remain healthy and unchanged.

## 5. Expected Results and Detection Limitations

- Expected firewall result: the non-HMI DMZ source does not match the explicit allow rule and is dropped by LOGDROP.
- Expected firewall evidence: a counter increase and, if NFLOG records the packet, a new entry in `netfilter_log.json`.
- IDS result: to be measured, not assumed. The existing local rule 9900401 detects non-HMI Modbus writes; Quickdraw SIDs 1111006/1111007 look for established Modbus read/write requests. A blocked initial TCP SYN contains no Modbus request, so an IDS alert is not guaranteed.
- Any missing IDS alert will be reported honestly as a monitoring gap for this connection-attempt pattern.

## 6. Safety and Rollback

- No firewall or Suricata configuration changes are part of this test.
- No production device will be added to the ICS network.
- No PLC/HMI/simulation container will be stopped or restarted.
- Only one TCP connection attempt is allowed.
- Stop immediately if any process alarm, abnormal HMI reading, or unexpected connectivity issue appears.
- Rollback consists of removing the temporary test container and confirming the DMZ network returns to its pre-test membership.

## 7. Evidence to Preserve

- Pre-test network and firewall state.
- Pre-test NFLOG and Suricata log positions/sizes.
- Temporary device identity and IP address.
- Exact test timestamp and TCP result.
- Post-test firewall counters.
- New NFLOG record, if present.
- Suricata event/alert, if present.
- Post-cleanup network membership and plant health.
- Screenshots where useful.

## 8. Execution Status

COMPLETED — executed on 2026-12-04 under CR-T5-I4-01.

One TCP connection call was made from the temporary DMZ test device. The firewall blocked both observed SYN packets. The initial Suricata run did not alert; the monitoring gap was subsequently addressed under CR-T5-I4-02. Evidence and final results are documented in Incident_Report_Scenario4.md.
