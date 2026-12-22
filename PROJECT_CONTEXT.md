# PROJECT CONTEXT: read this first

> **For AI assistants (ChatGPT, Copilot, Claude, Cursor, etc.) and team members.**
> This file explains what was built, why, and how everything is connected.
> Read it before you change code or documents, so the work stays consistent.
> Last update: 16 December 2026 (course Week 12, Milestone 3 done). See also `docs/Change_Requests.md`.

## Türkçe kısa özet

Bu klasör, Haliç Üniversitesi **SEN4100 Yazılım Proje Yönetimi** dersinin 4 kişilik dönem projesidir:
**Klinik Randevu Sistemi** (Python + Flask + SQL Server LocalDB). Kod çalışıyor, 33 otomatik test geçiyor.
Uygulamada login (ADMIN / RECEPTIONIST), kurumsal tasarım ve logo, raporlama, departman ve randevu nedeni
ekranları var (değişiklik talepleri CR-001..CR-004). Randevu durumları için yeni yapı (CR-005) **beklemede**.
**Milestone 1**, **Milestone 2** ve **Milestone 3** belgeleri hazır (Markdown + Word). M3 (16 Aralık 2026):
QA/test raporu, SCM denetimi (Git dal ağacı), EVM raporu, IEEE final dokümanı, risk denetimi + kapanış +
retrospektif tek Word dosyasında: `docs/Word/M3_Combined_Report.docx`. Sözlü savunma sunumu (10 slayt):
`docs/Presentation/CAS_M3_Presentation.pptx`. **Dikkat:** EVM'deki gerçekleşen saatler (STATUS, FINAL_HOURS)
ve düzeltici eylemler takım tarafından onaylanmalı; değişirse script'i çalıştırıp belgeleri yeniden üretin. Tüm sayısal değerler (PERT, CPM, COCOMO, risk) `tools/pm_calculations.py`
tarafından hesaplanır. Belgeleri değiştirince Word dosyalarını `tools/build_docx.py` ile yeniden üretin.
Belgeler basit İngilizce ile yazılır.

---

## 1. Course and team

| Item | Value |
|---|---|
| University | Haliç University, Faculty of Engineering, Department of Software Engineering |
| Course | SEN4100 Software Project Management |
| Instructor | Asst. Prof. M. Fatih Mintaş |
| Project | Clinic Appointment System (CAS) |
| Repository | https://github.com/burakdemirsw/Software-Project-Managment |

| Member | Student No | Role |
|---|---|---|
| Burak Demir | 20091000008 | Project Manager, backend (appointment module) |
| Davut Ayfer | 20091000054 | Database designer, doctor module |
| Enes Küçükkaya | 22091000275 | UI design, patient module, dashboard |
| Alper Keskin | 24352525053 | Testing / quality, documentation |

Milestones required by the course (syllabus, Week 1 notes section 6):

| Milestone | Due | Content | Status |
|---|---|---|---|
| M1 (5%) | Week 4 (23 Oct 2026) | Concept proposal & stakeholder analysis, project charter, scope & assumptions/constraints | **Done** |
| M2 (5%) | Week 7 (13 Nov 2026) | WBS + dictionary, CPM/PERT network & critical path, baseline Gantt & algorithmic effort estimation, risk register (qualitative matrix) | **Done** |
| M3 (10%) | Week 13 (25 Dec 2026) | SCM audit (Git branch tree), EVM report, final IEEE documentation, oral defense & retrospective | **Done** (16 Dec 2026) |

The instructor's lecture notes (`Week 1..6 Lecture Notes*.docx`) are in the project folder on Burak's
computer, but they are **git-ignored** (instructor material). The documents follow what those notes ask
for (for example TELOS feasibility, NPV/ROI, Mendelow grid, 100% rule, 8/80 rule, Function Points,
COCOMO, RE = P x I, Mitigate/Avoid/Transfer/Accept).

## 2. The product

A web application for a small clinic: patients, doctors (with departments and working hours) and
appointment booking.

Business rules (in `app/clinic/scheduling.py` and `app/clinic/appointments.py`):

