# Clinic Appointment System (CAS)

SEN4100 Software Project Management team project, Haliç University.

| Name | Student No | Role |
|---|---|---|
| Burak Demir | 20091000008 | Project Manager, backend |
| Davut Ayfer | 20091000054 | Database, doctor module |
| Enes Küçükkaya | 22091000275 | UI, patient module, dashboard |
| Alper Keskin | 24352525053 | Testing, documentation |

A web application for a small clinic: patients, doctors, departments, appointment
reasons and appointment booking in 30-minute slots with **no double booking**,
login with roles (admin / receptionist) and reports with Excel (CSV) export. Built with **Python + Flask** and
**Microsoft SQL Server (LocalDB)**.

## Folder structure

```
app/                  Source code
  clinic/             Flask application (modules, templates, CSS)
  database/           SQL Server scripts (create_database.sql, schema.sql, seed.sql)
  tests/              33 automated tests (unittest)
PROJECT_CONTEXT.md    Full project context for team members and AI assistants (read first)
docs/
  Change_Requests.md  Scope changes after the M2 baseline (CR-001 ... CR-005)
  M1_Milestone1/      Concept & stakeholders, charter, scope        (Week 4)
  M2_Milestone2/      WBS, CPM/PERT, Gantt & estimation, risks      (Week 7)
  M3_Milestone3/      QA, SCM audit, EVM, final IEEE document, closure (Week 13)
  Presentation/       Oral defense slides (CAS_M3_Presentation.pptx)
  Release_Notes.md    Versions v0.1.0-alpha, v0.2.0-beta, v1.0.0
  figures/            Charts and screenshots (+ results.md with all calculations)
  Word/               The same documents as .docx (with cover page)
tools/
  pm_calculations.py  PERT, CPM, Function Points, COCOMO, risk matrix (+ EVM with --evm) -> figures
  scm_audit.py        Git branch tree picture and commit statistics for the SCM audit
  merge_milestones.py One combined report per milestone (M1, M2, M3)
  build_docx.py       Markdown -> Word converter
```

## How to run

Requirements: Python 3.10+, SQL Server LocalDB (comes with Visual Studio / SSMS),
"ODBC Driver 17 (or 18) for SQL Server".

```bash
cd app
pip install -r requirements.txt
flask --app clinic init-db --seed     # creates database ClinicAppointmentDB on (localdb)\MSSQLLocalDB
flask --app clinic run                # open http://127.0.0.1:5000
```

Demo accounts (from `database/seed.sql`, change them for real use):
`admin` / `Admin123!` (administrator) and `reception` / `Reception123!` (receptionist).

Open the database in SSMS with server name `(localdb)\MSSQLLocalDB` (Windows Authentication).
Another server: set `CLINIC_DB_SERVER` and `CLINIC_DB_NAME` environment variables.

## Online demo (Render.com, free)

The repository has a Render Blueprint (`render.yaml`). It runs the same app on SQLite
(`CLINIC_DB_ENGINE=sqlite`), so no SQL Server is needed on the server.

1. Sign in to https://render.com with GitHub.
2. **New > Blueprint**, choose this repository, branch `main`, then **Apply**.
3. After the build, open the address Render shows (`https://clinic-appointment-system-....onrender.com`).

Notes: the free plan sleeps after 15 minutes without visitors (first open takes about a minute),
and the data goes back to the sample data after every restart or deploy. The demo accounts above
work there too, so anyone with the link can log in: do not enter real patient data.

Run the SQLite version on your own PC:

```powershell
cd app
$env:CLINIC_DB_ENGINE = "sqlite"
flask --app clinic init-db --seed     # creates app/instance/ClinicAppointmentDB.sqlite3
flask --app clinic run
```

## Tests

```bash
cd app
python -m unittest discover -s tests -v
```

The database tests create and delete a separate database `ClinicAppointmentDB_Test`.
With `CLINIC_DB_ENGINE=sqlite` the same 33 tests run on SQLite (CI does this on every push).

## Re-create the PM figures and Word files

```bash
pip install matplotlib python-docx
python tools/pm_calculations.py
python tools/build_docx.py
```
