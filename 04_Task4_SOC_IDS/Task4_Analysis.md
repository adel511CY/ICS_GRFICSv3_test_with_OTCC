# Task 4 — SOC for OT/ICS: Analysis and Results

**Course:** CECY412 — ICS Security | **Plant:** GC Desalination Plant, chemical treatment unit (GRFICSv3)
**Written:** 2026-12-06 (analysis of evidence recorded 2026-12-01 to 2026-12-04). All numbers below come from the evidence files named in brackets.

---

## 4.1 Built-in IDS rules that relate to Modbus

The router runs Suricata 7.0.10 on interface `eth2` (DMZ side) [T4-01B, T4-01C]. Three rule groups relate to Modbus [T4-01E, screenshot T4-01_IDS_BuiltIn_Rules.png].

| Rule group | SIDs | What it detects | What it misses |
|---|---|---|---|
| Suricata `modbus-events.rules` | 2250001–2250007, 2250009 (2250008 disabled by GRFICS) | Protocol anomalies: wrong protocol ID, unsolicited response, wrong length, invalid function code, invalid value or exception code, request flood | A well-formed but malicious request. An attacker who sends a valid FC6/FC16 write raises none of these alerts. |
| GRFICS `grfics_modbus.rules` | 9000002–9000004 | A response that does not match the write request or the coil/discrete read request | Register-read mismatches (left out because the parser mis-sizes FC3/FC4 responses). It also misses who sent the request and whether the request was allowed. |
| GRFICS `grfics_cyber_injects.rules` | 9000001 | **Every** Modbus write (`modbus: access write`) to `$MODBUS_SERVER` port 502 | It cannot tell a legitimate HMI write from a malicious one. It fired on normal HMI FC6 setpoint writes [T4-03K, T4-03AA]. If an operator makes many writes, these alerts become noise. |
| Quickdraw (Digital Bond) `quickdraw.rules` | 1111001–1111016 | Diagnostic FC8 sub-functions, device identification, reads/writes from a host that is not `$MODBUS_CLIENT`, oversized frames, exception-code scans | `$MODBUS_CLIENT` and `$MODBUS_SERVER` are both set to `$HOME_NET` (all RFC1918 ranges) [T4-01F]. So no internal host counts as "unauthorized", and SIDs 1111006/1111007 can never fire inside the plant. 17 Quickdraw rules fail to load [T4-01G]. |

**Conclusion:** the built-in rules detect *malformed* Modbus and *any* write. They cannot detect a correctly formed write from the wrong host. They also cannot separate an approved operator write from an unexpected one.

## 4.2 Custom baseline-based rules

The Task 2 baseline gives the starting point [T2-19, Appendix A]. In normal operation, only the HMI (192.168.90.107) talks Modbus to the PLC (192.168.95.2:502). It uses FC1, FC3 and FC4 only (410 requests each in 408.7 s, one poll cycle about every 2 s). No FC6 or FC16 writes appeared in the baseline capture. Two custom rules turn this baseline into detections [T4-02_CECY412_Custom_Modbus.rules]:

```
alert modbus !192.168.90.107 any -> 192.168.95.2 502 (msg:"CECY412: Modbus write to PLC from non-HMI source"; modbus: access write; classtype:bad-unknown; sid:9900401; rev:1;)
alert modbus 192.168.90.107 any -> 192.168.95.2 502 (msg:"CECY412: HMI Modbus Function Code 16 multiple register write"; modbus: function 16; classtype:attempted-admin; sid:9900402; rev:1;)
```

* **SID 9900401** addresses weakness W-04 (PLC Modbus reachable from several assets) [T2-22]. Any write that does not come from the HMI is outside the baseline.
* **SID 9900402** addresses W-03 (unauthenticated Modbus). The HMI normally writes setpoints with FC6. FC16 (multi-register write) is not part of normal HMI behaviour, so FC16 from the HMI indicates a script or a compromised HMI.
* **SID 9900403** was added in Task 5 (CR-T5-I4-02). It alerts on a TCP SYN to PLC port 502 from any host other than the HMI. It closes the gap found in Scenario 4, where a connection attempt carried no Modbus payload.

**Why the built-in rules alone are not enough:** SID 9000001 fires on the HMI's normal writes, so it cannot mark a write as abnormal. Quickdraw's source checks are disabled in practice by the `$HOME_NET` variables. No built-in rule uses the plant's real client/server pair or its normal function codes.

Deployment: rules were entered in the IDS tab's Custom Suricata Rules box. They were written to `/etc/suricata/rules/local.rules` at 01:07 UTC+3 on 2026-12-02 and live-reloaded at 01:38 UTC+3 (409 rules loaded, 33 failed: 16 `http2-events`, 17 `quickdraw`, all pre-existing) [T4-03M, T4-03Q, T4-03U, screenshot T4-03N_Custom_Rules_Saved_Active.png]. Change logged in Appendix B (late entry).

## 4.3 False positives and false negatives