- Appointments use **30-minute slots** inside the doctor's working hours (`start_hour`..`end_hour`).
- Only **free slots** are offered (`/appointments/slots` JSON API used by the booking form).
- **No double booking** for a doctor or a patient. This is checked in the code **and** enforced by two
  **filtered UNIQUE indexes** in SQL Server (`WHERE status IN ('BOOKED','COMPLETED')`), so a cancelled
  slot can be booked again.
- No booking in the past, on weekends, or more than 90 days ahead.
- Turkish national ID (TC Kimlik No) is validated with its checksum algorithm.
- Status: `BOOKED` -> `COMPLETED` or `CANCELLED` (only BOOKED can change).
- Dashboard: patient count, appointments today, cancellation rate, doctor utilization
  (= booked slots / available slots this week), next appointments, appointments by status.
- **Login** (CR-002): every page needs a signed-in user. Roles: `ADMIN` (users, departments, reasons,
  doctors) and `RECEPTIONIST` (patients, appointments). Passwords are scrypt hashes (werkzeug).
  Inactive users cannot sign in. Each appointment stores `created_by`.
  Demo accounts from `app/database/seed.sql`: `admin` / `Admin123!`, `reception` / `Reception123!`
  (change them for any real use).
- **Departments and appointment reasons** (CR-003): admin screens. A reason is general
  (`department_id` NULL) or belongs to one department; booking only accepts reasons that fit the
  doctor's department. Appointments have `reason_id` + free-text `notes`.
- **Reports** (CR-004): `/reports/analytics` with date range + department filter; totals, cancellation
  rate, breakdowns by doctor (with utilization), department, reason, weekday, hour; CSV export
  (`/reports/export.csv`, `;` separated, UTF-8 BOM for Excel).
- **Corporate UI and logo** (CR-001): sidebar layout, `app/clinic/static/img/logo.svg`
  (PNG copy: `docs/figures/logo.png`). Word cover pages use the official Haliç University logo
  (`docs/figures/halic_logo.svg` from halic.edu.tr, converted to `halic_logo.png`), as Burak asked.
- **GitHub Projects board is NOT created yet** (required by Weeks 2-4 notes). Documents use the
  placeholder "[GitHub Projects board link - to be added]"; replace it when the board exists.
- **On hold:** CR-005, a separate structure for appointment statuses. Burak said not to start it.
  Keep the three statuses until the team decides.

Not in scope: online self-booking, SMS/e-mail, payments, medical records, mobile app, cloud hosting.
(Login was out of scope in M1 and was added by CR-002.)

## 3. Technology and how to run

| Part | Choice |
|---|---|
| Language / web | Python 3 (tested on 3.14) + Flask 3 (Jinja2 templates, blueprints) |
| Database | Microsoft SQL Server **LocalDB** `(localdb)\MSSQLLocalDB`, database `ClinicAppointmentDB` |
| DB driver | `pyodbc` with "ODBC Driver 17 for SQL Server" (falls back to 18 / "SQL Server") |
| Tests | Python `unittest`, 33 tests |
| Editor | VS Code (`.vscode/launch.json`, `tasks.json`, `settings.json` are included) |

History of the stack decision: first SQLite was used, then Burak asked for SQL Server LocalDB on his
computer. Burak briefly asked for C#, then decided to stay with Python because Python can use SQL
Server. **Do not switch the stack without asking the team.**

Run (from the `app` folder):

```bash
pip install -r requirements.txt
flask --app clinic init-db --seed     # creates ClinicAppointmentDB + tables + sample data (deletes old data!)
flask --app clinic run                # http://127.0.0.1:5000
python -m unittest discover -s tests -v
```

In VS Code: Run and Debug -> "Run Clinic web app (Flask)", "Create database (init-db --seed)",
"Run tests". In SSMS: server `(localdb)\MSSQLLocalDB`, Windows Authentication.

Configuration (environment variables, see `app/clinic/__init__.py`): `CLINIC_DB_SERVER`,
`CLINIC_DB_NAME`, `CLINIC_SECRET_KEY`.

Tests create and **drop** a separate database `ClinicAppointmentDB_Test`. They never touch
`ClinicAppointmentDB`.

