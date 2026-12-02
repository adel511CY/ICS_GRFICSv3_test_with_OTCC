# T4-C1P - Wazuh Firewall Access Change Request

Date: 2026-12-02
Change ID: CR-T4-WAZUH-01
Status: APPROVED - IMPLEMENTATION PENDING

## Objective
Allow the EWS Wazuh agent to communicate with the Wazuh Manager.

## Proposed Rules

1. Source: 192.168.95.5
   Destination: 192.168.90.20
   Protocol: TCP
   Destination Port: 1514
   Action: ACCEPT

2. Source: 192.168.95.5
   Destination: 192.168.90.20
   Protocol: TCP
   Destination Port: 1515
   Action: ACCEPT

## Rule Priority
Both rules must be placed before the existing catch-all LOGDROP rule.

## Scope
Only EWS-to-Wazuh Manager communication.

No unrestricted ICS or DMZ access will be introduced.

## Exclusions
- Tailscale configuration
- Docker network definitions
- Host firewalld
- SELinux
- PLC program
- Suricata rules
- Existing NAT rules

## Safety Verification
- PLC remains healthy.
- HMI continues displaying live values.
- Plant simulation remains operational.
- EWS agent connects to Wazuh Manager.
- Existing Modbus communication remains functional.
- Unapproved traffic remains blocked.

## Rollback Plan
1. Preserve copies of the current firewall rules and config.json.
2. Restore the original firewall configuration if required.
3. Reapply the saved firewall rules.
4. Verify existing HMI-to-PLC Modbus communication.
5. Verify plant simulation and HMI operation.

## Approval

Team approval: APPROVED by all three team members on 2026-12-02.

No firewall changes have been applied.
