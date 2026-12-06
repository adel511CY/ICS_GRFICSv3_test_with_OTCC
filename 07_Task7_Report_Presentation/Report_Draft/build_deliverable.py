"""Build TeamLeaderID_Deliverable.docx (D2 + appendices A-E + D1) from repository files.
Run from the repository root:  python3 07_Task7_Report_Presentation/Report_Draft/build_deliverable.py
Then convert:  soffice --headless --convert-to pdf --outdir 07_Task7_Report_Presentation/Report_Draft 07_Task7_Report_Presentation/Report_Draft/TeamLeaderID_Deliverable.docx
"""
import csv, os, re
import docx
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

ROOT = os.getcwd()
OUT = os.path.join(ROOT, '07_Task7_Report_Presentation/Report_Draft/TeamLeaderID_Deliverable.docx')
R = lambda p: os.path.join(ROOT, p)

doc = docx.Document()
sec = doc.sections[0]
sec.page_height, sec.page_width = Cm(29.7), Cm(21.0)
for m in ('left_margin', 'right_margin'): setattr(sec, m, Cm(2.0))
sec.top_margin = sec.bottom_margin = Cm(2.0)
st = doc.styles
st['Normal'].font.name = 'Arial'; st['Normal'].font.size = Pt(11)
st['Normal'].element.rPr.rFonts.set(qn('w:cs'), 'Arial')
st['Normal'].paragraph_format.space_after = Pt(4)
for name, size, color in (('Title', 24, '1F3864'), ('Heading 1', 15, '1F3864'), ('Heading 2', 12.5, '2E5597'), ('Heading 3', 11.5, '2E5597'), ('Heading 4', 11, '404040')):
    s = st[name]; s.font.name = 'Arial'; s.font.size = Pt(size); s.font.bold = True
    s.font.color.rgb = RGBColor.from_string(color)
    s.element.rPr.rFonts.set(qn('w:ascii'), 'Arial'); s.element.rPr.rFonts.set(qn('w:hAnsi'), 'Arial')
    s.paragraph_format.space_before = Pt(10 if name != 'Heading 1' else 14); s.paragraph_format.space_after = Pt(4)
    s.paragraph_format.keep_with_next = True

# footer page numbers
def page_field(par):
    r = par.add_run()
    for t, txt in (('begin', None), (None, 'PAGE'), ('end', None)):
        if t:
            e = OxmlElement('w:fldChar'); e.set(qn('w:fldCharType'), t); r._r.append(e)
        else:
            e = OxmlElement('w:instrText'); e.set(qn('xml:space'), 'preserve'); e.text = txt; r._r.append(e)
fp = sec.footer.paragraphs[0]; fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
fp.add_run('CECY412 — GC Desalination Plant — Team Deliverable — page ').font.size = Pt(8)
page_field(fp)

INLINE = re.compile(r'(\*\*[^*]+\*\*|`[^`]+`|\*[^*\s][^*]*\*)')
def add_inline(par, text, size=None, bold=False):
    for part in INLINE.split(text):
        if not part: continue
        if part.startswith('**') and part.endswith('**'): r = par.add_run(part[2:-2]); r.bold = True
        elif part.startswith('`') and part.endswith('`'):
            r = par.add_run(part[1:-1]); r.font.name = 'Courier New'
        elif part.startswith('*') and part.endswith('*') and len(part) > 2: r = par.add_run(part[1:-1]); r.italic = True
        else: r = par.add_run(part)
        if bold: r.bold = True
        if size:
            r.font.size = Pt(size)
            rPr = r._r.get_or_add_rPr(); szcs = OxmlElement('w:szCs'); szcs.set(qn('w:val'), str(int(size * 2))); rPr.append(szcs)

def shade(cell, hexcolor):
    tcPr = cell._tc.get_or_add_tcPr(); sh = OxmlElement('w:shd')
    sh.set(qn('w:val'), 'clear'); sh.set(qn('w:color'), 'auto'); sh.set(qn('w:fill'), hexcolor); tcPr.append(sh)

def repeat_header(row):
    trPr = row._tr.get_or_add_trPr(); e = OxmlElement('w:tblHeader'); e.set(qn('w:val'), 'true'); trPr.append(e)

