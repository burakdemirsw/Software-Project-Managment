# Release Notes: Clinic Appointment System

| | |
|---|---|
| **Project** | Clinic Appointment System (CAS) |
| **Course** | SEN4100 Software Project Management, Haliç University |
| **Instructor** | Asst. Prof. M. Fatih Mintaş |
| **Milestone** | Milestone 3 (Week 13) |
| **Version / Date** | 1.0.0 / 16 December 2026 |
| **Team** | Burak Demir (20091000008), Davut Ayfer (20091000054), Enes Küçükkaya (22091000275), Alper Keskin (24352525053) |

We use Semantic Versioning (MAJOR.MINOR.PATCH). Each version is a Git tag on `main`.

## v1.1.0 (online demo, not yet tagged)

- New: the app can also run on SQLite (`CLINIC_DB_ENGINE=sqlite`). SQL Server LocalDB stays the default.
- New: `render.yaml` and `app/requirements-deploy.txt` for a free online demo on Render.com.
- CI: a second job runs all 33 tests on SQLite.

## v1.0.0 (product baseline, Milestone 3, tag `v1.0.0` / `m3-baseline`)

**Closed items**

- US-1..US-12: patients with TC Kimlik check, departments and doctors with working hours, free 30-minute slots, no double booking for doctor or patient (code + filtered UNIQUE indexes), date rules, cancel / complete, list and filter, dashboard, 33 automated tests.
- CR-001 corporate UI and logo; CR-002 login with ADMIN / RECEPTIONIST roles; CR-003 departments and appointment reasons; CR-004 reports with filters and CSV export.
- DEF-1 double booking possible with two users at the same moment (fixed in the database).
- M3 tooling: CI workflow (rule tests + coverage gate), pull request template with Definition of Done, `requirements-lock.txt`, `.env.example`, EVM report and SCM audit scripts.

**Known limitations**

- CR-005 (separate appointment status structure) is deferred; statuses are BOOKED / COMPLETED / CANCELLED.
- `init-db` deletes all tables; there is no migration tool and no backup job yet.
- Demo accounts `admin` / `reception` must get new passwords before real use.
- CI runs only the 9 rule tests; the 24 database tests run on a Windows PC with SQL Server LocalDB.
- No online self-booking, SMS / e-mail, payments or medical records (out of scope).

## v0.2.0-beta (design baseline, Milestone 2, tags `v0.2.0-beta` / `m2-baseline`)

- M2 documents (WBS, CPM/PERT, Gantt, estimation, risk register) and the first code increment: patients, doctors, booking, dashboard, 19 tests.

## v0.1.0-alpha (functional baseline, Milestone 1, tags `v0.1.0-alpha` / `m1-baseline`)

- M1 documents: concept proposal and stakeholder analysis, charter, scope statement with assumptions and constraints.