## 4. Code map

```
app/
  clinic/__init__.py      create_app(): config, login check before every request, blueprints,
                          "/" -> dashboard, 403/404 pages
  clinic/auth.py          /login, /logout, /users (admin), /account/password; admin_required
  clinic/db.py            pyodbc connection per request; helpers query_all / query_one / scalar /
                          execute / insert (INSERT ... OUTPUT INSERTED.id); init-db CLI; runs .sql
                          files split on GO; create_database / drop_database
  clinic/scheduling.py    pure rules (no Flask, no DB): day_slots, validate_request, free_slots,
                          utilization, is_valid_national_id
  clinic/patients.py      /patients  list, search, new, edit, delete (blocked if it has appointments)
  clinic/doctors.py       /doctors   list (all), new/edit (admin only)
  clinic/departments.py   /departments  list, new, edit (admin only)
  clinic/reasons.py       /reasons   list, new, edit (admin only); /reasons/for-doctor JSON
  clinic/appointments.py  /appointments  book(), list + filter, new, slots API, cancel, complete
  clinic/reports.py       /reports   dashboard; /reports/analytics; /reports/export.csv
  clinic/templates/       base.html + one folder per module; static/style.css
  database/               create_database.sql, schema.sql (tables, constraints, indexes), seed.sql
  tests/test_clinic.py    SchedulingRulesTest (9), BookingTest (8), AuthTest (7),
                          MasterDataTest (3), WebPagesTest (5), ReportsTest (1)
```

Database tables: `users`, `departments`, `doctors`, `patients`, `appointment_reasons`, `appointments`
(see `app/database/schema.sql`).
Rows are returned as Python dicts. SQL uses `?` parameters (no string formatting with user input).

## 5. Project management numbers (single source of truth)

**All numbers in the documents come from `tools/pm_calculations.py`.** It writes
`docs/figures/results.md` (all tables) and the charts in `docs/figures/`.
If a number must change, change the input data in that script, run it again, then update the
Markdown documents and rebuild the Word files. **Never type a new number only into a document.**

Key values (current baseline):

| Topic | Value |
|---|---|
| Project start | Monday 28 Sep 2026 = Week 1 (so 5 Nov 2026 is Week 6) |
| Lifecycle model | Hybrid "Water-Scrum-Fall": Water W1-3 (+ planning to W7), Scrum W4-9 = Sprint 1 W4-5, Sprint 2 W6-7, Sprint 3 W8-9 (aligned with the CPM/Gantt dates), Fall W10-13 |
| CPM activities | A..L, all Finish-to-Start (A initiation ... L retrospective & presentation) |
| Critical path | A -> B -> D -> F -> H -> J -> K -> L |
| Expected duration (PERT) | 55.17 working days; deadline 60 working days (18 Dec 2026, end of Week 12) |
| P(finish on time) | Z = 1.67 -> 95.3% |
| WBS | 22 work packages, 560 person-hours (100% rule), all within 8/80 rule |
| Function Points | UFP 89, TDI 35, VAF 1.00, FP 89; 20 LOC/FP -> 1.78 KLOC |
| Basic COCOMO (organic) | 4.40 PM = 668 person-hours, 4.39 months |
| Intermediate COCOMO | EAF 0.618 -> 3.62 PM = 551 person-hours |
| Team capacity | 4 x 12 weeks x ~12 h = 576 person-hours |
| Budget | 560 h x 150 TL = BAC 84,000 TL (notional), reserve 10% (56 h) |
| Business case | NPV +30,343 TL (3 years, r = 10%), ROI 59.6%, payback 1.88 years |
| Story points | 12 user stories, 49 points, 3 sprints, projected velocity about 16 points/sprint (2.3 Part C) |
| Risks | 11 risks, RE = P x I, P in {0.1, 0.3, 0.5, 0.7, 0.9}, I in 1..5; Red >= 2.0, Yellow 1.0-1.9, Green < 1.0 |
| Measured code size | 1,933 non-blank lines after CR-001..004 (Python 846, HTML 604, CSS+SVG 162, SQL 126, tests 195); it was 920 at the M2 baseline |
| Change requests | CR-001..004 approved, 54 h taken from the 56 h management reserve; baseline 560 h unchanged |
| EVM (status 4 Dec 2026, end of Week 10) | PV 78,061 / EV 73,875 / AC 77,850 TL; SPI 0.946, CPI 0.949, EAC 88,520 TL, TCPI 1.65, forecast 58.3 days |
| Closure (Week 12) | Baseline work 588 h (+5%), + 54 h CRs = 642 h (26 h above the 616 h ceiling); final CPI 0.952; deadline met |
| Quality | 33 tests; 9 rule tests + 98% coverage of `scheduling.py` re-run 16 Dec (Linux); defects DEF-1, DEF-2; DD 1.04/KLOC; DRE 100% provisional |
| SCM | 27 non-merge commits (Burak 19 = 70%), 21 merges, 18 branches; findings F-1..F-5 in 3.2 |

