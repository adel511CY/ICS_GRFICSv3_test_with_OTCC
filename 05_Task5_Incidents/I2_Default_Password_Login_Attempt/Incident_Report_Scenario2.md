# Incident Report – Scenario 2
## Default Password Login Attempt

### 1. Incident Information

- Incident ID: I2
- Scenario: Default Password Login Attempt
- Exercise Date: 4 December 2026
- Environment: GRFICSv3 ICS Security Lab
- Target Asset: HMI – SCADA-LTS
- HMI Address: 192.168.90.107
- Web Interface: HTTP, TCP/8080
- Exercise Result: Default login rejected
- Monitoring Result: No dedicated Wazuh authentication alert found

The exercise used one controlled attempt with the previously documented default credentials. Password values are intentionally excluded from this report.

Approval and recordkeeping note: The team states that the four Task 5 scenarios were approved together before Scenario 1 started. The only written pre-execution approval on file is the Scenario 1 plan (T5-02G, 14:42 UTC+3). No written Scenario 2 approval existed before the attempt at 16:11:27 UTC+3. Change Log entry CR-T5-I2-01 was written after the attempt on 2026-12-04 and is marked as a late written record. The same wording is used in Appendix B (Change Log) and Appendix C (control 1-5-3-1).

### 2. Incident Description

The purpose of this scenario was to verify whether previously known default HMI credentials could still authenticate after the HMI administrator password change performed during Task 3.

Task 2 had confirmed that the HMI default credentials were accepted. Task 3 documented a password change on 30 November 2026.

A single login attempt was sent to the SCADA-LTS login endpoint using the old default credentials. No additional login attempts were made.

### 3. Timeline of Events

| Local Time (UTC+3) | Event | Result |
|---|---|---|
| 16:09:22 | Pre-attempt logging baseline | HMI and Wazuh services inspected |
| 16:11:27 | One old-default-credential login attempt submitted | Request sent |
| 16:11:28 | Tomcat access log recorded POST /login.htm | HTTP 302 |
| 16:11:28 | HMI redirected to /login.htm?error | Login rejected |
| 16:13:01 | Error page retrieved using GET only | Bad credentials confirmed |
| 16:14:50 | Authentication logging investigation | No dedicated Wazuh alert found |

### 4. Detection and Verification

The HMI rejected the old default credentials.

Evidence:
- HTTP response: 302 Found.
- Redirect location: /login.htm?error
- Error message displayed by SCADA-LTS: "Bad credentials".
- Tomcat access log recorded POST /login.htm with HTTP status 302.
- Tomcat recorded the client address as 172.18.0.1, the Docker host-side gateway for this request path.

The attempt was not successful and did not provide access to the SCADA-LTS interface.

### 5. Evidence Collected

The following evidence was preserved:

1. T5-S2-01_ReadOnly_Precheck.txt – HMI service status and web endpoint verification.
2. T5-S2-02_Login_Page_Inspection.txt – Login form and authentication endpoint inspection.
3. T5-S2-03_Default_Login_Reference_Inspection.txt – Project documentation and HMI configuration review.
4. T5-S2-04_Default_Credential_Baseline.txt – Task 2 default credential findings and Task 3 password change record.
5. T5-S2-08_PreAttempt_Logging_Baseline.txt – HMI and Wazuh logging baseline.
6. T5-S2-09_Default_Login_Attempt.txt – Single login attempt and HTTP response.
7. T5-S2-10_Rejection_and_Monitoring_Verification.txt – Error page, access log, and Wazuh alert review.
8. T5-S2-11_Authentication_Logging_Gap_Investigation.txt – Authentication error and monitoring configuration investigation.
9. T5-S2-13_Final_Report_and_Log_Review.txt – Final report and HMI health review.

Supporting files:
- T5-S2-09_Login_Response_Headers.txt
- T5-S2-10_Error_Page_Headers.txt
- T5-S2-10_Error_Page.html

Passwords and session cookie values are excluded from the report.

### 6. Containment Actions

- The old default credential attempt was rejected by HMI authentication.
- Only one attempt was performed.
- No additional authentication attempts were sent.
- No account configuration or password changes were performed during the exercise.
- No firewall or network changes were made.

Since authentication was rejected, no isolation or account recovery action was required.

### 7. Recovery Actions

No password recovery was necessary because the old default credentials were already rejected.

The existing administrator password was not changed during this scenario.

The HMI service was checked after the attempt to ensure that the application remained available.

### 8. Root Cause and Analysis

The Task 2 baseline had confirmed that the old default HMI credentials were accepted.

The Task 3 change record documented that the HMI administrator password was changed on 30 November 2026.

During this exercise, the old default credentials resulted in a "Bad credentials" message and a redirect to the login error page.

This demonstrates that the previous default credential pair was no longer accepted.

Monitoring analysis identified a visibility gap:
- Wazuh did not show a dedicated authentication failure alert for this attempt.
- The Wazuh agent configuration included the Tomcat access log.
- The access log collection pattern appeared twice in the agent configuration, generating duplicate-file warnings.
- No archived raw event file was available to independently confirm ingestion of the request.

The exact reason why no dedicated Wazuh alert was generated remains unconfirmed. The evidence supports an authentication monitoring gap, not a confirmed Wazuh detection.

### 9. Lessons Learned

- Default credentials should be changed during initial system hardening.
- Authentication changes should be validated by testing that old credentials are rejected.
- HMI login failures should be logged with sufficient detail for security monitoring.
- Wazuh should have an appropriate decoder and rule for failed HMI authentication events.
- Duplicate log collection configuration should be reviewed.
- Monitoring verification should distinguish between collecting access logs and generating security alerts.
- Passwords and session tokens must not be stored in incident reports.

### 10. Final Assessment

Scenario 2 was completed.

- Previous default credentials identified: PASS
- HMI login attempt performed once: PASS
- Old default credentials rejected: PASS
- Bad credentials response verified: PASS
- Tomcat access log recorded HTTP 302: PASS
- Dedicated Wazuh authentication alert: NOT OBSERVED
- HMI account configuration unchanged: PASS

The exercise confirmed that the previous default credentials could no longer authenticate to the HMI.

A Wazuh authentication monitoring gap was identified and documented for remediation.

Final Scenario Status: COMPLETED WITH MONITORING GAP.