| Test | Traffic | 9900401 | 9900402 | 9000001 (built-in) | Verdict | Evidence |
|---|---|---|---|---|---|---|
| T1 Normal baseline replay (offline) | 1,844 packets HMI↔PLC, FC1/3/4 only | 0 | 0 | — | **No false positive** | T4-02B, screenshot T4-02B |
| T2 Write from non-HMI host (crafted PCAP) | FC6 write 192.168.95.45 → PLC | **1 alert** | 0 | — | **True positive** | T4-02C-D (Test 1) |
| T3 FC16 from HMI (crafted PCAP) | FC16 write HMI → PLC | 0 | **1 alert** | — | **True positive** | T4-02C-D (Test 2) |
| T4 Live normal HMI setpoint change after rules loaded | FC6 to holding register 10, 22:47 UTC on 2026-12-01 | 0 | 0 | **3 alerts** | Custom rules: **no false positive**. Built-in 9000001: alerts on a legitimate write (false positive for "abnormal write") | T4-03AA, screenshot T4-03J |
| T5 Live FC16 write HMI → PLC TEST_INT (Scenario 1) | FC16 to register 1054, 15:41 UTC+3, 2026-12-04 | 0 | **2 alerts** (write + restore) | 2 alerts | **True positive, live** | I1 report, T5-04D |
| T6 Unauthorized DMZ host SYN to PLC:502 (Scenario 4) | 2 SYN packets, no payload | 0 | 0 | 0 | **False negative** for all Modbus rules → fixed by SID 9900403 (offline: 2 alerts on attack PCAP, 0 on 839 authorized packets) | I4 report, CR-T5-I4-02 summary |

**Known false-negative risks of our rules:**

* An attacker who **is** the HMI (or spoofs its IP) and uses FC6 looks exactly like an operator. Rule 9900401 does not fire, and rule 9900402 only covers FC16. Detecting this needs write-rate or value-range checks (e.g. Wazuh correlation on SID 9000001 frequency).
* Writes between hosts on the same subnet (e.g. EWS 192.168.95.5 → PLC 192.168.95.2) never pass through `eth2`, so Suricata never sees them (see 4.4).
* SID 9900401 was proven with a crafted PCAP and SID 9900403 with offline replay. A live run of each was not recorded.

## 4.4 Blind spots

Suricata listens on `eth2` (DMZ) only [T4-04A, T4-04F]. It cannot watch:

1. **ICS east-west traffic** (EWS ↔ PLC ↔ simulation on 192.168.95.0/24). This includes PLC program uploads from the EWS over HTTP 8080 (Scenario 3 was not detected by the IDS).
2. **DMZ east-west traffic** (HMI ↔ other DMZ hosts on 192.168.90.0/24).
3. **The admin/Docker network** 172.18.0.0/16 (`eth0`). It also cannot watch host-published ports (6080, 6081, 8080, 80), which reach containers through Docker NAT. Scenario 2's login arrived from 172.18.0.1.
4. **Host activity**: logins, password changes and PLC program changes are not network signatures.

**How to cover them:** add a second Suricata/Zeek sensor on the ICS segment (or a SPAN/TAP on the ICS switch). Send HMI (Tomcat) and OpenPLC logs to Wazuh with decoders for failed logins and program uploads. Add file-integrity monitoring on `st_files/` and `active_program`. Restrict host-published ports to a management jump host. The optional Wazuh deployment already covers the EWS (agent active, SCA and security events visible) [T4-C1Q3, T4-C1Q6, T4-C1Q8].

## 4.5 Recovery time

| Step | Time (UTC+3, 2026-12-02) | Evidence |
|---|---|---|
| Rollback copy of PLC storage before the test (not counted) | 16:29:04 | T4-05L |
| **Recovery start** — backup file selected for upload | **16:59:48.065** | T4-05R_Recovery_Start_Marker |
| Upload and compilation finished successfully | between start and completion | screenshot T4-05R-03 |
| **Plant running normally** — PLC `running/healthy`, active program 287255.st, runtime process up, HMI HTTP 302 (login redirect), simulation HTTP 200 | **17:07:52.018** | T4-05R_Recovery_Completion_Marker, screenshots T4-05R-04/05/06 |
| Independent check — program SHA256 `6f740158…90f5` matches the Task 3 backup | 17:14:33 | T4-05T, T3-03 |

**Measured recovery time: 483.95 s = 8 min 04 s** (start to plant running normally).

Limitations, reported honestly:

* The `.dbg` debug sidecar file for 287255.st was missing after restore [T4-05T]. A matching sidecar was later present in Scenario 3.
* `persistent.file` was empty, so retained PLC memory values were not restored or tested.
* One restore was timed. This is a lab figure, not a validated production recovery time objective.
* In Scenario 3 the same restore path (select, compile, start the original program) returned the plant to normal [I3 report].

**What this means for the plant:** about 8 minutes of PLC unavailability is the recovery cost of a bad program. During that time the chemical dosing valves are not under automatic control, so a manual operating procedure is needed for that window.
