# Incident Report – Scenario 3
## Unauthorized PLC Program Change

### 1. Incident Information

- Incident ID: I3
- Scenario: Unauthorized PLC Program Change
- Exercise Date: 4 December 2026
- Environment: GRFICSv3 ICS Security Lab
- Target Asset: OpenPLC – 192.168.95.2
- Engineering Workstation: EWS – 192.168.95.5
- HMI: 192.168.90.107
- Change Request: CR-T5-I3-01
- Exercise Status: Completed
- Overall Result: Controlled test compiled; original PLC program restored and operation verified
- Detection Result: Manual program identity and hash verification; no automated program-change alert was captured

The project team pre-approved all four Task 5 scenarios before execution. CR-T5-I3-01 was recorded as the Scenario 3 exercise plan before this test began. The exercise authorization is distinct from an operational authorization for the simulated program revision: the test represented a program change without a corresponding operational change approval.

### 2. Incident Description

The objective was to simulate an unauthorized PLC program revision and verify the use of the PLC backup and Change Log for recovery.

To minimize operational risk, the test did not alter control logic, I/O assignments, setpoints, or process values. A separate copy of the original source program was prepared with one comment appended at the end:

`(* CR-T5-I3-01 TEST MARKER - COMMENT ONLY; NO CONTROL LOGIC MODIFIED *)`

The original source was preserved byte-for-byte as the prefix of the test file. The test copy was uploaded through the normal EWS/OpenPLC interface.

OpenPLC assigned the uploaded file the name `917659.st`. Its SHA256 was:

`780258e784b8a3bdf7258a7f6c3022f8fce58d1ea05d7e6cc1ada9b712cd72af`

The matching Debug sidecar was placed at `917659.st.dbg` before compilation. Its SHA256 matched the previously verified backup Debug file:

`743ce2b06cb81a470b99186ebb820f301579bd4542b47abf96bbf071531cd3a1`

### 3. Timeline of Events

All host-side timestamps below use local time UTC+3. The EWS desktop clock differed from the Rocky Linux host clock, so screenshot clock times are not used as authoritative host timestamps.

| Local Time (UTC+3) | Event | Result |
|---|---|---|
| 17:19:31 | Pre-attempt system and PLC baseline recorded | Core containers and web interfaces healthy; original active program identified as `287255.st` |
| 18:22:42 | Read-only Modbus FC4 baseline test | All six configured simulated Modbus devices responded to input-register reads; no write command sent |
| Before 18:57:30 | Comment-only test copy uploaded and compiled | OpenPLC displayed `Compilation finished successfully!` |
| 18:57:30 | Test compilation result and runtime state recorded | `active_program` showed `917659.st`; test-file hash matched the validated copy; runtime process was not running after compilation |
| After test compilation | Original program `x` / `287255.st` selected and launched for compilation | Original program compilation succeeded |
| Before 19:04:47 | Original PLC program started | OpenPLC dashboard displayed Running |
| 19:04:47 | Post-restore health verification recorded | Active program and original hash verified; core containers healthy; HMI and Simulation returned HTTP 200 |
| After restoration | HMI page refreshed and inspected | HMI showed RUNNING and Manual Mode OFF with live process readings |

### 4. Detection and Verification

The program revision was identified through manual verification of the OpenPLC program identity and active-program record.

Evidence of the test revision:
- OpenPLC uploaded the test file as `917659.st`.
- The compilation page displayed `Compilation finished successfully!`.
- The compilation result record showed `/docker_persistent/active_program` as `917659.st`.
- The test source hash matched the independently validated comment-only copy.

The exercise did not capture a dedicated IDS or Wazuh alert for a PLC program-change event. Therefore, automated detection is recorded as NOT OBSERVED / NOT VERIFIED. The exercise demonstrated manual identification through the OpenPLC program record and file-hash comparison, not confirmed automated alerting.

### 5. Evidence Collected

The following evidence was preserved in the Scenario 3 directory:

1. `Command_Logs/T5-I3_PreAttempt_Baseline.txt` – Pre-execution system and PLC baseline.
2. `Command_Logs/T5-I3_PreAttempt_Modbus_Read_Test.txt` – Read-only checks of the six configured Modbus devices.
3. `PLC_Backup/T5-I3_PreChange_Active_287255.st` – Pre-change active PLC source backup.
4. `PLC_Backup/T5-I3_PreChange_Backup_Manifest.txt` – Backup identity and hash information.
5. `PLC_Backup/T5-I3_PreChange_PLC_Persistent/` – Pre-change persistent-state backup.
6. `PLC_Backup/T5-I3_Restore_326339.st.dbg` – Verified matching Debug sidecar used for recovery.
7. `Test_Program/T5-I3_Test_CommentOnly_EndMarker.st` – Comment-only test copy.
8. `Command_Logs/T5-I3_Test_Copy_EndMarker_Validation.txt` – Source/test hashes and validation that the original source was preserved as the file prefix.
9. `Command_Logs/T5-I3_Compilation_Result.txt` – Test compilation result, active program identity, and runtime process inspection.
10. `Command_Logs/T5-I3_PostRestore_Health_Verification.txt` – Post-recovery program hash, container state, and HTTP checks.
11. `Screenshots/T5-I3_PreChange_HMI_Operational.png` – HMI state before the exercise.

