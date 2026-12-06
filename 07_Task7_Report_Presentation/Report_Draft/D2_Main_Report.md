# Executive Summary

**To:** Plant Management, GC Desalination Plant | **From:** Security Operations Team (CECY412) | **Date:** 6 December 2026

**What we were asked to fix.** An audit of the chemical treatment unit found three problems. First, the firewall let any office PC reach the PLC that controls the dosing valves and tanks. Second, nobody watched for security events. Third, the PLC, HMI, firewall and engineering workstation still used factory passwords that anyone can find on the Internet. Any one of these could let an attacker change chemical dosing, stop the unit, or make the water unsafe.

**What we did (Tasks 1–5, 25 Nov – 4 Dec 2026).**

* **Closed the open door.** The firewall now blocks everything by default. It allows only the two connections the plant needs: HMI to PLC (Modbus) and engineering workstation to HMI. A third connection was later added for the monitoring agent. Blocked attempts are logged. We tested this from allowed and from blocked devices.
* **Removed factory passwords** on all four systems. We changed the PLC password again on 6 Dec after the old one was found in our own public project files.
* **Started monitoring.** The network intrusion detection system now has plant-specific rules. These rules alert when anyone other than the HMI writes to the PLC, or when an unusual multi-register write occurs. A central log system (Wazuh) collects logs from the engineering workstation.
* **Proved we can recover.** We restored the PLC program from backup. The plant was running normally again after **8 minutes 4 seconds**.
* **Ran four incident drills.** The drills were an unplanned write, an old-password login, an unapproved PLC program change and an unknown laptop.

**Results.** The firewall blocked the unknown laptop. The old password was rejected. The PLC was restored twice without harm to the process. The IDS caught the unplanned write within the same second. Two drills exposed real gaps. The PLC program change was found only by a manual check, and the failed login produced no alert. We have documented both gaps rather than hide them.

**Compliance.** We assessed the plant against 18 controls of the NCA OTCC-1:2022 at **Level 1 (High)**. No level was assigned to the team, so we adopted Level 1 as a scenario-based assumption, because the plant supplies a city's drinking water. This is the team's choice, not an official classification. Result: **15 partially implemented, 3 not implemented, 0 fully implemented.** The main reason is that controls work for the network boundary and the PLC, but not yet for every asset, every time.

**What we recommend next (in priority order).**

1. Add monitoring inside the control network, so PLC program changes and logins raise alerts (about 1 extra sensor plus log rules).
2. Keep offline backups of every plant device, and test a restore every quarter.
3. Make every change follow a written approval *before* it is made.
4. Write a night-shift incident playbook and run drills every quarter.
5. Repeat the vulnerability assessment every 3 months, as Level 1 requires.

**Risk if nothing more is done:** an attacker inside the control network could still change the PLC program without an alarm. Each recovery stops automatic chemical control for about 8 minutes.

# 1. Introduction and Scope

This report covers the security work on the chemical treatment unit of GC Desalination Plant, simulated with GRFICSv3. The lab ran as Docker containers on one VirtualBox VM (12 GiB RAM). The brief asked for Ubuntu 24.04. The team used **Rocky Linux 10.3** (deviation DEV-T1-01, instructor confirmation pending). Docker and every GRFICS container were verified healthy on this host (Appendix D.1).

| Role (team lead for…) | Member | Main evidence |
|---|---|---|
| Network Security Engineer — segmentation, firewall, PLC/HMI hardening (team leader) | Adel Awad Al-Maqati | Tasks 1–4, Change Log B-01–B-14 |
| SOC Analyst — monitoring, IDS rules, incident detection | Mohammed Al-Hassan Al-Farraj | Task 5 drills, SID 9900403, Change Log B-15–B-19 |
| Incident and Compliance Lead — OTCC gap assessment, approvals | Ahmed Abdulmutalib Al-Nakhli | Task 6 (Appendix C), approver on all change requests |

The weekly split of work, with hours and evidence, is in Appendix E. The work log was written from the repository history on 6 Dec, so every entry is marked as a late entry.

# 2. The Plant Before Our Changes

The plant has two process networks behind one router/firewall: the **ICS network** (192.168.95.0/24) and the **DMZ** (192.168.90.0/24) (Appendix A).

