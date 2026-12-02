# T4-04F - IDS Blind Spots Assessment

Date: 2026-12-02
Project: Desalination Plant Chemical Treatment Unit
Environment: GRFICSv3

## 1. Current IDS Visibility

Router interfaces:
- eth0: 172.18.0.2/16 (Admin)
- eth1: 192.168.95.200/24 (ICS)
- eth2: 192.168.90.200/24 (DMZ)

Suricata capture interface:
- eth2 only

## 2. Identified Blind Spots

### A. ICS East-West Traffic
Direct communication between devices within the ICS subnet may not traverse the router.

Affected systems:
- EWS: 192.168.95.5
- PLC: 192.168.95.2
- Simulation: 192.168.95.45

Suricata is not configured to capture on eth1.

### B. DMZ East-West Traffic
Communication between devices on the same DMZ subnet may bypass the router and therefore may not be visible to the IDS.

### C. Administrative Network
The IDS capture process listens on eth2, not eth0.
Administrative traffic is therefore outside its current capture scope.

### D. ICS Interface Visibility
The router has an ICS interface (eth1), but Suricata currently captures only on eth2.

## 3. Recommended Coverage Improvements

1. Deploy an additional passive IDS sensor on the ICS network.
2. Use network TAP or SPAN monitoring to observe internal OT traffic.
3. Enable host-based security monitoring on critical engineering and control systems.
4. Consider a SIEM such as Wazuh for centralized endpoint and system logs.
5. Review administrative network monitoring separately.

## 4. Firewall Observations

- FORWARD default policy: DROP.
- RELATED,ESTABLISHED traffic is accepted.
- HMI-to-PLC TCP/502 has an explicit allow rule.
- LOGDROP is positioned before a general ICS source allow rule.
- The general ICS source allow rule is unreachable because LOGDROP terminates processing.

No firewall configuration was changed during this assessment.

## 5. Evidence Sources

- T4-04A_IDS_Network_Visibility_Baseline.txt
- T4-04D_Router_Routing_Forwarding.txt
- T4-04E_Router_Firewall_Chain_Analysis.txt

## 6. Conclusion

The current Suricata deployment provides visibility through the DMZ interface only.

It does not provide complete visibility into internal ICS, DMZ east-west, or administrative network communications.

Additional passive sensors and endpoint monitoring are recommended to improve OT security visibility.

No system configuration was modified during this assessment.