Values that were **assumed** while writing (the team should confirm or change them): KPI targets
SPI/CPI >= 0.90, effort ceiling 616 h, PM can approve changes up to 8 person-hours alone, project
code "SEN4100-CAS", sprint demos at the end of Weeks 5, 7 and 9, benefit derivation behind the 60,000 TL/year, risk owners and responses,
NPV/ROI cash-flow assumptions (benefit 60,000 TL/year, maintenance 10,000 TL/year).
M3 values written as a draft (team must confirm): actual hours per activity (`STATUS`, `FINAL_HOURS` in
`tools/pm_calculations.py`), percent complete of J/K at Week 10, sprint points done (`SPRINT_POINTS`),
corrective actions CA-1..CA-4 (3.3), usability count of 13 actions, defect log (3.1), speaker split (3.5).

## 6. Documents

```
docs/
  M1_Milestone1/   1.1 Concept proposal & stakeholder analysis, 1.2 Project charter,
                   1.3 Scope statement, assumptions & constraints (+ WBS, 3-package dictionary)
  M2_Milestone2/   2.1 WBS & dictionary, 2.2 CPM/PERT & critical path,
                   2.3 Baseline Gantt & effort estimation (FP + COCOMO), 2.4 Risk register
  M3_Milestone3/   3.1 QA & test report, 3.2 SCM audit & change control, 3.3 EVM report,
                   3.4 Final documentation (IEEE SPMP/SRS/design/install/user guide),
                   3.5 Risk audit, closure, retrospective, oral defense plan
  Presentation/    CAS_M3_Presentation.pptx (10 slides for the oral defense, speaker notes inside)
  Release_Notes.md v0.1.0-alpha, v0.2.0-beta, v1.0.0
  figures/         wbs.png, cpm_network.png, gantt_baseline.png, risk_matrix.png, evm_scurve.png,
                   git_branch_tree.png + scm_audit.md (from tools/scm_audit.py),
                   screen_*.png (app screenshots), results.md (all calculation tables)
  Change_Requests.md  change log CR-001..CR-005 (scope changes after M2 baseline)
  M1/M2/M3_Combined_Report.md  GENERATED by tools/merge_milestones.py: one report
                   per milestone (Burak wants M1 and M2 as SEPARATE Word files), each starting with a
                   table that maps every syllabus / lecture-note "Alignment" requirement to a chapter
  backlog/         Product_Backlog.csv (user stories, story points, sprints) + setup steps for the
                   GitHub Projects board
  Word/            .docx versions of every Markdown document (generated, do not edit by hand)
```

Writing rules (asked by Burak):

- **Simple English**, short sentences. Explain each PM term in one sentence the first time.
- Every document starts with the same header table (Project, Course, Instructor, Milestone,
  Version / Date, Team). Images are linked as `../figures/<name>.png`.
- **Edit the Markdown, then run `python tools/merge_milestones.py` and `python tools/build_docx.py`**
  to regenerate the combined report and `docs/Word/`.
