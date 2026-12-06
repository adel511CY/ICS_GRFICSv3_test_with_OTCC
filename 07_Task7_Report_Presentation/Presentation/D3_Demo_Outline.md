# D3 — Live Demonstration Plan (10 minutes + Q&A)

Audience: plant management. Every member presents the part they led. Rehearse once with a timer before 10 Dec. Keep the backup screenshots (listed below) open in a second window in case the live lab misbehaves.

**Before the demo (T-30 min):** start the VM, run `docker compose ps` (all Up/healthy), open the HMI, PLC, firewall/IDS and simulation tabs, and log in with the *current* passwords (do not show them on screen). Check that the HMI shows live values.

| Time | Presenter | What to show live | Message for management | Backup screenshot |
|---|---|---|---|---|
| 0:00–1:00 | Adel (team leader) | Plant simulation and HMI running | "This is the chemical treatment unit. Before our work, any office PC could reach the PLC." | T1-25, T1-26 |
| 1:00–3:30 | Adel — Network Security Engineer | Firewall tab: default deny + 2 plant flows + Wazuh ports. Live test from EWS: `nc -zv 192.168.90.107 8080` (allowed) and an unapproved port (times out). LOGDROP counter rises. | "Only the traffic the plant needs can cross. Everything else is blocked and logged." | T2-21-A (before), T3-40, T3-44, T3-46B |
| 3:30–4:30 | Adel | PLC Settings page (only Modbus on); HMI login page; Change Log row B-07–B-10, B-20 | "Factory passwords are gone. We never write new passwords down." | T3-60, T3-47–T3-49 |
| 4:30–7:00 | Mohammed — SOC Analyst | IDS tab: custom rules 9900401/02/03. Change a setpoint on the HMI: only built-in SID 9000001 fires and our rules stay quiet (no false alarm). Show Scenario 1 alert in eve.json / fast.log. Wazuh dashboard: EWS agent active. | "We can tell the operator's normal action from an unusual write. Here are the blind spots we still have." | T4-03N, T4-03J, T4-C1Q6-01, T4-C1Q8-01 |
| 7:00–8:00 | Mohammed | Incident summary table (report section 5): 2 detected/prevented, 2 gaps | "Two drills showed real gaps. We fixed one (SID 9900403) and planned the other." | Report §5 |
| 8:00–9:30 | Ahmed — Incident and Compliance Lead | OTCC table at Level 1: 15 partial, 3 not implemented; 8 min 04 s PLC recovery; top 3 recommendations | "Level 1, because the plant supplies a city's drinking water. Here is where we fall short and the plan to fix it." | Appendix C summary, T4-05R-04/06 |
| 9:30–10:00 | Ahmed | Close: what management should approve next (ICS sensor, offline backups, change approval) | Cost is low; it removes the risk of an undetected PLC change. | Exec summary |

**Do not do live:** PLC program upload/restore (takes ~8 min) and any Modbus write outside the HMI. Show the screenshots instead.

**Q&A preparation — each member must be able to explain:**

* Why HMI→PLC TCP 502 and EWS→HMI TCP 8080 are the only allowed flows, and what LOGDROP does. Also why the rule after LOGDROP has no effect.
* What each custom Suricata rule matches, and why SID 9000001 alone is not enough.
* Why the IDS cannot see ICS east-west traffic (it listens on eth2 only).
* How the recovery time of 8 min 04 s was measured (T4-05R markers).
* Why Level 1, and why 1-5-3-5, 2-11-1-5 and 2-11-1-8 are Not Implemented.
* Why the Change Log has late entries and what we changed in our process.
* The Rocky Linux deviation from the Ubuntu instruction.
