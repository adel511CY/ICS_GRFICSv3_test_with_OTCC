# T3-18 - Firewall Security Change Request

Project: Desalination Plant's Chemical Treatment Unit
Course: CECY412 - ICS Security
Date: 2026-11-29

## 1. Change Information

Change ID: CR-T3-18
Component: GRFICSv3 Router / Firewall
Change Type: Security Hardening
Affected Table: IPv4 iptables FILTER / FORWARD
Status: DRAFT - PENDING TEAM APPROVAL

## 2. Reason for Change

The runtime firewall inspection identified a broad forwarding rule:

-A FORWARD -j ACCEPT

This rule accepts all forwarded traffic before the later
source-specific and LOGDROP rules can take effect.

The current configuration therefore does not enforce the
intended least-privilege forwarding policy.

## 3. Evidence Supporting the Change

T3-04:
Runtime iptables inspection confirmed the broad ACCEPT rule.

T3-05:
An established Modbus TCP connection was observed:
HMI 192.168.90.107 -> PLC 192.168.95.2:502.

T3-06 and T3-07:
A 60-second cross-zone packet capture identified:
- HMI 192.168.90.107
- PLC 192.168.95.2
- TCP destination port 502
- 225 total frames
- 150 Modbus frames
- No UDP conversations observed.

T3-09:
EWS 192.168.95.5 successfully connected to HMI
192.168.90.107 on TCP/8080.
HTTP response: 302.

## 4. Proposed Security Policy

The proposed IPv4 forwarding policy is:

| Priority | Source | Destination | Protocol / Condition | Decision |
|---|---|---|---|---|
| 2 | Any | Any | ESTABLISHED, RELATED | ACCEPT |
| 1 | Any | Any | INVALID | DROP |
| 3 | 192.168.90.107 | 192.168.95.2 | TCP/502; ctstate NEW | ACCEPT |
| 4 | 192.168.95.5 | 192.168.90.107 | TCP/8080; ctstate NEW | ACCEPT |
| 5 | Any | Any | Other forwarded traffic | LOG and DROP |

The broad forwarding ACCEPT rules must be removed
when the approved policy is implemented.

## 5. Scope and Exclusions

Included:
- IPv4 FILTER table forwarding policy.
- Specific HMI-to-PLC Modbus permission.
- Specific EWS-to-HMI web access permission.
- Logging and blocking of unmatched forwarded traffic.

Excluded:
- Docker NAT rules.
- Router INPUT and OUTPUT policies.
- Docker network definitions.
- Tailscale configuration.
- Host firewalld and SELinux.
- IPv6 configuration.
- PLC program and process configuration.

Router management access must remain available.
Its INPUT chain is outside this forwarding change.

## 6. Availability and Safety Requirements

After each implementation step, verify:

1. Plant simulation remains operational.
2. HMI displays live process values.
3. HMI-to-PLC Modbus TCP communication continues.
4. EWS can reach the HMI web interface.
5. Unapproved cross-zone connections are blocked.
6. Router management remains accessible.

Stop the change and initiate rollback if plant
availability or required control communication is affected.

## 7. Rollback Plan

Pre-change filter backup:

03_Task3_Security_Hardening/Firewall/Backups/
T3-17_Filter_Ruleset_Backup.rules

The backup passed iptables-restore syntax validation.

Proposed rollback command, to be used only if required:

docker exec -i router iptables-restore -T filter < \
/home/adel/project/ICS_GRFICSv3_test_with_OTCC/03_Task3_Security_Hardening/Firewall/Backups/T3-17_Filter_Ruleset_Backup.rules

The rollback restores the IPv4 FILTER table only.
It does not replace Docker NAT rules.

The pre-hardening VirtualBox snapshot is also retained.

## 8. Approval Record

Team approval: APPROVED - All 3 team members
Approved by:
1. ____________________
2. ____________________
3. ____________________

Approval date: 2026-11-29

## 9. Implementation Record

Implementation status: NOT STARTED
Implementation date: Pending approval
Post-change evidence: Pending

No firewall configuration was changed when this request was created.

END OF CHANGE REQUEST

## 10. Corrected Firewall Implementation Order - T3-20

This section supersedes the earlier rule ordering in Section 4.

| Order | Source | Destination | Protocol / Condition | Action |
|---|---|---|---|---|
| 1 | Any | Any | conntrack INVALID | DROP |
| 2 | Any | Any | conntrack ESTABLISHED,RELATED | ACCEPT |
| 3 | 192.168.90.107 | 192.168.95.2 | TCP, ctstate NEW, destination port 502 | ACCEPT |
| 4 | 192.168.95.5 | 192.168.90.107 | TCP, ctstate NEW, destination port 8080 | ACCEPT |
| 5 | Any | Any | All remaining forwarded traffic | LOGDROP |

### Implementation Requirements

- Preserve the existing IPv4 FORWARD default policy DROP.
- Remove the unrestricted forwarding ACCEPT rule.
- Remove the broad source-based ICS ACCEPT rule.
- Preserve the existing LOGDROP chain.
- Preserve Docker NAT rules.
- Preserve Router INPUT and OUTPUT policies.
- Do not modify host firewalld, SELinux, or Tailscale.
- Verify plant availability after each change.