def table(rows, size=9, widths=None):
    ncol = max(len(r) for r in rows)
    t = doc.add_table(rows=0, cols=ncol); t.style = 'Table Grid'; t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, r in enumerate(rows):
        cells = t.add_row().cells
        for j in range(ncol):
            txt = r[j] if j < len(r) else ''
            p = cells[j].paragraphs[0]; p.paragraph_format.space_after = Pt(0)
            add_inline(p, txt.replace('<br>', ' '), size=size, bold=(i == 0))
            if i == 0: shade(cells[j], 'D9E2F3')
        if i == 0: repeat_header(t.rows[0])
    if widths:
        t.autofit = False
        grid = t._tbl.tblGrid
        for j, gc in enumerate(grid.findall(qn('w:gridCol'))):
            if j < len(widths): gc.set(qn('w:w'), str(int(widths[j] * 567)))
        for row in t.rows:
            for j, w in enumerate(widths): row.cells[j].width = Cm(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t

def image(path, caption, width=13):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(R(path), width=Cm(width))
    c = doc.add_paragraph(); c.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_inline(c, f'*{caption}* (`{os.path.basename(path)}`)', size=8.5)

def page_break(): doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

def md(text, shift=0, tsize=9, widths=None):
    lines = text.split('\n'); i = 0
    while i < len(lines):
        l = lines[i]
        if l.startswith('```'):
            j = i + 1
            while not lines[j].startswith('```'): j += 1
            for cl in lines[i + 1:j]:
                p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(0)
                r = p.add_run(cl); r.font.name = 'Courier New'; r.font.size = Pt(7)
            i = j + 1; continue
        m = re.match(r'^(#{1,4})\s+(.*)', l)
        if m:
            doc.add_heading(m.group(2).strip(), min(len(m.group(1)) + shift, 4)); i += 1; continue
        if l.startswith('|'):
            rows = []
            while i < len(lines) and lines[i].startswith('|'):
                cells = [c.strip() for c in lines[i].strip().strip('|').split('|')]
                if not all(re.fullmatch(r':?-{2,}:?', c) for c in cells): rows.append(cells)
                i += 1
            table(rows, size=tsize, widths=widths); continue
        m = re.match(r'^!\[(.*)\]\((.*)\)', l)
        if m: image(m.group(2), m.group(1)); i += 1; continue
        m = re.match(r'^(\s*)([*-]|\d+\.)\s+(.*)', l)
        if m:
            if m.group(2)[0].isdigit():
                p = doc.add_paragraph(); p.paragraph_format.left_indent = Cm(0.9); p.paragraph_format.first_line_indent = Cm(-0.6)
                add_inline(p, m.group(2) + ' ' + m.group(3))
            else:
                p = doc.add_paragraph(style='List Bullet'); add_inline(p, m.group(3))
            p.paragraph_format.space_after = Pt(2); i += 1; continue
        if l.strip() == '---' or not l.strip(): i += 1; continue
        # paragraph: join wrapped lines
        buf = [l]; i += 1
        while i < len(lines) and lines[i].strip() and not re.match(r'^(#|\||```|!\[|\s*([*-]|\d+\.)\s)', lines[i]):
            buf.append(lines[i]); i += 1
        add_inline(doc.add_paragraph(), ' '.join(s.strip() for s in buf))

# ---------------- Cover ----------------
for _ in range(3): doc.add_paragraph()
p = doc.add_paragraph(style='Title'); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.add_run('GC Desalination Plant\nChemical Treatment Unit Security')
for t, s in (('CECY412 — ICS Security Lab Project', 14), ('Team Deliverable: D2 Final Report (with Appendices A–E) and D1 Incident Reports', 12),
             ('University of Jeddah — College of Computer Science and Engineering — Department of Cybersecurity', 10), ('Submission: 10 December 2026', 11)):
    q = doc.add_paragraph(); q.alignment = WD_ALIGN_PARAGRAPH.CENTER; q.add_run(t).font.size = Pt(s)
doc.add_paragraph()
table([['Team member', 'Student ID', 'Role'],
       ['Adel Awad Al-Maqati — Team Leader', '[ID]', 'Network Security Engineer'],
       ['Mohammed Al-Hassan Al-Farraj', '[ID]', 'SOC Analyst'],
       ['Ahmed Abdulmutalib Al-Nakhli', '[ID]', 'Incident and Compliance Lead']], size=10, widths=[8.5, 3, 5.5])
doc.add_paragraph()
doc.add_heading('Contents', 2)
for line in ['Part 1 — D2 Final Report to Plant Management: Executive Summary; Sections 1–8',
             'Appendix A — OT Asset Inventory and Modbus Baseline', 'Appendix B — Change Log',
             'Appendix C — OTCC Compliance Gap Assessment (Level 1)', 'Appendix D — Supporting Evidence (D.1–D.10, incl. Task 4 analysis)',
             'Appendix E — Team Work Log', 'Part 2 — D1 Incident Reports (Scenarios 1–4)']:
    doc.add_paragraph(line, style='List Bullet')
page_break()

# ---------------- Part 1: D2 ----------------
main = open(R('07_Task7_Report_Presentation/Report_Draft/D2_Main_Report.md'), encoding='utf-8').read()
exec_part, rest = main.split('\n# 1. Introduction', 1)
md(exec_part, tsize=9)
n = len(doc.paragraphs)
md('# 1. Introduction' + rest, tsize=9)
doc.paragraphs[n].paragraph_format.page_break_before = True

# ---------------- Appendix A ----------------
doc.add_heading('Appendix A — OT Asset Inventory and Modbus Baseline', 1).paragraph_format.page_break_before = True
inv = open(R('02_Task2_Asset_Discovery/Command_Logs/T2-23_Asset_Inventory_Baseline.md'), encoding='utf-8').read()
inv_body = inv.split('## 1. Assessment Scope', 1)[1].split('**End of Asset Inventory**')[0]
inv_body = inv_body.replace('## 2. Asset Inventory', '## A.1 Asset Inventory (Table A.1)').replace('## 3. ', '## A.1 notes — ').replace('## 4. ', '## A.1 notes — ').replace('## 5. ', '## A.1 notes — ')
doc.add_heading('A.0 Assessment Scope', 2)
md(inv_body, shift=0, tsize=7.5)
md('''## A.2 Normal Modbus Traffic (baseline)

Capture `T2-18_HMI_PLC_Modbus.pcap`, taken on the router with the HMI open (evidence T2-18, T2-19, screenshots T2-19-A…D).

| Item | Observed |
|---|---|
| Client (asks) | HMI 192.168.90.107 (one TCP session, source port 45252) |
| Server (answers) | PLC 192.168.95.2, TCP 502, unit ID 1 |
| Duration / volume | 408.7 s, 1,844 frames (1,230 Modbus frames), 142 kB |
| Function codes | FC1 Read Coils, FC3 Read Holding Registers, FC4 Read Input Registers: 410 requests each |
| Rate | 9 frames every 2 s — one poll cycle of the three reads about every 2 seconds |
| Writes | None (no FC5, FC6, FC15 or FC16) during the baseline; the HMI writes with FC6 only when an operator changes a setpoint (T4-03K) |
| What an attacker learns | Register addresses and live process values in clear text; no authentication, so a forged FC6/FC16 to port 502 is accepted from any host that can reach the PLC |

## A.3 Weakness Register (Task 2.6, Table A.3)

| ID | Asset | Weakness | Severity |
|---|---|---|---|
| W-02A | HMI 192.168.90.107 | Default credentials accepted (web TCP 8080) | High |
| W-02B | PLC 192.168.95.2 | Default credentials accepted (web TCP 8080) | High |
| W-02C | Router/firewall | Default credentials accepted (web TCP 5000) | High |
| W-02D | Router/firewall | Global allow-any rule (runtime confirmed in Task 3: FORWARD allowed all) | High |
| W-03 | HMI↔PLC | Modbus TCP unencrypted and unauthenticated (1,230 Modbus frames readable) | Medium |
| W-04 | PLC | Modbus TCP 502 reachable from several lab assets | Medium |
| W-05 | PLC, HMI, firewall | Management interfaces over plain HTTP | Medium |
| W-06 | EWS 192.168.95.5 | Remote desktop (VNC 5900, noVNC 6080) exposed | Medium |
| W-07 | Simulation 192.168.95.45 | Unidentified TCP service on port 55555 | Low |

Source: `02_Task2_Asset_Discovery/Command_Logs/T2-22_Weakness_Register_Baseline.txt`. Port scans were gentle (one host at a time, selected ICS ports incl. 102, 502, 20000, 44818).
''', tsize=8)

# ---------------- Appendix B ----------------
doc.add_heading('Appendix B — Change Log', 1).paragraph_format.page_break_before = True
doc.add_paragraph('Source: 00_Project_Admin/Change_Log.csv (20 rows). Rows marked LATE ENTRY were reconstructed on 2026-12-06 from dated repository evidence. '
                  'They were not in the log at the time of the change, and their approval was not recorded; this is reported as a gap (Appendix C, 1-5-3-1). New passwords are never recorded.')
rows = list(csv.reader(open(R('00_Project_Admin/Change_Log.csv'), encoding='utf-8-sig')))
EN = {'عادل عوض المقاطي': 'Adel Al-Maqati', 'محمد الحسن الفرج': 'Mohammed Al-Farraj', 'أحمد عبدالمطلوب النخلى': 'Ahmed Al-Nakhli'}
def en(x):
    for a, b in EN.items(): x = x.replace(a, b)
    return x
table([['No.'] + rows[0]] + [[f'B-{i:02d}'] + [en(c) for c in r] for i, r in enumerate(rows[1:], 1)], size=6.5, widths=[1.0, 1.6, 3.2, 2.6, 2.0, 2.4, 4.2])

# ---------------- Appendix C ----------------
doc.add_heading('Appendix C — OTCC Compliance Gap Assessment', 1).paragraph_format.page_break_before = True
ac = docx.Document(R('06_Task6_OTCC_Assessment/Appendix_C_OTCC.docx'))
tables = iter(ac.tables)
body = ac.element.body
skip_title = True
for el in body.iterchildren():
    tag = el.tag.split('}')[1]
    if tag == 'p':
        p = docx.text.paragraph.Paragraph(el, ac)
        txt = p.text.strip()
        if not txt: continue
        if skip_title and p.style.name == 'Heading 1': skip_title = False; continue
        if txt.startswith('CECY412 — ICS Security |'): continue
        if p.style.name.startswith('Heading'):
            lvl = int(p.style.name[-1]); doc.add_heading(txt, min(lvl + (1 if lvl == 3 else 0), 4))
        elif p.style.name == 'Compact' and re.match(r'^\d\d_', txt):
            q = doc.add_paragraph(style='List Bullet'); q.paragraph_format.space_after = Pt(0); add_inline(q, f'`{txt}`', size=8)
        else: add_inline(doc.add_paragraph(), txt, size=10)
    elif tag == 'tbl':
        t = next(tables)
        rows = [[c.text.replace('\n', ' ') for c in r.cells] for r in t.rows]
        w = {5: [2.8, 3.2, 2.2, 3.5, 5.3], 6: None}.get(len(rows[0]))
        if len(rows[0]) == 6 and rows[0][0] == 'ID': w = [0.9, 1.5, 2.6, 5.4, 2.4, 4.2]
        table(rows, size=7.5, widths=w)

# ---------------- Appendix D ----------------
doc.add_heading('Appendix D — Supporting Evidence', 1).paragraph_format.page_break_before = True
doc.add_paragraph('Each section lists the evidence files in the team repository. Screenshots are reproduced; command logs are cited by file name.')
D = '''## D.1 Lab baseline (Task 1)
Rocky Linux 10.3 VM, 12 GiB RAM (after Wazuh), Docker 29.10.1; containers simulation, plc, HMI, EWS and router healthy (T1-23_container_health_check.txt). Baseline snapshot taken before any change (T1-31).
![All five GRFICS containers up and healthy](01_Task1_Lab_Setup/Screenshots/T1-23_GRFICS_Containers_Healthy.png)

## D.2 Firewall: before and after (Task 3)
Change request: `03_Task3_Security_Hardening/Change_Logs/T3-18_Firewall_Change_Request.md` (CR-T3-18, approved by all three members). Rule matrix: `T3-08_Firewall_Rule_Matrix_Draft.md`. Backups before change: `T3-11`, `T3-12`, `T3-17`. Tests: allowed flows `T3-41` (EWS→HMI 8080) and `T3-43` (HMI→PLC 502); denied flows `T3-44`, `T3-45`, `T3-46B` (timeouts, LOGDROP counter 0→4→8→13).
![BEFORE: the firewall's only rule allowed all traffic](02_Task2_Asset_Discovery/Screenshots/T2-21-A_Firewall_Rules_Baseline.png)
![AFTER: least-privilege rules with default deny](03_Task3_Security_Hardening/Screenshots/T3-40_PostHardening_Firewall_Rules.png)
![Unauthorized source (simulation) blocked by default deny](03_Task3_Security_Hardening/Screenshots/T3-46B_Simulation_Default_Deny.png)

## D.3 Default credentials (Task 3.5)
Before: `T2-20-A/B/C` screenshots (default logins accepted). After: `T3-47` HMI, `T3-48` PLC, `T3-49` firewall, `T3-51`/`T3-52` EWS (`passwd` success, status P). New passwords are not recorded anywhere. The PLC password was changed again on 2026-12-06 (B-20).
![PLC user before the change](03_Task3_Security_Hardening/Screenshots/T3-48_PLC_Password_Before.png)
![HMI administrator password changed](03_Task3_Security_Hardening/Screenshots/T3-47_HMI_Password_Change_After.png)

## D.4 PLC services (Task 3.6)
S7, DNP3 and EtherNet/IP were already disabled; Modbus 502 kept for the HMI. Network check `T3-60A_PLC_Service_Verification.txt`: 102, 20000, 44818 closed; 502 open.
![OpenPLC settings: only the Modbus server enabled](03_Task3_Security_Hardening/Screenshots/T3-60_PLC_Protocols_Before.png)

## D.5 Plant availability after hardening (Task 3.4)
`T3-61_Plant_Availability_Check.txt`; HMI live values after all Task 3 changes:
![HMI shows live process values after hardening](03_Task3_Security_Hardening/Screenshots/T3-62_HMI_Live_Values_After_Hardening.png)
'''
md(D, tsize=8)
task4 = open(R('04_Task4_SOC_IDS/Task4_Analysis.md'), encoding='utf-8').read()
task4 = task4.split('---', 1)[1]
doc.add_heading('D.6 IDS rules, tests and Task 4 analysis', 2)
doc.add_paragraph('Full text of 04_Task4_SOC_IDS/Task4_Analysis.md (sections 4.1–4.5). Evidence: T4-01E, T4-01F, T4-02B, T4-02C-D, T4-03M–T4-03U, T4-03AA, T4-04F, T4-05L–T4-05T.')
md(task4.replace('## 4.', '### 4.'), shift=0, tsize=7.5)
md('''![Custom rules saved and active in the IDS tab](04_Task4_SOC_IDS/Screenshots/T4-03N_Custom_Rules_Saved_Active.png)
![Offline test: custom rules detect the non-HMI write and the FC16 write](04_Task4_SOC_IDS/Screenshots/T4-02C-D_Custom_Rule_Attack_Detection.png)
![Normal baseline replay: no false alerts](04_Task4_SOC_IDS/Screenshots/T4-02B_Normal_Baseline_No_False_Alerts.png)

## D.7 IDS blind spots
`04_Task4_SOC_IDS/Command_Logs/T4-04F_IDS_Blind_Spots_Assessment.md` (summarised in D.6, section 4.4): Suricata listens on eth2 (DMZ) only; ICS east-west, DMZ east-west and admin-network traffic are not visible.

## D.8 Backup and recovery (Task 3.1, 4.5)
PLC program backup and SHA256: `T3-03_PLC_Backup_SHA256.txt` (program 326339.st, SHA256 6f740158…90f5). Rollback copy before the restore test: `T4-05L` (openplc.db integrity ok, 14 files). Timing markers: `T4-05R_Recovery_Start_Marker.txt` 16:59:48 → `T4-05R_Recovery_Completion_Marker.txt` 17:07:52 = **8 min 04 s**; final check `T4-05T`.
![Restored program compiled successfully](04_Task4_SOC_IDS/Screenshots/T4-05R-03_PLC_Recovery_Compilation_Success.png)
![Plant simulation normal after recovery](04_Task4_SOC_IDS/Screenshots/T4-05R-06_Plant_Simulation_Normal_After_Recovery.png)

## D.9 Wazuh SIEM (optional Challenge 1)
Containers started `T4-C1C`; firewall change CR-T4-WAZUH-01 `T4-C1P`, backup `T4-C1R/S`, post-apply rules `T4-C1Q2`; agent enrolled and connected `T4-C1Q3`.
![EWS agent active in the Wazuh dashboard](04_Task4_SOC_IDS/Screenshots/T4-C1Q6-01_Wazuh_Dashboard_EWS_Active.png)
![EWS security events in Wazuh](04_Task4_SOC_IDS/Screenshots/T4-C1Q8-01_Wazuh_EWS_Security_Events.png)

## D.10 Incident evidence (Task 5)
| Scenario | Key evidence files (05_Task5_Incidents/…) |
|---|---|
| 1 Unplanned write | `I1_…/T5-04B_FC16_Write_Execution.txt`, `T5-04D_Final_Capture_and_Alert_Check.txt`, `Captures/T5-04A_Retry2_FC16.pcap` |
| 2 Default password | `I2_…/T5-S2-09_Default_Login_Attempt.txt`, `T5-S2-10_Rejection_and_Monitoring_Verification.txt`, `T5-S2-11_Authentication_Logging_Gap_Investigation.txt` |
| 3 Program change | `I3_…/PLC_Backup/T5-I3_PreChange_Backup_Manifest.txt`, `Command_Logs/T5-I3_Compilation_Result.txt`, `T5-I3_PostRestore_Health_Verification.txt` |
| 4 Unknown device | `I4_…/Command_Logs/T5-I4_PostAttempt_Evidence.txt`, `Captures/T5-I4_Unauthorized_Device_to_PLC.pcap`, `CR-T5-I4-02_Validation/Deployment/CR-T5-I4-02_Final_Validation_Summary.md` |

![Scenario 3: HMI operational after the original program was restored](05_Task5_Incidents/I3_Unauthorized_PLC_Program_Change/Screenshots/T5-I3_PostRestore_HMI_Operational.png)
''', tsize=8)

# ---------------- Appendix E ----------------
doc.add_heading('Appendix E — Team Work Log', 1).paragraph_format.page_break_before = True
doc.add_paragraph('Source: 00_Project_Admin/Team_Work_Log.csv. The work log was not kept during the project. It was rebuilt on 2026-12-06 from git commits '
                  '(author, date) and dated evidence files, and every rebuilt row is marked LATE ENTRY. Hours marked "est." are the time window between the first and last '
                  'timestamped evidence of that member on that day. They are an upper bound, not measured effort. "Not recorded" means the member must self-report. Rows marked PLANNED are future work.')
rows = list(csv.reader(open(R('00_Project_Admin/Team_Work_Log.csv'), encoding='utf-8-sig')))
rows = [[re.sub(r' \([\u0600-\u06FF ]+\)', '', c) for c in r] for r in rows]
table(rows, size=7, widths=[2.2, 3.2, 5.6, 1.6, 4.4])

# ---------------- Part 2: D1 ----------------
reports = ['05_Task5_Incidents/I1_Unplanned_Modbus_Write/Incident_Report_Scenario1.md',
           '05_Task5_Incidents/I2_Default_Password_Login_Attempt/Incident_Report_Scenario2.md',
           '05_Task5_Incidents/I3_Unauthorized_PLC_Program_Change/Incident_Report_Scenario3.md',
           '05_Task5_Incidents/I4_Unauthorized_Device_Attempts_PLC/Incident_Report_Scenario4.md']
doc.add_heading('Part 2 — D1 Incident Reports', 1).paragraph_format.page_break_before = True
doc.add_paragraph('The four incident reports below are reproduced from the team repository without content changes. The only exception is the Scenario 2 approval note, which was reworded on 2026-12-06 to match Appendices B and C.')
for i, rp in enumerate(reports):
    n = len(doc.paragraphs)
    md(open(R(rp), encoding='utf-8').read(), shift=1, tsize=8)
    if i: doc.paragraphs[n].paragraph_format.page_break_before = True

doc.save(OUT)
print('wrote', OUT)