| Device | Address | Purdue level | Role |
|---|---|---|---|
| PLC (OpenPLC) | 192.168.95.2 | 1 | Controls valves and tank levels (Modbus TCP 502, web 8080) |
| Simulation + 6 virtual field devices | 192.168.95.45, .10–.15 | 0/1 | The physical process |
| Engineering workstation (EWS) | 192.168.95.5 | 2 | Programs the PLC; VNC 5900/6080 |
| HMI (ScadaLTS) | 192.168.90.107 | 2 | Operator screens; web 8080 — **placed in the DMZ**, not in the control zone |
| Router / firewall + IDS | .95.200 / .90.200 | 3.5 | Boundary between the zones |

**Normal traffic (baseline).** In a 408-second capture, only the HMI talked to the PLC. It used one TCP session and read values with function codes 1, 3 and 4 (410 requests each, one poll cycle about every 2 seconds). There were **no writes** (FC6 or FC16) in the baseline. Modbus carries no password and no encryption. Anyone who can see the traffic can read the process values, and anyone who can reach port 502 can write to the PLC (Appendix A.2).

**Weak points found (Appendix A.3).**

| ID | Weak point | Risk for the plant | Rank |
|---|---|---|---|
| W-02A/B/C | Factory passwords accepted on HMI, PLC and firewall | Anyone can log in, change setpoints, upload a PLC program or open the firewall | High |
| W-02D | Firewall rule "TEMP – allow all traffic … DO NOT LEAVE IN PRODUCTION" | Flat network: any device can reach the PLC | High |
| W-03 | Modbus unencrypted and unauthenticated | Process values can be read; forged writes look normal | Medium |
| W-04 | PLC port 502 reachable from several hosts | A compromised workstation can command the PLC | Medium |
| W-05 / W-06 | Web and remote-desktop management over plain HTTP/VNC | Passwords can be sniffed | Medium |
| — | No security monitoring of events | Attacks go unnoticed | High |

**What these weak points mean for the plant (safety, downtime, cost).**

| Risk | Safety | Downtime | Cost |
|---|---|---|---|
| Attacker changes setpoints or PLC program (W-02, W-02D, W-04) | Wrong chemical dosing (e.g. chlorine) could make the city's drinking water unsafe | Unit stopped until the program is restored; measured PLC recovery is about 8 min, plus investigation | Water-quality testing, possible supply interruption to the city, regulator (NCA) findings |
| Forged Modbus writes or reads (W-03) | Valves or tank levels driven outside safe limits | Operators must switch to manual control | Overtime and lost production |
| No monitoring | An attack can run unnoticed until there is physical harm | Longer outage, because nobody knows what changed | Larger incident cost and reputation damage |

# 3. Security Controls Implemented and Why

Every change was first recorded in the Change Log (Appendix B). The firewall change used a written change request (CR-T3-18) approved by all three members. A rollback plan was in place before any change: a VM snapshot, a PLC program backup with SHA256 hash, and firewall rule backups (Appendix D.8).

| # | Control | Why | Evidence |
|---|---|---|---|
| C1 | **Least-privilege firewall, default deny.** Allow-all removed. Allowed: HMI→PLC TCP 502, EWS→HMI TCP 8080, later EWS→Wazuh TCP 1514/1515. Everything else goes to LOGDROP (logged, dropped). | Zones and conduits (IEC 62443): only the flows in the Modbus baseline cross the boundary | B-06, B-14; D.2 |
| C2 | **Factory passwords changed** on HMI, PLC, firewall and EWS; new values never written down. PLC changed again on 6 Dec. | Attackers try default passwords first | B-07–B-10, B-20; D.3 |
| C3 | **PLC service review.** S7, DNP3 and EtherNet/IP were *verified already disabled*. Only Modbus (needed by the HMI) and the web page stay on. | Smaller attack surface; we did not switch anything off, because nothing extra was running | D.4 |
| C4 | **Custom IDS rules** 9900401 (write from non-HMI host), 9900402 (FC16 from HMI), 9900403 (any non-HMI connection attempt to PLC:502) | Built-in rules alert on *every* write and cannot tell the HMI from an attacker | B-11, B-19; D.6 |
| C5 | **Central logging (Wazuh, optional challenge).** EWS agent enrolled; firewall opened only for the agent ports. | The IDS cannot see host events such as logins and file changes | B-13, B-14; D.9 |
| C6 | **Backup and tested restore** of the PLC program: 8 min 04 s | The plant must recover from a bad program | B-12; D.8 |

