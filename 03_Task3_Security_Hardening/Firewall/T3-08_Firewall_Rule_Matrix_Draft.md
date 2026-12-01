# T3-08 - Firewall Rule Matrix (Draft)

Project: Desalination Plant's Chemical Treatment Unit
Course: CECY412 - ICS Security
Date: 2026-11-29
Status: DRAFT - NOT APPROVED - NOT IMPLEMENTED

## 1. Evidence

Source:
T3-06_CrossZone_Traffic_Baseline.pcap
T3-07_CrossZone_Traffic_Analysis.txt

Observed cross-zone communication:
- HMI: 192.168.90.107
- PLC: 192.168.95.2
- Protocol: Modbus TCP
- Destination port: TCP/502
- Total captured frames: 225
- Modbus frames: 150
- Observed duration: 48.0884 seconds
- UDP conversations: None observed

## 2. Proposed Firewall Rules

| Priority | Source | Destination | Protocol | Destination Port | Decision |
|---|---|---|---|---|---|
| 1 | Any | Any | Established/Related | Any | ACCEPT |
| 2 | Any | Any | Invalid | Any | DROP |
| 3 | 192.168.90.107 | 192.168.95.2 | TCP | 502 | ACCEPT |
| 4 | Any | Any | Other forwarded new traffic | Any | LOG and DROP |

## 3. Rules to Review and Replace

Current runtime rules:
- General FORWARD ACCEPT rule:
  -A FORWARD -j ACCEPT

- Broad ICS source ACCEPT rule:
  -A FORWARD -s 192.168.95.0/24 -j ACCEPT

These rules are broader than the observed cross-zone requirement.

Proposed action:
Replace broad forwarding permissions with the specific HMI-to-PLC
Modbus TCP permission and stateful return traffic.

## 4. Network Scope Notes

- EWS and PLC are both in the ICS subnet.
- Same-subnet communication does not traverse the Router firewall.
- Router management access is INPUT traffic and requires separate review.
- No other new cross-zone flow was observed in the 60-second capture.
- Absence from this capture does not prove that a flow is unnecessary.

## 5. Availability Requirements

The following must remain functional after implementation:
- HMI live process values.
- HMI-to-PLC Modbus TCP communication.
- PLC process control.
- Router management access for authorized administration.

## 6. Implementation Safeguards

- No rules have been changed.
- Existing Allow-Any rule remains in place.
- No firewall changes are authorized by this draft.
- Each change requires a documented change-log entry and approval.
- Test after every change.
- Roll back immediately if plant availability is affected.

Approval Status: Pending
Implementation Status: Not Started

## 7. T3-09 - EWS to HMI Connectivity Validation

Evidence:
- Source: EWS 192.168.95.5 (ICS)
- Destination: HMI 192.168.90.107 (DMZ)
- Protocol: TCP
- Destination Port: 8080
- TCP connectivity: Succeeded
- HTTP response: 302

Interpretation:
The HMI web service is reachable from EWS through the Router.
HTTP 302 confirms an HTTP response and redirection only.
It does not prove successful authentication or administrative access.

Engineering Requirement:
The Engineering Workstation is used to configure the HMI.
Therefore, a specific EWS-to-HMI management path is included
in the proposed least-privilege design.

## 8. Updated Proposed Forwarding Rules

| Priority | Source | Destination | Protocol | Destination Port | Decision |
|---|---|---|---|---|---|
| 1 | Any | Any | Established/Related | Any | ACCEPT |
| 2 | Any | Any | Invalid | Any | DROP |
| 3 | 192.168.90.107 | 192.168.95.2 | TCP | 502 | ACCEPT |
| 4 | 192.168.95.5 | 192.168.90.107 | TCP | 8080 | ACCEPT |
| 5 | Any | Any | Other forwarded new traffic | Any | LOG and DROP |

Notes:
- The EWS-to-HMI rule is limited to the EWS address and HMI web port.
- Stateful return traffic is covered by the Established/Related rule.
- Both specific allow rules are proposals pending review and approval.
- No firewall rules have been modified.

Approval Status: Pending
Implementation Status: Not Started

## 9. Corrected Firewall Rule Order - T3-19

This section supersedes the earlier proposed rule tables.

| Order | Source | Destination | Protocol / Condition | Action |
|---|---|---|---|---|
| 1 | Any | Any | conntrack INVALID | DROP |
| 2 | Any | Any | conntrack ESTABLISHED,RELATED | ACCEPT |
| 3 | 192.168.90.107 | 192.168.95.2 | NEW TCP destination port 502 | ACCEPT |
| 4 | 192.168.95.5 | 192.168.90.107 | NEW TCP destination port 8080 | ACCEPT |
| 5 | Any | Any | All remaining forwarded traffic | LOGDROP |

### Technical Notes

- INVALID packets are dropped before stateful acceptance.
- Established and related traffic is accepted for legitimate return communication.
- Only new HMI-to-PLC Modbus TCP connections are explicitly allowed.
- Only new EWS-to-HMI web connections are explicitly allowed.
- All remaining forwarded packets are sent to the existing LOGDROP chain.
- The existing IPv4 FORWARD default policy remains DROP.

Status: PROPOSED - PENDING TEAM APPROVAL
Implementation: NOT STARTED

## 10. T3-34 - Verified Firewall UI Implementation

This section supersedes the previous proposed implementation ordering.

The reviewed Firewall UI does not expose a conntrack-state field
for user-defined rules.

Actual rule generation order:
1. ESTABLISHED,RELATED - ACCEPT (application-generated)
2. INVALID - DROP (application-generated)
3. HMI 192.168.90.107 to PLC 192.168.95.2, TCP/502 - ACCEPT
4. EWS 192.168.95.5 to HMI 192.168.90.107, TCP/8080 - ACCEPT
5. Any source to any destination, all protocols - DROP (LOGDROP)
6. Automatic ICS subnet ACCEPT rule.
7. Final LOGDROP rule.

The proposed catch-all DROP must precede the automatic ICS subnet
ACCEPT rule. Unmatched forwarded packets should therefore be logged
and dropped before reaching the automatic ICS allowance.

The two specific ACCEPT rules are restricted by source, destination,
protocol and destination port. They do not have an explicit NEW
conntrack condition in the Firewall UI.

Current NAT port-forward configuration: zero user-defined rules.
Docker NAT and masquerade rules are excluded from this change.

Router interface mapping at T3-33:
- eth0: ICS 192.168.95.200
- eth1: DMZ 192.168.90.200
- eth2: Admin 172.18.0.2

No WireGuard interface or configuration was found inside Router.
Host Tailscale is outside this Router forwarding change.

Apply may briefly interrupt forwarded traffic while the application
rebuilds the FORWARD chain. Monitor plant availability and roll back
if required communication is affected.

Technical implementation revision:
Approved by all three team members on 2026-11-30.

Implementation status: NOT STARTED

## 11. T3-35 - Final Team Technical Approval

All three team members approved the revised implementation
on 2026-11-30.

The application-generated stateful rule order is:
1. ESTABLISHED,RELATED - ACCEPT
2. INVALID - DROP

The approved user-defined order is:
1. HMI to PLC TCP/502 - ACCEPT
2. EWS to HMI TCP/8080 - ACCEPT
3. Any to Any, all protocols - DROP (LOGDROP)

The automatic ICS subnet ACCEPT rule is generated after
the user-defined rules.

Approval status: APPROVED
Implementation status: NOT STARTED