Approval Status: PENDING
Implementation Status: NOT STARTED
No firewall changes have been applied.

## 11. T3-34 - Verified UI Implementation Clarification

The Firewall UI does not provide a conntrack-state field for
user-defined rules. Therefore, the specific HMI-to-PLC and
EWS-to-HMI ACCEPT rules are restricted by IP addresses,
protocol and destination port, without an explicit ctstate NEW.

The application-generated stateful rules appear before
user-defined rules in this order:
- ESTABLISHED,RELATED - ACCEPT
- INVALID - DROP

The final proposed user-defined rule order is:
1. HMI 192.168.90.107 to PLC 192.168.95.2, TCP/502 - ACCEPT
2. EWS 192.168.95.5 to HMI 192.168.90.107, TCP/8080 - ACCEPT
3. Any source to any destination, all protocols - DROP (LOGDROP)

The application automatically appends the broad ICS subnet
ACCEPT rule after user-defined rules. The proposed catch-all
DROP is intended to precede and prevent unmatched forwarded
traffic from reaching that automatic allowance.

No user-defined NAT port-forward rules were found.
Docker NAT rules remain outside the change scope.

Router interfaces at T3-33:
- eth0: ICS 192.168.95.200
- eth1: DMZ 192.168.90.200
- eth2: Admin 172.18.0.2

No WireGuard interface or configuration was found inside Router.
Host Tailscale is not part of this Router forwarding change.

Availability warning:
The application flushes the FORWARD chain before reloading rules.
A brief forwarding interruption is possible during Apply.
Plant availability must be monitored and rollback must be ready.

This is a technical clarification to the team-approved policy.
The revised implementation details require team acknowledgement
before applying the change.

Implementation status: NOT STARTED

## 12. Final Technical Revision Approval

Approval: APPROVED
Approved by: All three team members
Approval date: 2026-11-30

Approved user-defined rule order:
1. HMI 192.168.90.107 to PLC 192.168.95.2, TCP/502 - ACCEPT
2. EWS 192.168.95.5 to HMI 192.168.90.107, TCP/8080 - ACCEPT
3. Any to Any, all protocols - DROP (LOGDROP)

Application-generated rules remain in their actual order:
1. ESTABLISHED,RELATED - ACCEPT
2. INVALID - DROP

The automatic ICS subnet ACCEPT rule is generated after
user-defined rules. The catch-all DROP must precede it.

No firewall changes have been applied yet.
Implementation remains pending.



## 13. T3-18 - Actual Implementation and Verification Record

Implementation Status: IMPLEMENTED AND VERIFIED
Implementation Date: 2026-11-30

### Actual Forwarding Rule Order

1. ESTABLISHED,RELATED - ACCEPT
2. INVALID - DROP
3. HMI 192.168.90.107 to PLC 192.168.95.2, TCP/502 - ACCEPT
4. EWS 192.168.95.5 to HMI 192.168.90.107, TCP/8080 - ACCEPT
5. Unmatched forwarded traffic - LOGDROP
6. Automatically generated ICS subnet ACCEPT
7. Final LOGDROP

The catch-all LOGDROP precedes the automatic ICS subnet ACCEPT.
The observed application-generated stateful rule order is preserved
as implemented; no application code was modified.

### Verification Evidence

Allowed traffic:
- T3-41: EWS to HMI TCP/8080 succeeded; HTTP status 302.
- T3-43: HMI to PLC TCP/502 TCP connection succeeded.

Blocked traffic:
- T3-44: HMI to PLC TCP/8080 timed out; LOGDROP counter increased.
- T3-45: EWS to HMI TCP/3306 timed out; LOGDROP counter increased.
- T3-46B: Simulation 192.168.95.45 to HMI 192.168.90.107
  TCP/8080 timed out; LOGDROP counter increased from 8 to 13 packets.

Availability:
- T3-61: All five GRFICSv3 containers reported healthy.
- T3-62: HMI live process values were visually checked after hardening.

Scope:
- Docker NAT, host firewalld, SELinux and Tailscale were not modified
  as part of this forwarding change.

This implementation record supersedes earlier NOT STARTED and PENDING
implementation statements in the historical sections above.

END OF IMPLEMENTATION RECORD


## 14. Final Status Clarification

Clarification Date: 2026-12-01

The PENDING and NOT STARTED statements in the earlier
sections are historical status records. They describe the
change request before final technical approval and implementation.

The approval and implementation timeline is:

1. Sections 8 and 10 record the initial approval stage.
2. Section 11 records the technical clarification stage,
   before acknowledgement of the revised implementation details.
3. Section 12 records final technical approval by all three
   team members on 2026-11-30.
4. Section 13 records actual firewall implementation and
   verification on 2026-11-30.

Therefore, the historical PENDING, NOT STARTED and
"No firewall changes have been applied yet" statements
are superseded by the final approval in Section 12 and
the implementation record in Section 13.

Final Approval Status: APPROVED
Final Implementation Status: IMPLEMENTED AND VERIFIED

This clarification does not alter or remove the historical
approval, implementation, or evidence records.

END OF STATUS CLARIFICATION
