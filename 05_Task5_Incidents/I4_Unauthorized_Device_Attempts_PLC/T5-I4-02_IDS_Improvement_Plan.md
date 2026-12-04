# CR-T5-I4-02 — Suricata Detection Improvement

**Date:** 2026-12-04  
**Status:** COMPLETED — deployed and offline-validated on 2026-12-04  
**Related exercise:** Task 5, Scenario 4  
**Related change:** CR-T5-I4-01

## 1. Background
During Scenario 4, a temporary unauthorized DMZ test device (192.168.90.150) attempted one TCP connection to the PLC (192.168.95.2) on port 502. The firewall blocked the attempt and recorded it through LOGDROP/NFLOG. Suricata recorded flow information but did not generate a matching alert.

The attempt contained no Modbus application payload. The existing custom Modbus rules therefore did not detect the initial TCP SYN connection attempt.

## 2. Objective
Add a Suricata alert rule to detect TCP SYN attempts from non-HMI sources toward the PLC Modbus TCP service.

## 3. Approved change
Add custom Suricata rule SID 9900403:

alert tcp !192.168.90.107 any -> 192.168.95.2 502 (msg:"CECY412: Unauthorized TCP SYN attempt to PLC from non-HMI source"; flags:S; flow:to_server,stateless; classtype:attempted-recon; sid:9900403; rev:1;)

The rule is alert-only. It does not block traffic or change firewall policy. The existing firewall remains responsible for enforcement.

## 4. Scope and safety
- Monitor TCP SYN traffic directed to 192.168.95.2:502.
- Exclude the authorized HMI source 192.168.90.107.
- Do not send Modbus write commands or modify PLC logic, registers, setpoints, or process values.
- Validate the rule offline against preserved PCAP files before applying it.
- Do not repeat the unauthorized connection attempt merely to generate another alert.

## 5. Validation plan
1. Run Suricata configuration/rule syntax validation using a temporary rule file.
2. Replay the preserved Scenario 4 PCAP offline and verify SID 9900403 alerts on the unauthorized SYN packet(s).
3. Replay the preserved authorized HMI Modbus-write PCAP offline and verify SID 9900403 does not alert for the HMI source.
4. Preserve validation output and resulting alert evidence.
5. Apply the rule only after offline validation succeeds.
6. Verify Suricata remains operational and the existing firewall policy is unchanged.

## 6. Expected result
The unauthorized non-HMI TCP SYN attempt should generate SID 9900403. The authorized HMI source should be excluded. The firewall remains the enforcement control; Suricata provides additional visibility and alerting.

## 7. Rollback
If the rule causes a syntax error or unexpected operational impact, restore the pre-change local.rules backup:
Command_Logs/T5-I4-02_PreChange_local.rules

Use the IDS interface to restore the original rules and apply them, then verify Suricata is operational.

## 8. Evidence
- Pre-change rules backup: Command_Logs/T5-I4-02_PreChange_local.rules
- Unauthorized attempt PCAP: Captures/T5-I4_Unauthorized_Device_to_PLC.pcap
- Authorized HMI PCAP: ../../I1_Unplanned_Modbus_Write/Captures/T5-04A_Retry2_FC16.pcap
- Change log backup: 00_Project_Admin/Change_Log_Pre_T5-I4-02_2026-12-04.csv

## 9. Approval
Project-team approval for CR-T5-I4-02 was confirmed by the project member on 2026-12-04. Implementation remains pending until offline validation succeeds.

## 10. Implementation and validation results

**Implementation:** The IDS interface Save & Apply operation updated the live
`/etc/suricata/rules/local.rules`. SIDs 9900401, 9900402, and 9900403 were
verified in the live file. Suricata logged `rule reload complete` at
2026-12-04 17:55:47. The Suricata process remained running (PID 465).

**Offline positive test:** The preserved unauthorized-device PCAP contained
2 TCP SYN packets from 192.168.90.150:50559 to 192.168.95.2:502.
SID 9900403 generated 2 alerts. These packets represent the original
connection attempt and its automatic SYN retransmission, not two separate
connection attempts.

**Offline authorized-source test:** The preserved HMI PCAP contained
839 packets. No SID 9900403 alert was generated.

**Syntax validation:** Suricata 7.0.10 successfully loaded the proposed rule
with `flow:to_server,stateless`. No syntax error or direction warning was
reported for this rule.

**Deployment caveat:** The reload log reported 410 successfully loaded rules
and 33 failed rules. The failures were reported in the existing
`quickdraw.rules` set, including duplicate signatures, undefined variables,
and a PCRE issue. These were not reported as errors for SID 9900403.
The control socket file existed, but `suricatasc ruleset-stats` returned
Connection refused; therefore a live runtime ruleset-statistics query
could not be completed.

**Safety:** No new unauthorized connection or Modbus write was sent after
offline validation. The new signature is alert-only; the firewall remains
the traffic-enforcement control.

**Deployment evidence:**
- `Command_Logs/CR-T5-I4-02_Validation/Deployment/PostChange_local.rules`
- `Command_Logs/CR-T5-I4-02_Validation/Deployment/Suricata_Reload_Evidence.txt`
- `Command_Logs/CR-T5-I4-02_Validation/Unauthorized_eve.json`
- `Command_Logs/CR-T5-I4-02_Validation/Authorized_HMI_eve.json`