**Safety first.** After every change we checked that the PLC was running, the HMI showed live values and the simulation responded (D.5). No change stopped the process. A rule left over in the firewall (an ICS-wide allow placed *after* LOGDROP) has no effect, but it should be removed through an approved change (recommendation R5).

# 4. Before-and-After Evidence

| Control | Before | After | Test result |
|---|---|---|---|
| Firewall | One rule: allow 0.0.0.0/0 → 0.0.0.0/0 (screenshot T2-21-A) | Default DROP + 2 allowed flows + LOGDROP (T3-40) | HMI→PLC 502: **connected**. EWS→HMI 8080: **connected**. HMI→PLC other port, EWS→HMI other port, simulation→HMI: **timed out**, LOGDROP counter 0→4→8→13 packets (T3-43–T3-46B) |
| Passwords | Default logins accepted on HMI, PLC, firewall (T2-20-A/B/C) | Changed (T3-47, T3-48, T3-49, T3-51) | Old HMI password rejected: "Bad credentials", HTTP 302 (Scenario 2) |
| PLC services | Ports 102, 20000, 44818 closed; 502 and 8080 open (T2-12) | Same: confirmed disabled in settings (T3-60, T3-60A) | No change needed |
| IDS | Only generic rules; SID 9000001 fired on normal HMI writes | Custom rules active in local.rules (T4-03N) | 0 false alerts on 1,844 normal packets; detected the non-HMI write and FC16 write; live alert in Scenario 1 (D.6) |
| Recovery | No tested restore | PLC restored from backup | 8 min 04 s; program hash matches the backup (T4-05R, T4-05T) |

The screenshots and packet captures below are the key before-and-after evidence. Appendix D has the full set.

