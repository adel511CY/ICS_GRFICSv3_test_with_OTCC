# T2-23 - ICS Asset Inventory

**Course:** CECY412 - ICS Security  
**Project:** Desalination Plant's Chemical Treatment Unit  
**Environment:** GRFICSv3  
**Assessment:** Task 2.7 - Asset Inventory

## 1. Assessment Scope

| Network | Subnet | Description |
|---|---|---|
| ICS | 192.168.95.0/24 | Industrial control network |
| DMZ | 192.168.90.0/24 | Demilitarized zone |
| Admin | 172.18.0.0/16 | Docker administration network; excluded from Task 2 host discovery |

Open ports listed below are limited to the selected-port scans documented in Task 2.3. They do not represent exhaustive scans of all TCP and UDP ports.

## 2. Asset Inventory

| Asset / Device | IP Address | Network | Purdue Level | Function | Observed Open Ports | Protocols | Vulnerabilities / Risks |
|---|---|---|---|---|---|---|---|
| Router / Firewall | 192.168.95.200 | ICS | Level 3.5 - Boundary (provisional) | Routes and filters communication between lab network segments; provides DNS and firewall management services | TCP 53, TCP 5000, UDP 53 | DNS, HTTP | W-02C: Default credentials accepted (High). W-02D: Allow-Any rule displayed (High, conditional on runtime enforcement). W-05: Management interface available over HTTP (Medium). |
| Router / Firewall | 192.168.90.200 | DMZ | Level 3.5 - Boundary (provisional) | DMZ-facing interface of the same Router container | TCP 53, TCP 5000, UDP 53 | DNS, HTTP | W-02C: Default credentials accepted (High). W-02D: Allow-Any rule displayed (High, conditional on runtime enforcement). W-05: Management interface available over HTTP (Medium). |
| PLC | 192.168.95.2 | ICS | Level 1 | Industrial controller; communicates with the simulated process using Modbus TCP | TCP 502, TCP 8080 | Modbus TCP, HTTP | W-02B: Default credentials accepted (High). W-03: Modbus traffic visible without encryption (Medium). W-04: PLC Modbus service reachable from other lab assets (Medium). W-05: Web management interface available over HTTP (Medium). |
| Simulation | 192.168.95.45 | ICS | Level 0 / Level 1 (simulated process and field interfaces) | Simulates the industrial process and hosts virtual Modbus endpoints | TCP 80, TCP 55555 | HTTP, unidentified TCP service | W-07: Unidentified TCP service on port 55555 (Low). |
| Virtual Modbus Endpoints | 192.168.95.10-192.168.95.15 | ICS | Level 1 (logical simulated endpoints) | Virtual Modbus device addresses hosted by the Simulation container | TCP 502 on each endpoint | Modbus TCP | Modbus service exposure is part of the observed attack surface. These addresses are not six separate Docker containers. |
| HMI | 192.168.90.107 | DMZ | Level 2 | Human-Machine Interface used to monitor and interact with the simulated industrial process | TCP 8080 | HTTP | W-02A: Default credentials accepted (High). W-05: Web management interface available over HTTP (Medium). |
| Engineering Workstation (EWS) | 192.168.95.5 | ICS | Level 2 | Engineering workstation used for network discovery, testing, and engineering access | TCP 5900, TCP 6080 | VNC, HTTP/WebSockify | W-06: Remote desktop services exposed (Medium; authentication not tested). |

## 3. Important Address and Topology Notes

1. The Router has interfaces on both ICS and DMZ networks. The address 192.168.95.200 and 192.168.90.200 refer to interfaces of the same Router container, not two separate devices.

2. The address 192.168.95.1 and 192.168.90.1 were observed as Docker gateway aliases associated with the Router network interfaces. They are not counted as separate assets.

3. The addresses 192.168.95.10 through 192.168.95.15 are virtual addresses hosted by the Simulation container. They must not be counted as six independent Docker containers.

4. TCP 502 was individually identified as open on each of the six virtual Modbus endpoint addresses. TCP 80 and TCP 55555 were identified on the main Simulation address, 192.168.95.45. Their availability on every virtual address was not independently established by the documented per-address port scans.

5. The HMI and PLC web interfaces were scanned using their internal container-network addresses and ports. Docker host-published ports are separate mappings and should not be confused with the internal service ports.

6. The UDP 51820 host port mapping was not identified as an open service on the Router's ICS address during the documented UDP scan. It is therefore not listed as an observed open Router service.

## 4. Purdue Level Mapping Notes

The Purdue levels in this inventory are functional assignments based on the lab topology and the role of each component.

- Level 0 / Level 1: Simulated physical process and field-device interfaces.
- Level 1: PLC and logical field-device communication endpoints.
- Level 2: HMI and Engineering Workstation.
- Level 3.5: Router / Firewall boundary assignment, used provisionally to represent its DMZ and ICS segmentation role.

These assignments should be aligned with the final project architecture diagram.

## 5. Assessment Limitations

- The inventory includes discovered assets within the ICS and DMZ assessment scope.
- The administrative network 172.18.0.0/16 was excluded from Task 2 host discovery as required by the assessment scope.
- Open-port findings are limited to the selected ports that were scanned.
- Default credential findings confirm successful login only; they do not prove every possible account privilege or administrative action.
- Firewall rule display does not independently prove effective runtime enforcement.
- No system configuration, firewall rule, PLC program, or password was changed during this assessment.

**End of Asset Inventory**