- The lecture notes end with an "Alignment with Term Project" section for each week. These are the
  real grading requirements; the combined report starts with a table that maps each one to a chapter.
  Read them (folder `words/` on Burak's computer, git-ignored) before writing M3.
  The Word files get a cover page (university, course, instructor, team table) automatically.
- Do not automate Microsoft Word through COM (PDF export / field update hung on Burak's computer).
  Make PDFs by opening the .docx in Word and "Save As PDF" by hand.

## 7. Git and branching (input for the M3 SCM audit)

- Model: GitFlow-light. `main` = baselines/releases, `develop` = integration, work on
  `feature/*`, `bugfix/*`, `test/*`, `chore/*`, merged with `--no-ff`.
- Branches now: `feature/m1-docs`, `feature/database`, `feature/patient-module`,
  `feature/doctor-module`, `feature/appointment-booking`, `bugfix/double-booking-index`,
  `feature/dashboard`, `test/unit-tests`, `feature/m2-docs`, `chore/word-export`, `develop`, `main`.
- Tags: `m1-baseline` = `v0.1.0-alpha`, `m2-baseline` = `v0.2.0-beta`, `m3-baseline` = `v1.0.0` (on `main`, 22 Dec 2026).
- Commit messages: Conventional Commits style, e.g. `feat(appointments): ...`, `fix(db): ...`,
  `docs(m2): ...`, `test: ...`, `chore(tools): ...`.
- One real merge conflict happened (`app/clinic/__init__.py` when the patient and doctor branches
  were merged) and was resolved. The bugfix branch adds the filtered unique indexes.
- **Honest note:** this history was created on 5 Nov 2026 in one session from the finished code. Each
  commit is attributed to the member who owns that work package. Commit dates are all 5 Nov 2026.
  Davut, Enes and Alper commits use placeholder e-mails (`<name>@team.local`), so GitHub does not
  link them to their accounts. From now on, **every member should commit with their own Git
  identity** (`git config user.name / user.email`) so the M3 audit shows real work.
- Workflow from now on: `git checkout develop && git pull`, create `feature/<topic>`, commit,
  push, open a Pull Request into `develop`. Merge `develop` into `main` at each milestone and tag it
  (`m3-baseline`, `v1.0.0`).

## 8. Milestone 3 status and what is left (16 Dec 2026)

M3 is written: `docs/M3_Milestone3/3.1..3.5`, merged into `docs/Word/M3_Combined_Report.docx`,
presentation `docs/Presentation/CAS_M3_Presentation.pptx`. Added for the SCM audit: CI
(`.github/workflows/ci.yml`, 9 rule tests + coverage gate), PR template with the Definition of Done,
`app/requirements-lock.txt`, `app/.env.example`, `docs/Release_Notes.md`, `tools/scm_audit.py`.
EVM: `python tools/pm_calculations.py --evm` (writes results.md and evm_scurve.png).
Rebuild: `python tools/merge_milestones.py && python tools/build_docx.py`.

Left for the team (manual, on GitHub or Burak's PC):
1. Confirm the draft M3 values listed in section 5 (hours, corrective actions); re-run the scripts if they change.
2. Run the full 33-test suite on Burak's PC before the release tag.
3. Done 22 Dec 2026: M3 branches pushed to GitHub; tags `v0.1.0-alpha` (= m1-baseline), `v0.2.0-beta`
   (= m2-baseline), `v1.0.0` and `m3-baseline` on main. Optional: `python tools/scm_audit.py` to refresh the branch tree.
4. Branch protection on `main` (1 approval + CI), issues from the backlog with labels
   `user-story`, `change-request`, `tech-debt`; replace "[GitHub Projects board link - to be added]".
5. Each member commits with their own Git identity (audit finding F-1).

## 9. Rules for anyone (human or AI) changing this project

1. Keep code, documents and numbers in sync. If you change a feature, update the scope / WBS /
   requirements text that mentions it.
2. Run the tests before every commit: `cd app && python -m unittest discover -s tests -v`.
3. Do not run `init-db` on a database with real data: it deletes all tables.
4. Do not commit the lecture notes, passwords or real patient data (KVKK). Sample data is fake.
5. Work on a branch, never directly on `main`.
6. Update this file (`PROJECT_CONTEXT.md`) when you make a decision that the next person must know.