11. `Screenshots/T5-I3_PostRestore_HMI_Operational.png` – Post-restoration HMI screenshot showing RUNNING and Manual Mode OFF. PNG dimensions: 2861 x 1610. SHA256: 0da2dd8ddafec3ce30ec96f7fccf742287d3471f02d814de273e79283833aa1f.

### 6. Containment Actions

- The test was limited to a separate source copy with one appended comment.
- The original source and persistent-state backup were preserved before the test.
- No control logic, I/O assignments, setpoints, or process values were intentionally modified.
- No Modbus write was sent as part of this scenario.
- No firewall, routing, or network configuration was changed.
- The test was not treated as an actual external attacker activity; it was a controlled lab simulation.

The OpenPLC compilation workflow stopped the runtime during compilation. The PLC was not considered operational until the original program was compiled and started again.

### 7. Recovery Actions

Recovery used the previously verified original program and Debug sidecar.

1. Verified that `/workdir/webserver/st_files/287255.st` had the original SHA256:
   `6f740158220d900cdc6168274822f7816357625bcbaaa69e482c5f6d55cd90f5`
2. Placed the matching Debug sidecar at `287255.st.dbg`.
3. Selected the original OpenPLC program entry `x`, file `287255.st`.
4. Launched compilation of the original program.
5. Confirmed `Compilation finished successfully!`.
6. Started the PLC from the OpenPLC dashboard.
7. Verified `/docker_persistent/active_program` returned `287255.st`.
8. Verified the original source hash remained unchanged.
9. Verified the PLC, HMI, Simulation, Router, and EWS containers were healthy.
10. Verified the HMI login endpoint and Simulation endpoint both returned HTTP 200.

The refreshed HMI displayed:
- Process state: RUNNING
- Manual Mode: OFF
- Pressure: 2695.9 kPa
- Tank Level: 43.9%
- Feed 1: 642.2 kMol/h
- Feed 2: 0.0 kMol/h
- Product: 173.9 kMol/h
- Purge: 122.5 kMol/h

These are observed post-restoration readings. Dynamic process readings are not expected to remain numerically fixed throughout the simulation.

Recovery Result: PASS.

### 8. Root Cause and Analysis

This was a controlled simulation of a PLC program revision without an operational change approval. The uploaded test copy differed from the baseline only by an appended comment, so the exercise did not intentionally alter process-control behavior.

The exercise showed that:
- A separately uploaded program can be compiled and become the active program entry.
- A pre-change source backup and matching Debug sidecar support restoration.
- The compile workflow temporarily stops the PLC runtime, so recovery must include recompilation and an explicit PLC start.
- Comparing the active program identifier and source hash against the approved baseline provides a practical manual verification method.

No dedicated automated PLC program-change IDS/Wazuh alert was captured. The ability of automated monitoring to detect and alert on this type of revision remains unverified and is a monitoring improvement item.

The pre-execution manifest also recorded the persistent file as empty (0 bytes). The runtime log later displayed `Persistent Storage is empty`; this is consistent with the pre-execution state and is not evidence that non-empty persistent data was lost during this exercise.

### 9. Lessons Learned

- Preserve a known-good PLC source, Debug sidecar, and persistent-state backup before a program-change test.
- Compare the active program identifier and SHA256 against the approved baseline.
- Maintain separation between exercise approval and operational authorization for PLC changes.
- Restrict program uploads and compilation to approved engineering workflows.
- Treat successful compilation as different from successful runtime recovery.
- Verify PLC runtime, HMI, simulation, and process readings after recovery.
- Consider implementing automated PLC program-integrity monitoring and alerts.
- Preserve screenshots and command output with timestamps and hashes.
- Avoid claiming automated detection unless an actual alert record is collected.

### 10. Final Assessment

- Team pre-approval for Task 5 scenarios: PASS
- Scenario 3 plan recorded before execution: PASS
- Pre-change PLC source backup preserved: PASS
- Pre-change persistent-state backup preserved: PASS
- Comment-only test copy validated: PASS
- Test copy uploaded through EWS/OpenPLC: PASS
- Test compilation successful: PASS
- Program identity change manually verified: PASS
- Dedicated automated IDS/Wazuh program-change alert: NOT OBSERVED / NOT VERIFIED
- Original program recompiled successfully: PASS
- Original program active identifier and hash restored: PASS
- PLC runtime returned to Running: PASS
- HMI endpoint returned HTTP 200: PASS
- Simulation endpoint returned HTTP 200: PASS
- HMI displayed RUNNING with Manual Mode OFF: PASS
- Post-restoration HMI screenshot copied into evidence folder and SHA256 verified: PASS

Final Scenario Status: COMPLETED WITH MANUAL VERIFICATION; AUTOMATED ALERTING NOT VERIFIED.