![BEFORE — the firewall's only rule allowed all traffic (W-02D)](02_Task2_Asset_Discovery/Screenshots/T2-21-A_Firewall_Rules_Baseline.png)
![AFTER — least-privilege rules with default deny and LOGDROP](03_Task3_Security_Hardening/Screenshots/T3-40_PostHardening_Firewall_Rules.png)
![Packet capture T2-18_HMI_PLC_Modbus.pcap in Wireshark: Modbus values readable in clear text (baseline for the IDS rules)](02_Task2_Asset_Discovery/Screenshots/T2-19-A_Modbus_Packet_Overview.png)
![Custom IDS rules detect the non-HMI write and the FC16 write (test PCAPs T4-02C1/T4-02C2)](04_Task4_SOC_IDS/Screenshots/T4-02C-D_Custom_Rule_Attack_Detection.png)

Packet captures kept as evidence: `T2-18_HMI_PLC_Modbus.pcap` (normal baseline), `T3-06_CrossZone_Traffic_Baseline.pcap` (before firewall change), `T5-04A_Retry2_FC16.pcap` (Scenario 1 write), and `T5-I4_Unauthorized_Device_to_PLC.pcap` (Scenario 4: two SYN packets dropped).

The full Task 4 analysis is in Appendix D.6. It covers which built-in rules relate to Modbus, why custom rules were needed, false positives and false negatives, blind spots, and recovery time. In short, the IDS only listens on the DMZ side of the router. It cannot see traffic inside the ICS network (for example a PLC program upload from the EWS), traffic inside the DMZ, or the admin network.

# 5. Incident Findings (summary of D1)

The four drills ran on 4 Dec 2026, one at a time, with a rollback ready. Full reports are in Part 2 (D1).

| # | Scenario | Detected? | Contained / recovered | Lesson |
|---|---|---|---|---|
| 1 | Unplanned Modbus FC16 write HMI→PLC (test register only) | **Yes**, same second, SIDs 9900402 and 9000001 | Original value restored after 56 s | Custom rule works live. The IDS alerts but does not block. |
| 2 | Login to HMI with the old factory password | Prevented (rejected), but **no SIEM alert** | Nothing to recover | Login failures are logged by the HMI but not alerted on; the cause is unconfirmed |
| 3 | PLC program changed without approval (comment-only change) | **Not automatically**; found by manual hash check | Original program restored and verified by hash | Need file-integrity monitoring of the PLC program |
| 4 | Unknown device in the DMZ tries to reach PLC:502 | Blocked and logged by the firewall; **IDS silent** (no Modbus payload) | Test device removed | New rule SID 9900403 added and tested offline (2 alerts on attack, 0 on 839 normal packets) |

**Approval note (applies to Scenario 2).** The team states that all four drills were approved together before Scenario 1. The only written pre-drill approval on file is for Scenario 1. The written Scenario 2 entry was made after the drill and is marked late (B-16). We use the same wording in Appendices B and C.

# 6. OTCC Compliance (summary of Appendix C)

We selected 18 controls in 9 subdomains. Eight subdomains are from Cybersecurity Defense: 2-1, 2-2, 2-3, 2-4, 2-8, 2-9, 2-11 and 2-12. The ninth is 1-5 Change Management. All 18 were assessed at **Level 1**.

| Status at L1 | Count | Controls |
|---|---|---|
| Implemented | 0 | — |
| Partially Implemented | 15 | 1-5-3-1, 2-1-1-1, 2-2-1-3, 2-3-1-4, 2-4-1-1, 2-4-1-6, 2-8-1-1, 2-8-1-2, 2-9-1-1, 2-9-1-3, 2-11-1-1, 2-11-1-7, 2-12-1-2, 2-12-1-3, 2-12-1-7 |
| Not Implemented | 3 | 1-5-3-5 (automatic change detection), 2-11-1-5 (alert on PLC program upload/download), 2-11-1-8 (alert when a new device joins) |

The pattern is consistent. Boundary protection, passwords and PLC recovery are working and evidenced. Coverage of *all* assets, recurring schedules and automatic detection inside the control network are missing.

# 7. Recommendations

| Priority | Action | OTCC | Effort / cost | Benefit |
|---|---|---|---|---|
| 1 – High | Second IDS sensor (or switch SPAN/TAP) inside the ICS network; send HMI and OpenPLC logs to Wazuh with alerts for failed logins and program uploads; file-integrity monitoring on the PLC program | 1-5-3-5, 2-11-1-5, 2-11-1-7 | Low: open-source tools already in the lab | Turns Scenarios 2 and 3 from "missed" to "detected" |
| 2 – High | Backup matrix for every device (HMI, EWS, router, PLC), one offline copy, quarterly timed restore | 2-8-1-1, 2-8-1-2 | Low | Keeps recovery near or below the measured 8 min |
| 3 – High | Written approval before every change; retrospective sign-off of the 8 late Change Log entries | 1-5-3-1 | Process only | Audit-ready change control |
| 4 – High | Remove old password files from the public repository history, or make the repository private | 2-2-1-3 | Team decision needed | Removes a real credential exposure |
| 5 – Medium | Remove the unreachable ICS allow rule placed after LOGDROP through a new approved change request (no lab change made yet); review host-published admin ports; alert when a new device joins | 2-4-1-6, 2-11-1-8 | Low | Cleaner boundary, rogue-device alerting |
| 6 – Medium | Night-shift incident playbook (when it is safe to isolate the PLC) and quarterly drills | 2-12-1-2/3/7 | Process only | Faster, safer response |
| 7 – Medium | Vulnerability assessment every 3 months with a written safe-scanning procedure | 2-9-1-1, 2-9-1-3 | Process only | Meets the L1 interval |

# 8. References and Tools

1. National Cybersecurity Authority, *Operational Technology Cybersecurity Controls (OTCC-1:2022)*. https://cdn.nca.gov.sa/ar/otcc_en.pdf
2. CECY412 ICS Security Lab Project brief (2026).
3. Fortiphyd, GRFICSv3, https://github.com/Fortiphyd/GRFICSv3 ; Suricata 7.0.10; Wazuh 4.14; OpenPLC; ScadaLTS.
4. Team repository: github.com/adel511CY/ICS_GRFICSv3_test_with_OTCC (all evidence files named in this report).
5. AI assistance: ChatGPT (organizing evidence, Appendix C draft); Claude, Anthropic (Change/Work Log reconstruction, Task 4 analysis, report assembly, 6 Dec 2026). All configurations were made by the team.
