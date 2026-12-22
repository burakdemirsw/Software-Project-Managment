# Milestone 3 Report: Execution, Quality, Control and Closure

| | |
|---|---|
| **Project** | Clinic Appointment System (CAS) |
| **Course** | SEN4100 Software Project Management, Haliç University |
| **Instructor** | Asst. Prof. M. Fatih Mintaş |
| **Milestone** | Milestone 3 (Week 13) |
| **Version / Date** | 1.0 / 16 December 2026 |
| **Team** | Burak Demir (20091000008), Davut Ayfer (20091000054), Enes Küçükkaya (22091000275), Alper Keskin (24352525053) |

This report contains all Milestone 3 deliverables of the Clinic Appointment System project: quality assurance and testing, the software configuration management (SCM) audit with change control, the earned value management (EVM) report, the final project documentation in IEEE format, and the risk audit, project closure and retrospective. All numbers come from tools/pm_calculations.py and tools/scm_audit.py.

**Revision history**

| Version | Date | Change |
|---|---|---|
| 1.0 | 16 Dec 2026 | Milestone 3 deliverables: QA and test report, SCM audit with Git branch tree, EVM report, final IEEE documentation, risk audit, closure, retrospective and oral defense plan. |

## How this report covers the course requirements

| Course requirement (syllabus and lecture notes) | Where in this report |
|---|---|
| Software Configuration Management Audit (Git branch tree) (syllabus) | Chapter 3.2 |
| Earned Value Management (EVM) Performance Tracking Report (syllabus) | Chapter 3.3 |
| Comprehensive Final Project Documentation (IEEE format) (syllabus) | Chapter 3.4 |
| Live Team Oral Defense & Project Management Retrospective (syllabus) | Chapter 3.5 sections 6-7; presentation file |
| Written Definition of Done on the board / repository (Week 7) | Chapter 3.1 section 2; .github/pull_request_template.md |
| ISO/IEC 25010 profile: top 3 quality attributes, each with a measurable NFR test (Week 7) | Chapter 3.1 section 3 |
| Technical debt backlog with a tech-debt label (Week 7) | Chapter 3.1 section 7 |
| Branch protection on main, every change through a PR linked to an issue (Week 8) | Chapter 3.2 sections 8-9 (findings F-2..F-4 and actions) |
| Semantic release tags (v0.1.0-alpha, v0.2.0-beta, v1.0.0) with release notes (Week 8) | Chapter 3.2 section 3; docs/Release_Notes.md |
| Reproducible setup: dependency lock file, .env.example (Week 8) | Chapter 3.2 section 7 |
| Change control log with 2-3 changes, impact evaluation and CCB decision (Week 8) | Chapter 3.2 section 6; docs/Change_Requests.md |
| Baseline and status snapshot: PV, EV, AC at a clear checkpoint (Week 9) | Chapter 3.3 sections 2-3 |
| Variance and trend reporting: SV, CV, SPI, CPI, velocity, root causes (Week 9) | Chapter 3.3 sections 4, 5, 7 |
| Corrective action log (Week 9) | Chapter 3.3 section 6 |
| Baseline vs actual comparison with change requests and schedule shifts (Week 10) | Chapter 3.5 section 4; Chapter 3.3 section 8 |
| Quality and risk summary: test results, known issues, how top risks played out (Week 10) | Chapter 3.5 sections 2-3; Chapter 3.1 section 5 |
| Team post-mortem: 3 honest lessons (worked well, bottleneck, do differently) (Week 10) | Chapter 3.5 section 6 |

# 3.1 Quality Assurance and Test Report


## 1. Purpose

This document shows how we made sure the Clinic Appointment System has good quality. It covers our quality rules (Definition of Done), the three most important quality attributes (ISO/IEC 25010), the test strategy and results, quality metrics (defect density, DRE) and our technical debt list.

Three words we use:

- **Quality Assurance (QA)** is about the *process*: rules that stop defects before they are made (reviews, standards, Definition of Done).
- **Quality Control (QC)** is about the *product*: checks that find defects in what we built.
- **Testing** is one QC activity: we run the software to find defects.

QA owner: Alper Keskin (testing and quality). Every member tests their own module.

## 2. Definition of Done (DoD)

The **Definition of Done** is a written checklist. A backlog item is "done" only when every point is true. We use the same list as the Done rule of the EVM report (document 3.3): an activity earns its value only when it meets the DoD (0/100 rule).

| # | DoD rule | How we check it |
|---|---|---|
| 1 | The code runs without errors (`flask --app clinic run`) | Developer, before the pull request |
| 2 | All automated tests pass (33 of 33) | `python -m unittest discover -s tests -v`; CI runs the rule tests on every push |
| 3 | New business rules have at least one unit test; line coverage of the rule module `scheduling.py` is at least 70% | `coverage run` (measured: 98%, see section 5) |
| 4 | At least one other member reviewed the pull request | Pull request template checklist |
| 5 | No real patient data, passwords or secrets in the commit (KVKK) | Reviewer checks; only `seed.sql` fake data |
| 6 | Documents that mention the feature are updated (SRS, WBS, change log) | Reviewer checks |
| 7 | The work is merged into `develop` with `--no-ff` from a `feature/*`, `bugfix/*` or `test/*` branch | Git history (document 3.2) |

The DoD is written in the repository in `.github/pull_request_template.md`, so it appears on every pull request, and in `docs/backlog/README.md` for the GitHub Projects board.

## 3. ISO/IEC 25010 quality profile

ISO/IEC 25010 lists eight product quality characteristics. We chose the **three most important** for a clinic appointment system and gave each one a **measurable** test case.

| Quality characteristic | Why it matters for CAS | Measurable NFR test case | Target | Result |
|---|---|---|---|---|
| **Reliability** (data integrity / fault tolerance) | Two patients in the same doctor slot is the worst failure for a clinic. | QT-1: Try to insert a second BOOKED appointment for the same doctor and time directly in SQL Server (bypassing the code). Tests `test_unique_index_protects_database`, `test_doctor_double_booking_rejected`, `test_patient_double_booking_rejected`. | 0 double bookings accepted | 0 accepted, 3 of 3 tests pass |
| **Security** (confidentiality, authenticity) | The system stores names and TC Kimlik numbers (KVKK). | QT-2: Open every page without login; log in with a wrong password; open admin pages as a receptionist; check how passwords are stored. Tests in `AuthTest` (7 tests). | 100% of pages need login; 0 plain-text passwords; 0 admin pages open for receptionist | All met, 7 of 7 tests pass |
| **Usability** (operability) | A receptionist must book fast while the patient waits. | QT-3: Count the user actions (clicks, selections, typing) for one booking from the dashboard, by walkthrough of `appointments/form.html`. Only free slots are shown, so no booking fails because of a taken slot. | At most 15 actions | 13 actions (menu, New, patient, doctor, reason, date, time, Book) |

## 4. Test strategy

We follow the **testing pyramid**: many fast unit tests at the bottom, fewer integration tests in the middle and a few manual end-to-end checks at the top.

| Level | What is tested | Tool | Number |
|---|---|---|---|
| Unit tests | Pure business rules in `scheduling.py` (slots, past/weekend/hours, utilization, TC Kimlik checksum). No database. | `unittest` | 9 |
| Integration tests | Code + SQL Server test database `ClinicAppointmentDB_Test`: booking, double booking, unique indexes, foreign keys, reasons per department | `unittest` + `pyodbc` | 8 |
| Web / system tests | Flask test client: login and roles, master data, all pages load, add patient, slots API, reports and CSV | Flask test client | 16 |
| Manual end-to-end | Demo script in document 3.5 (book, cancel, complete, report, CSV in Excel) | By hand, two members | 1 run per release |
| **Total automated** | | | **33** |

**Black-box and white-box.** Most tests are **black-box**: they use the inputs and outputs from the SRS (for example "a booking on Saturday is rejected"). We used **boundary values** for times (start hour, last slot, 90 days ahead). The unit tests for `scheduling.py` are also **white-box**: we checked that every branch of the rule functions is run (coverage 98%).

**Verification and validation.** *Verification* ("did we build the product right?") is done by tests and code reviews. *Validation* ("did we build the right product?") is done by the sprint demos at the end of Weeks 5, 7 and 9 and the final demo.

**Static QA.** Every pull request gets a peer review (walkthrough style, not a formal Fagan inspection, because the team is small). The SQL scripts and the booking module were reviewed by two members, because they are on the critical path and carry risk R4.

## 5. Test results

| Run | Date | Environment | Result |
|---|---|---|---|
| Full suite (33 tests) | 8 Nov 2026 | Burak's PC, Windows, SQL Server LocalDB | 33 passed, 0 failed |
| Rule tests (9 tests) + coverage | 16 Dec 2026 | Linux, Python 3.13, no database | 9 passed; `scheduling.py` line coverage 98% (40 of 41 lines) |
| Full suite before the final release | Week 12 | Burak's PC | Re-run before tag `v1.0.0` (DoD rule 2) |

Requirement coverage: every Must requirement has at least one automated test (traceability matrix in document 3.4, section 4). FR-8 "complete an appointment" and FR-9 "filter the list" are checked in the manual demo script.

Why not 100% coverage? High coverage does not mean no bugs. Unit tests do not find wrong requirements, problems between modules, or performance and usability problems. That is why we also have integration tests, the database constraints and manual validation.

## 6. Quality metrics

**Defect log.** A defect is counted when a fault is found in code that was already merged or under review. Members add any other defect they fixed to this table before the final submission.

| ID | Found in | Found by | Description | Fix | Status |
|---|---|---|---|---|---|
| DEF-1 | Design review of booking (activity H) | Peer review | Double booking was only checked in Python. Two users saving at the same moment could both pass the check. | `bugfix/double-booking-index`: filtered UNIQUE indexes in SQL Server | Closed |
| DEF-2 | Merge of patient and doctor modules | Git merge | Merge conflict in `app/clinic/__init__.py` (both branches registered a blueprint) | Resolved by hand, tests re-run | Closed |

**Defect density (DD)** = confirmed defects / size. Size = 1.93 KLOC measured (1,933 non-blank lines). DD = 2 / 1.93 = **1.04 defects per KLOC**.

**Defect Removal Efficiency (DRE)** = E / (E + D) x 100%, where E = defects found before delivery and D = defects found by users after delivery. E = 2. D = 0 so far, so DRE = **100% (provisional)**. D can only be measured in the warranty window after handover (90 days). This is open item Q-1 in the closure report (document 3.5).

**Cost of Quality (CoQ).** Most of our quality cost was **prevention and appraisal** (DoD, reviews, 33 tests, about 56 h in activity J), not failure cost. DEF-1 was found in review, before release. A double booking found by a real clinic would have cost much more (wrong patient lists, lost trust).

## 7. Technical debt

**Technical debt** is the future cost of a quick solution we chose today. The *principal* is the effort to fix it; the *interest* is the extra effort we pay every time we work around it. We keep these items visible as GitHub issues with the label `tech-debt`.

| ID | Debt item | Type (Fowler quadrant) | Principal (h) | Plan |
|---|---|---|---|---|
| TD-1 | Appointment status is a text column (BOOKED / COMPLETED / CANCELLED), not a status table. CR-005 is on hold. | Deliberate, prudent | 10 | Future release, only after CCB approval of CR-005 |
| TD-2 | No database migration tool: `init-db` drops and recreates tables | Deliberate, prudent | 8 | Add versioned SQL scripts before real use |
| TD-3 | CI runs only the 9 rule tests; the 24 database tests need SQL Server and run only on a member's PC | Deliberate, prudent | 6 | Add a SQL Server container to the CI job |
| TD-4 | Demo passwords and default secret key in the repository (only for the demo) | Deliberate, prudent | 2 | Documented in `.env.example`; change before any real use |
| TD-5 | Some SQL is written inside route functions (no repository layer) | Inadvertent, prudent | 12 | Refactor when the next module is added |

**Technical Debt Ratio (TDR)** = remediation cost / development cost = 38 h / 588 h = **6.5%**. This is a little above the "Grade A" level of 5%, mainly because of TD-5 and TD-1. It is acceptable for a first version, and the items are listed and owned.

# 3.2 Software Configuration Management (SCM) Audit and Change Control


## 1. Purpose

**Software Configuration Management (SCM)** controls *what* is in the product, *which version* it is, and *who changed what and why*. This document is our SCM audit: it lists our configuration items and baselines, shows the Git branch tree, checks our practice against our own rules, and reports the findings and the actions we took.

Repository: https://github.com/burakdemirsw/Software-Project-Managment. All data in sections 4 and 5 comes from `tools/scm_audit.py`, which reads the Git history (`git log --graph --all`, `git shortlog`).

## 2. Software Configuration Items (SCIs)

A **Software Configuration Item (SCI)** is any work product that we put under version control and change only in a controlled way.

| Group | SCIs | Location in the repository |
|---|---|---|
| Management and planning | Concept proposal, charter, scope, WBS, CPM/PERT, Gantt, estimation, risk register, change request log, EVM report | `docs/M1_Milestone1`, `docs/M2_Milestone2`, `docs/M3_Milestone3`, `docs/Change_Requests.md` |
| Engineering specifications | Requirements (FR/NFR), database design | `docs/M1_Milestone1/1.3_...`, `docs/M3_Milestone3/3.4_...`, `app/database/schema.sql` |
| Construction | Python source, HTML templates, CSS, SQL scripts, build tools | `app/clinic/`, `app/database/`, `tools/` |
| Verification and operations | 33 automated tests, CI workflow, dependency lists, environment template, release notes | `app/tests/`, `.github/workflows/ci.yml`, `app/requirements*.txt`, `app/.env.example`, `docs/Release_Notes.md` |

Not under version control on purpose: lecture notes (instructor material, in `.gitignore`), real databases, passwords and real patient data (KVKK).

## 3. Baselines and versions

A **baseline** is a reviewed and approved version of SCIs. After a baseline, any change must go through change control (the "Baseline Golden Rule"). We mark baselines with Git tags and use **Semantic Versioning** (MAJOR.MINOR.PATCH).

| Baseline type | What it contains | Git tag | SemVer | Date |
|---|---|---|---|---|
| Functional baseline | M1 documents: approved requirements and scope | `m1-baseline` | v0.1.0-alpha | Week 4 |
| Allocated / design baseline | M2 documents + database design + first code increment | `m2-baseline` | v0.2.0-beta | Week 7 |
| Product baseline | Tested system after CR-001..CR-004 + all M3 documents | `m3-baseline` | **v1.0.0** | Week 12 |

The SemVer tags `v0.1.0-alpha` and `v0.2.0-beta` are added on the same commits as the old `m1-baseline` and `m2-baseline` tags, so both names work. `v1.0.0` and `m3-baseline` were created on `main` after the final merge on 22 December 2026 (commands in section 8). Each version has release notes in `docs/Release_Notes.md` (closed items and known limitations).

## 4. Branching model and branch tree

We use **GitFlow-light**:

- `main`: only baselines and releases. Every merge into `main` is a milestone.
- `develop`: the integration branch.
- `feature/*`, `bugfix/*`, `test/*`, `chore/*`, `docs/*`: one short branch per work package or change, merged into `develop` with `--no-ff` so the history shows each branch.

Why not trunk-based development? Trunk-based development fits teams that deploy many times a day with strong CI and feature flags. We deliver a few baselines per term with fixed milestone dates, so a separate `main` for baselines is simpler and safer.

![Figure 3.2-1: Git branch tree (git log --graph --all --decorate --oneline)](figures/git_branch_tree.png)

**Branches (remote):**

| Type | Count | Branches |
|---|---|---|
| main / develop | 2 | main, develop |
| feature | 8 | m1-docs, database, patient-module, doctor-module, appointment-booking, dashboard, m2-docs, login-departments-reasons |
| bugfix | 1 | double-booking-index |
| test | 1 | unit-tests |
| chore | 2 | word-export, ai-context |
| docs | 3 (+1 for M3) | alignment-m1-m2, m1-m2-separate-reports, halic-logo (+ m3-closure) |

**Commits per member** (without merge commits, before the M3 branch):

| Member | Commits | Share |
|---|---|---|
| Burak Demir | 19 | 70% |
| Enes Küçükkaya | 3 | 11% |
| Davut Ayfer | 3 | 11% |
| Alper Keskin | 2 | 7% |
| **Total** | **27** | 100% |

Merge commits: 21. Commit types (Conventional Commits): feat 13, docs 8, chore 3, test 2, fix 1.

## 5. Configuration Status Accounting (CSA)

**CSA** means we can always answer: what changed, when, who did it and who approved it.

- Every commit message follows Conventional Commits (`feat(appointments): ...`, `fix(db): ...`) and names the change request when there is one (for example `(CR-002)`).
- The change request log `docs/Change_Requests.md` links each CR to its branch and commits.
- Every backlog item has a WBS code (`docs/backlog/Product_Backlog.csv`), so a commit can be traced to a work package.

## 6. Change control

Our **Change Control Board (CCB)** is the project manager (chair), the module owner of the change, and the QA member. The instructor is asked for any change to a submitted milestone. We follow the six steps of the change control lifecycle:

| Step | What we do | Example: CR-002 Login with roles |
|---|---|---|
| 1. Change request submitted | Written in `docs/Change_Requests.md` with reason | Clinic needs user accounts (5 Nov) |
| 2. Impact analysis | Scope, schedule (critical path?), cost (hours), risk and quality | 16 h; not on the critical path at that time; lowers privacy risk R8 |
| 3. CCB decision | Approve, reject or defer | Approved (5 Nov) |
| 4. Implementation | On its own branch | `feature/login-departments-reasons` |
| 5. Verification | Tests and review before merge | 7 new auth tests, 33 of 33 pass |
| 6. New baseline and CSA update | Merge, update documents and log | Merged to `develop` and `main`; scope, WBS and risk documents updated |

**Change request log (summary):**

| CR | Change | Effort | Decision |
|---|---|---|---|
| CR-001 | Corporate user interface and logo | 12 h | Approved |
| CR-002 | Login with ADMIN / RECEPTIONIST roles | 16 h | Approved |
| CR-003 | Department and appointment reason screens | 12 h | Approved |
| CR-004 | Reports with filters and CSV export | 14 h | Approved |
| CR-005 | Separate structure for appointment statuses | not estimated | **Deferred** (on hold; only 2 h reserve left) |

The approved changes used 54 h of the 56 h management reserve. The 560 h baseline was not changed.

## 7. Reproducible setup

Anyone (teammate or evaluator) can build the same version:

| Item | File |
|---|---|
| Direct dependencies | `app/requirements.txt` (Flask >= 3.0, pyodbc >= 5.0) |
| Exact tested versions (lock file) | `app/requirements-lock.txt` |
| Environment variables template | `app/.env.example` (server, database name, secret key) |
| Database from zero | `app/database/create_database.sql`, `schema.sql`, `seed.sql` (`flask --app clinic init-db --seed`) |
| Editor settings | `.vscode/` (run, test and init-db tasks) |
| Continuous integration | `.github/workflows/ci.yml`: on every push and pull request, installs the locked dependencies, compiles all Python files and runs the 9 rule tests |

## 8. Configuration audit (FCA and PCA)

Before the final release we did two audits:

- **Functional Configuration Audit (FCA):** does the product do what the approved requirements say, and is it tested?
- **Physical Configuration Audit (PCA):** is the release package complete and consistent (code, scripts, documents, tag, release notes)?

| # | Check | Type | Result |
|---|---|---|---|
| 1 | Every Must requirement (FR-1..FR-8, NFR-1, NFR-4) has a passing test or a demo step (traceability matrix, 3.4 section 4) | FCA | Pass |
| 2 | All 33 automated tests pass on the release commit | FCA | Pass (8 Nov full run; re-run before `v1.0.0`) |
| 3 | Approved CRs CR-001..CR-004 are implemented and tested; CR-005 is not in the code | FCA | Pass |
| 4 | Database scripts in Git create the full schema and sample data | PCA | Pass |
| 5 | Documents M1, M2, M3 and their Word files are in `docs/` and match the code version | PCA | Pass |
| 6 | Release notes list closed items and known limitations | PCA | Pass (`docs/Release_Notes.md`) |
| 7 | Baselines are tagged | PCA | Pass: `m1-baseline` = `v0.1.0-alpha`, `m2-baseline` = `v0.2.0-beta`, `m3-baseline` = `v1.0.0` on `main` (22 Dec) |
| 8 | No secrets or real personal data in the repository | PCA | Pass (only demo accounts, documented as TD-4) |
| 9 | Each member commits with their own Git identity | Process | **Finding F-1** |
| 10 | Work enters `develop` and `main` through reviewed pull requests | Process | **Finding F-2** |
| 11 | `main` is protected against direct pushes | Process | **Finding F-3** |
| 12 | Commits and pull requests are linked to issue IDs | Process | **Finding F-4** |

## 9. Findings and corrective actions

We report the findings honestly, because an audit is useful only when it shows the real state.

| ID | Finding | Root cause | Corrective action | Owner |
|---|---|---|---|---|
| F-1 | 70% of commits come from one person. Three members committed with placeholder e-mails (`@team.local`), so GitHub does not link the commits to their accounts. | The repository history was rebuilt from the finished code in one session on 5 Nov; each commit was assigned to the owner of the work package. | Each member sets `git config user.name/user.email` to their own GitHub account; the M3 work is committed by the members themselves. The audit will be re-run with `tools/scm_audit.py`. | Burak Demir |
| F-2 | Branches were merged with local `git merge --no-ff`, not through GitHub pull requests, so reviews are not recorded on GitHub. | Fast work before the M2 deadline. | From M3 on, every change goes through a pull request with the DoD checklist (`.github/pull_request_template.md`) and one approval. | Alper Keskin |
| F-3 | `main` has no branch protection rule. | Not set up at project start. | Enable: Settings -> Branches -> Add rule for `main`: "Require a pull request before merging", 1 approval, "Require status checks" (CI). | Burak Demir |
| F-4 | Commits name CR numbers but not GitHub issue numbers; the GitHub Projects board was not created. | The backlog was kept in a CSV file. | Create issues from `docs/backlog/Product_Backlog.csv` (labels `user-story`, `change-request`, `tech-debt`) and write `Closes #n` in pull requests. | Enes Küçükkaya |
| F-5 | Dependencies were not locked; no environment template; no CI. | Not needed while one PC was used. | Fixed in M3: `requirements-lock.txt`, `.env.example`, `ci.yml`. | Davut Ayfer |

Release commands for the product baseline (run by the project manager after the last pull request was merged; done on 22 December 2026):

```
git checkout main && git pull
git tag -a v0.1.0-alpha m1-baseline^{} -m "Functional baseline (M1)"
git tag -a v0.2.0-beta m2-baseline^{} -m "Design baseline (M2)"
git tag -a v1.0.0 -m "Product baseline: Clinic Appointment System 1.0 (M3)"
git tag -a m3-baseline -m "Milestone 3 baseline (Week 13)"
git push origin --tags
python tools/scm_audit.py
```

# 3.3 Earned Value Management (EVM) Performance Report


## 1. Purpose

**Earned Value Management (EVM)** tells us, with numbers, if the project is on time and on budget. It joins scope, time and cost in one view. This report gives the status at a fixed checkpoint, explains the variances, shows the forecast and lists the corrective actions we took.

All numbers come from `tools/pm_calculations.py --evm` (results in `docs/figures/results.md`).

## 2. Baseline and status date

| Item | Value |
|---|---|
| Performance baseline | 12 CPM activities A..L from the M2 schedule (document 2.2), 560 person-hours |
| Cost unit | 1 person-hour = 150 TL (notional), so **BAC = 560 h x 150 TL = 84,000 TL** |
| Status date (data date) | End of Week 10 = working day 50 = **Friday 4 December 2026** |
| Planned finish | Working day 55.17 (PERT); deadline working day 60 (18 Dec 2026) |
| Change requests | CR-001..CR-004 (54 h) were paid from the management reserve. They are **outside** BAC and tracked separately (section 7). |

Three basic values:

- **PV (Planned Value):** budget of the work that *should* be done by the status date.
- **EV (Earned Value):** budget of the work that *is really* done and verified by the status date.
- **AC (Actual Cost):** what the done work *really* cost (actual hours x 150 TL).

**Earning rule.** A finished activity earns 100% only when it meets the Definition of Done (document 3.1, section 2), so it is the **0/100 rule** for finished work. The two open activities use **weighted sub-deliverables**: J (testing) = 33 of about 41 planned tests written and passing = 80%; K (final documentation) = drafts of 3.1 and 3.2 out of five documents = 30%. Actual hours are the hours each member reported for the activity (baseline work only).

## 3. Status at the end of Week 10

| ID | Activity | Budget (TL) | % complete | PV (TL) | EV (TL) | AC (TL) |
|---|---|---|---|---|---|---|
| A | Project initiation & concept proposal | 4,500 | 100% | 4,500 | 4,500 | 4,800 |
| B | Requirements & stakeholder analysis | 7,500 | 100% | 7,500 | 7,500 | 8,250 |
| C | Project planning (WBS, schedule, cost, risk) | 6,750 | 100% | 6,750 | 6,750 | 6,000 |
| D | System & UI design | 7,500 | 100% | 7,500 | 7,500 | 7,800 |
| E | Database design & implementation | 6,750 | 100% | 6,750 | 6,750 | 7,500 |
| F | Patient module | 9,000 | 100% | 9,000 | 9,000 | 9,900 |
| G | Doctor & schedule module | 6,750 | 100% | 6,750 | 6,750 | 6,600 |
| H | Appointment booking module | 12,000 | 100% | 12,000 | 12,000 | 13,200 |
| I | Reports & dashboard | 4,500 | 100% | 4,500 | 4,500 | 4,800 |
| J | Testing & bug fixing | 8,250 | 80% | 8,250 | 6,600 | 6,900 |
| K | Final documentation (IEEE) | 6,750 | 30% | 4,561 | 2,025 | 2,100 |
| L | Retrospective & presentation | 3,750 | 0% | 0 | 0 | 0 |
| | **Total** | **84,000** | | **78,061** | **73,875** | **77,850** |

## 4. Variances and performance indices

| Metric | Formula | Value | Meaning |
|---|---|---|---|
| Schedule Variance | SV = EV - PV | **-4,186 TL** | A little behind schedule (about 28 h of work) |
| Cost Variance | CV = EV - AC | **-3,975 TL** | A little over budget (about 27 h) |
| Schedule Performance Index | SPI = EV / PV | **0.946** | We did 94.6% of the planned work |
| Cost Performance Index | CPI = EV / AC | **0.949** | Each 1 TL spent gave 0.95 TL of planned value |
| Estimate at Completion | EAC = BAC / CPI | **88,520 TL** | Expected final cost if the CPI stays the same |
| Estimate to Complete | ETC = EAC - AC | **10,670 TL** | Cost of the remaining work |
| Variance at Completion | VAC = BAC - EAC | **-4,520 TL** | Expected overrun of about 30 h (5.4%) |
| To-Complete Performance Index | TCPI = (BAC - EV) / (BAC - AC) | **1.646** | Needed efficiency to still finish within BAC |
| Forecast duration | 55.17 / SPI | **58.3 working days** | Still before the deadline of 60 days |

Our charter KPIs (document 1.2, objectives O5 and O6) are SPI >= 0.90 and CPI >= 0.90. **Both KPIs are met** (0.946 and 0.949), but both are below 1.00, so we watched them closely.

![Figure 3.3-1: EVM S-curve with PV, EV, AC and the EAC forecast](figures/evm_scurve.png)

## 5. Interpretation

**Schedule.** SPI < 1 does not always mean the project will be late. We must also look at the **critical path** (document 2.2). At the status date, the only unfinished work is J (testing) and K (documentation). **Both are on the critical path** (A-B-D-F-H-J-K-L). So the delay is real for the finish date: the forecast moves from 55.2 to 58.3 working days. We still have about 1.7 days of buffer before the 60-day deadline. The PERT probability of finishing on time was 95.3%; this buffer is now smaller.

**Cost.** CPI 0.95 means a 5% overrun. With TCPI = 1.65, we would need to work 65% more efficiently than before to finish within 84,000 TL. That is **not realistic**. The honest forecast is EAC of about 88,500 TL (590 h). The extra 30 h can come only from the team's own time; the 56 h management reserve is almost used (54 h by change requests, 2 h left). So we did not promise to "work harder" - we took the actions in section 6.

**Root causes of the variances:**

1. **Scope change.** In Week 6 four change requests (54 h) were approved. They were done in Sprint 3 and took time that was planned for testing (J). So J and K started late.
2. **Estimation error in the coding activities.** B, E, F and H each took about 10% more than planned (learning Flask and pyodbc, risk R5; the double booking fix DEF-1).
3. **Tooling setup.** The Word export and SQL Server LocalDB setup on different laptops (risk R11) took time that was not in any work package.

## 6. Corrective action log

| # | Date | Trigger (what we saw) | Action | Type | Result |
|---|---|---|---|---|---|
| CA-1 | 8 Nov (Week 6) | 54 of 56 reserve hours used by CR-001..004 | **Scope freeze**: no new feature without a CCB decision; CR-005 deferred | Preventive | No new scope after Week 6 |
| CA-2 | 27 Nov (Week 9) | Testing J behind plan, on the critical path | Moved Burak (PM) to testing for 2 weeks; pair testing with Alper. Reports module I was not on the critical path, so it was not changed. | Corrective (re-allocation to critical path) | J at 80% by Week 10, 33 tests |
| CA-3 | 4 Dec (Week 10) | SPI 0.946, CPI 0.949, TCPI 1.65 | Accept a small overrun instead of cutting quality; about 1 extra hour per person per week in Weeks 11-12; start K (documents) in parallel with the end of J (fast-tracking, small rework risk accepted) | Corrective | Forecast finish 58.3 days, before the deadline |
| CA-4 | 4 Dec (Week 10) | Actual hours were collected only at the end of each sprint | Hours now recorded every week per activity in `tools/pm_calculations.py` (STATUS) | Preventive (process) | Earlier warning next time |

## 7. Agile view: story points

The Scrum part of our hybrid model (sprints in Weeks 4-9) is tracked with story points. We use the same 0/100 rule: a story counts only when it is done.

| Sprint | Planned points | Done points | Done / planned |
|---|---|---|---|
| Sprint 1 (W4-5) | 17 | 17 | 100% |
| Sprint 2 (W6-7) | 16 | 16 | 100% |
| Sprint 3 (W8-9) | 32 (16 + 16 from CR-001..004) | 24 | 75% |
| **Total** | **65** | **57** | **88%** |

Velocity was steady (17, 16) until the change requests doubled the Sprint 3 load. The only story not done in Sprint 3 was US-12 (automated tests, 8 points), which was finished in Week 11. This matches the EVM result: the delay is in testing, and the cause is the added scope.

## 8. Final result at closure (baseline vs actual)

| ID | Activity | Planned h | Actual h | Variance |
|---|---|---|---|---|
| A | Project initiation & concept proposal | 30 | 32 | +2 |
| B | Requirements & stakeholder analysis | 50 | 55 | +5 |
| C | Project planning | 45 | 40 | -5 |
| D | System & UI design | 50 | 52 | +2 |
| E | Database design & implementation | 45 | 50 | +5 |
| F | Patient module | 60 | 66 | +6 |
| G | Doctor & schedule module | 45 | 44 | -1 |
| H | Appointment booking module | 80 | 88 | +8 |
| I | Reports & dashboard | 30 | 32 | +2 |
| J | Testing & bug fixing | 55 | 56 | +1 |
| K | Final documentation (IEEE) | 45 | 48 | +3 |
| L | Retrospective & presentation | 25 | 25 | 0 |
| | **Baseline work** | **560** | **588** | **+28 (+5.0%)** |
| | Change requests CR-001..004 (reserve) | 0 | 54 | +54 |
| | **All work** | **560** | **642** | **+82 (+14.6%)** |

- Final CPI for the baseline work = 560 / 588 = **0.952** (final cost 88,200 TL vs BAC 84,000 TL). The forecast in Week 10 (EAC 88,520 TL) was very close to the real result, so the EVM forecast was useful.
- All work (642 h) is 26 h above the approved ceiling of 616 h (560 h + 10% reserve). The cause is the approved scope growth (CR-001..004), not the original plan: without the change requests the project would be 28 h (5%) over.
- The schedule deadline (18 Dec 2026) was met.

# 3.4 Final Project Documentation (IEEE format)


## 1. About this document

This is the final technical and management documentation of the Clinic Appointment System, version 1.0. It follows the structure of two IEEE standards:

- **IEEE 1058 (Software Project Management Plan, SPMP)** for the management part (sections 2 and 7). The detailed plans are in M1 and M2; this document gives the final state and points to them.
- **IEEE 29148 / IEEE 830 (Software Requirements Specification, SRS)** for the requirements (section 3), plus a short design description (section 5), test summary (section 4), installation guide and user guide (sections 6 and 8).

| IEEE section | Where |
|---|---|
| SPMP 1 Overview (purpose, scope, deliverables) | Section 2; M1 charter (1.2) |
| SPMP 2 References and definitions | Section 9 |
| SPMP 3 Project organization (roles) | Section 2.3 |
| SPMP 4 Managerial process (estimates, schedule, risk, control) | M2 (2.1-2.4); EVM 3.3; risk audit 3.5 |
| SPMP 5 Technical process (methods, tools) | Sections 2.4 and 5 |
| SPMP 6 Supporting processes (SCM, QA, V&V) | Documents 3.1 and 3.2 |
| SRS 1-3 Introduction, overall description, specific requirements | Section 3 |
| Design description | Section 5 |
| Verification (traceability) | Section 4 |

## 2. Project overview (SPMP)

### 2.1 Purpose and scope

CAS is a web application for a small private clinic. Receptionists register patients and book appointments in 30-minute slots. The system blocks double booking. The clinic manager sees a dashboard and reports. It replaces paper and Excel lists that caused double bookings and lost appointments (problem statement in M1, document 1.1).

**In scope (version 1.0):** patients, departments, doctors with working hours, appointment reasons, booking with slot rules, cancel and complete, dashboard, reports with CSV export, login with two roles.

**Out of scope:** online self-booking by patients, SMS / e-mail reminders, payments, medical records, mobile app, cloud hosting.

### 2.2 Deliverables

| Deliverable | Milestone | Status |
|---|---|---|
| Concept proposal and stakeholder analysis, charter, scope | M1 (Week 4) | Delivered |
| WBS and dictionary, CPM/PERT, Gantt and estimation, risk register, change log | M2 (Week 7) | Delivered |
| Working software v1.0 + database scripts + 33 tests | M3 | Delivered (`main`, tag `v1.0.0`) |
| QA report, SCM audit, EVM report, this document, closure and retrospective | M3 (Week 13) | Delivered |
| Oral defense with live demo | Week 13 | Presentation file `CAS_M3_Presentation.pptx` |

### 2.3 Organization

| Member | Role | Main work packages |
|---|---|---|
| Burak Demir | Project Manager, CCB chair, backend | Charter, planning, booking module (H), EVM |
| Davut Ayfer | Database designer, doctor module | Database (E), doctor module (G), backups |
| Enes Küçükkaya | UI designer, patient module, dashboard | UI design (D), patient module (F), reports (I) |
| Alper Keskin | Testing, quality and documentation | Tests (J), final documentation (K), QA audit |

### 2.4 Process model and tools

Hybrid "Water-Scrum-Fall": plan-driven start (Weeks 1-3), three two-week Scrum sprints (Weeks 4-9), plan-driven closing (Weeks 10-13). Tools: Python 3 + Flask 3, SQL Server LocalDB, Git + GitHub (GitFlow-light), VS Code, Python `unittest`, `tools/pm_calculations.py` for all project numbers.

## 3. Software Requirements Specification (SRS)

### 3.1 Users

| User | Role in the system | Needs |
|---|---|---|
| Receptionist | `RECEPTIONIST` | Register patients, book / cancel / complete appointments fast |
| Clinic manager / administrator | `ADMIN` | Manage users, departments, doctors, reasons; see dashboard and reports |
| Doctor | (no login in v1.0) | Gets a correct daily list from the receptionist |

### 3.2 Functional requirements

| ID | Requirement | Priority | Change |
|---|---|---|---|
| FR-1 | Add, edit, search and delete patients (delete only without appointments) | Must | |
| FR-2 | Check the Turkish national ID (TC Kimlik No) with its checksum | Must | |
| FR-3 | Manage departments and doctors with working hours | Must | Department screens by CR-003 |
| FR-4 | Show only free 30-minute slots inside the doctor's hours | Must | |
| FR-5 | Block double booking for a doctor | Must | |
| FR-6 | Block double booking for a patient | Must | |
| FR-7 | Reject bookings in the past, on weekends, outside hours or more than 90 days ahead | Must | |
| FR-8 | Status BOOKED -> COMPLETED or CANCELLED; a cancelled slot can be booked again | Must | |
| FR-9 | List and filter appointments by date, doctor and status | Should | |
| FR-10 | Dashboard: patients, appointments today, cancellation rate, doctor utilization | Should | |
| FR-11 | Load free slots without page reload (JSON API) | Could | |
| FR-13 | Login; roles ADMIN and RECEPTIONIST; user management; password change | Should | CR-002 |
| FR-14 | Appointment reasons (general or per department) and notes | Should | CR-003 |
| FR-15 | Reports with date and department filter and CSV export | Should | CR-004 |
| FR-12 | Online self-booking, SMS reminders | Won't (v1.0) | |

### 3.3 Non-functional requirements

| ID | Quality | Requirement | Verified by |
|---|---|---|---|
| NFR-1 | Reliability / integrity | Double booking is blocked also in the database (filtered UNIQUE indexes, foreign keys, CHECK constraints) | QT-1 (3.1) |
| NFR-2 | Privacy (KVKK) | Only fake test data in development; data stays in the clinic's own database; every page needs login | QT-2, review |
| NFR-3 | Usability | One booking in at most 15 user actions in a normal browser | QT-3: 13 actions |
| NFR-4 | Reliability | All automated tests pass before each merge and release | CI + DoD |
| NFR-5 | Portability | Windows, Python 3.10+, SQL Server LocalDB, ODBC Driver 17/18 | Installation guide |
| NFR-6 | Maintainability | Modules per business area; Git with branches and reviews | SCM audit 3.2 |
| NFR-7 | Cost | Only free software (0 TL licence) | Tool list |

## 4. Verification: requirements traceability matrix

| Requirement | Automated tests (`app/tests/test_clinic.py`) | Manual demo step | Result |
|---|---|---|---|
| FR-1 | `test_add_patient_ok`, `test_pages_load` | 1 | Pass |
| FR-2 | `test_national_id`, `test_add_patient_with_bad_id` | 1 | Pass |
| FR-3 | `test_create_department_and_reason`, `test_duplicate_department_rejected` | 6 | Pass |
| FR-4 | `test_day_slots`, `test_free_slots`, `test_slots_api` | 2 | Pass |
| FR-5 | `test_doctor_double_booking_rejected`, `test_unique_index_protects_database` | 3 | Pass |
| FR-6 | `test_patient_double_booking_rejected` | 3 | Pass |
| FR-7 | `test_past_time_rejected`, `test_weekend_rejected`, `test_outside_working_hours_rejected`, `test_bad_date_format`, `test_valid_request` | 3 | Pass |
| FR-8 | `test_cancelled_slot_can_be_booked_again` | 4 | Pass |
| FR-9 | `test_pages_load` (list page) | 4 | Pass |
| FR-10 | `test_utilization`, `test_report_counts_and_csv` | 5 | Pass |
| FR-11 | `test_slots_api` | 2 | Pass |
| FR-13 | `AuthTest` (7 tests) | 0, 6 | Pass |
| FR-14 | `test_reason_of_other_department_rejected`, `test_general_reason_allowed_for_any_doctor`, `test_reasons_for_doctor_api` | 2 | Pass |
| FR-15 | `test_report_counts_and_csv` | 5 | Pass |
| NFR-1 | `test_unique_index_protects_database`, `test_foreign_key_enforced` | - | Pass |
| NFR-4 | Whole suite: 33 of 33 | - | Pass |

Demo steps are listed in document 3.5, section 7.

## 5. Design description

### 5.1 Architecture

Three layers in one Flask application:

1. **Presentation:** Jinja2 HTML templates and one CSS file (`app/clinic/templates`, `static`). Sidebar layout (CR-001).
2. **Application:** Flask blueprints, one per business area: `auth`, `patients`, `doctors`, `departments`, `reasons`, `appointments`, `reports`. Pure business rules are in `scheduling.py` (no Flask, no database), so they are easy to unit test.
3. **Data:** `db.py` opens one `pyodbc` connection per request to SQL Server and gives small helpers (`query_all`, `query_one`, `execute`, `insert`).

A check before every request sends users who are not logged in to `/login`; admin pages also check the role.

### 5.2 Database (SQL Server, database `ClinicAppointmentDB`)

| Table | Main columns | Rules |
|---|---|---|
| `users` | username, full_name, password_hash, role, is_active | role IN (ADMIN, RECEPTIONIST); scrypt password hashes |
| `departments` | name, description, is_active | name UNIQUE |
| `doctors` | full_name, department_id, start_hour, end_hour | FK to departments; end_hour > start_hour |
| `patients` | national_id, full_name, birth_date, phone | national_id UNIQUE, 11 characters |
| `appointment_reasons` | name, department_id (NULL = general) | FK to departments |
| `appointments` | patient_id, doctor_id, appt_date, appt_time, status, reason_id, notes, created_by | status IN (BOOKED, COMPLETED, CANCELLED); **filtered UNIQUE indexes** `ux_doctor_slot` (doctor_id, appt_date, appt_time) and `ux_patient_slot` (patient_id, appt_date, appt_time) WHERE status IN (BOOKED, COMPLETED) |

The filtered indexes are the key design decision: a cancelled slot is free again, but the database itself refuses a second active booking, even if two receptionists click "Book" at the same moment.

### 5.3 Main screens

![Figure 3.4-1: Dashboard](figures/screen_dashboard.png)

![Figure 3.4-2: Booking form with free slots](figures/screen_booking.png)

![Figure 3.4-3: Appointment list with filter](figures/screen_appointments.png)

## 6. Installation guide

Requirements: Windows 10/11, Python 3.10 or newer, SQL Server LocalDB (installed with Visual Studio or SQL Server Express), "ODBC Driver 17 (or 18) for SQL Server".

```
git clone https://github.com/burakdemirsw/Software-Project-Managment.git
cd Software-Project-Managment/app
pip install -r requirements-lock.txt
copy .env.example .env          (optional: change server, database, secret key)
flask --app clinic init-db --seed
flask --app clinic run
```

Open http://127.0.0.1:5000 and log in with `admin` / `Admin123!` or `reception` / `Reception123!` (demo accounts; change them for real use). Run the tests with `python -m unittest discover -s tests -v`. Warning: `init-db` deletes all tables; use it only on a new or test database.

## 7. Planned vs actual

| Item | Plan (M2 baseline) | Actual (v1.0) | Comment |
|---|---|---|---|
| Size | 1.78 KLOC (89 FP x 20 LOC/FP) | 1.93 KLOC total (Python 846, HTML 604, CSS+SVG 162, SQL 126, tests 195); 0.92 KLOC at the M2 baseline | +9%, mostly from CR-001..004 |
| Effort, baseline work | 560 h | 588 h | +5% (document 3.3) |
| Effort, all work | 560 h + 56 h reserve = 616 h | 642 h | +26 h above the ceiling, because of approved CRs |
| Schedule | 55.2 working days (deadline 60) | about 58 working days | Deadline 18 Dec 2026 met |
| User stories | 12 stories, 49 points | 12 stories + 4 CRs, 65 points | All done |
| Tests | Every booking rule tested | 33 automated tests, 98% coverage of the rule module | Met |
| Productivity | COCOMO: 3.62-4.40 person-months | 588 h / 1.93 KLOC = 305 h per KLOC | Use this value for the next estimate |

## 8. User guide (short)

1. **Log in** with your user name and password. The left menu shows only what your role may use.
2. **Patients:** search by name or TC Kimlik No; "New patient" checks the ID automatically.
3. **Book:** Appointments -> New. Choose patient, doctor and date. Only free slots appear in the time list. Choose a reason (optional notes) and press "Book appointment".
4. **Cancel / complete:** in the appointment list, use the buttons in the row. Only BOOKED appointments can change.
5. **Dashboard and reports:** the dashboard shows today's numbers. Reports -> choose dates and department -> "Export to Excel (CSV)" opens in Excel.
6. **Admin only:** Users, Departments, Doctors and Reasons in the menu.

## 9. References and definitions

- IEEE Std 1058-1998, Software Project Management Plans; IEEE Std 29148-2018 (replaces IEEE 830-1998), Requirements engineering; IEEE Std 828, Configuration management; ISO/IEC 25010, product quality model.
- Course lecture notes SEN4100, Weeks 1-10; M1 and M2 reports of this project.
- Definitions: **slot** = 30-minute time unit; **utilization** = booked slots / available slots in the week; **CCB** = Change Control Board; **BAC/PV/EV/AC** see document 3.3.

# 3.5 Risk Audit, Project Closure and Retrospective


## 1. Purpose

This document closes the project. It checks how our risks played out (risk audit), confirms the product is ready (quality and readiness audit), compares the baseline with the actual result, records the formal closure and gives our honest lessons learned (post-mortem). Section 7 is the plan for the oral defense.

## 2. Risk audit: how the top risks played out

A **risk audit** checks if our risk responses were really done (in code and process, not only on paper). **Residual risk** is the risk that stays after the response. A **secondary risk** is a new risk created by the response itself.

| ID | Risk (M2 register) | RE at M2 | What happened | Response done? | Residual / secondary risk | Final |
|---|---|---|---|---|---|---|
| R1 | Team member not available (exams) | 2.1 Red | Exam weeks reduced hours in Weeks 8-10; second-person knowledge (pair reviews) let others continue | Yes | Residual: project depends on one PC with the full SQL Server setup | Closed |
| R2 | Requirements change late | 2.0 Red | **Occurred**: 5 change requests in Week 6 | Yes: all through the CCB with impact check | Secondary: CRs used 54 of 56 reserve hours, which raised R3 | Closed |
| R3 | Effort underestimated | 1.5 Yellow | **Occurred** (small): +5% on baseline work, CPI 0.95 | Yes: weekly tracking, EVM, corrective actions CA-1..CA-4 | Residual: 26 h above the 616 h ceiling (due to CRs) | Closed, lesson L-2 |
| R4 | Double booking bug | 1.5 Yellow | Found in review (DEF-1) **before** release and fixed with filtered UNIQUE indexes | Yes, in code and in the database | Residual: very low; two layers of protection, 3 tests | Closed |
| R8 | Privacy (KVKK) | 1.5 Yellow | No real data used; login added (CR-002) | Yes | Residual: demo passwords in seed data (TD-4); must be changed before real use | Handed over |
| R9 | Scope creep | 1.5 Yellow | Scope grew only through approved CRs; CR-005 deferred | Yes: scope freeze CA-1 | None after the freeze | Closed |
| R6 | Data loss | 1.2 Yellow | No data loss; database can be rebuilt from scripts in Git | Yes | Residual: no backup plan for a real clinic database | Handed over |
| R5 | Low Flask / pyodbc experience | 1.0 Yellow | Slower first modules (+10% on E, F) | Yes: learning spike in E | None | Closed |
| R7 | Merge conflicts | 1.0 Yellow | One real conflict (DEF-2), solved in under one hour | Yes | None | Closed |
| R11 | LocalDB setup fails | 1.0 Yellow | Setup took extra time on some laptops | Partly: guide written late | Lesson L-3 | Closed |
| R10 | Poor communication | 0.9 Green | No major problem | Accepted | None | Closed |

**Reserve check.** **Contingency reserve** (for known risks, controlled by the PM) was inside the activity estimates. **Management reserve** (56 h, for unknown events, needs CCB approval) was used 54 h by CR-001..004. The reserve was used faster than the risk went down; this is the main lesson of the project (L-2).

**Emergent threat scan (late changes).** The M3 additions (CI workflow, lock file, `.env.example`) do not change application code, so they did not add new product risk.

## 3. Quality and readiness audit

**Process quality audit** (did we follow our own rules?):

| Check | Result |
|---|---|
| DoD used for every finished item | Yes for code and tests; pull request reviews were not recorded on GitHub (SCM finding F-2) |
| Tests run before merges | Yes; now also automated in CI (rule tests) |
| Changes only through the CCB | Yes (CR-001..005) |
| Each member commits with own identity | No (SCM finding F-1), corrected in M3 |

**Product audits (FCA / PCA):** done in document 3.2, section 8. All functional checks pass.

**Operational Readiness Review (ORR)** - is the clinic ready to use the system?

| Area | Question | Evidence | Status |
|---|---|---|---|
| Monitoring | Can the clinic see errors? | Flask log in the console; error pages 403/404 | Basic (enough for a single PC) |
| Rollback and recovery | Can we go back to the last version? | Git tags `v1.0.0`, `m2-baseline`; database rebuilt from scripts | Ready; a real backup job is open item O-2 |
| Security | Secrets out of the code, passwords hashed? | scrypt hashes, `.env.example`, login on every page | Ready after demo passwords are changed |
| Support and documentation | Does the clinic have guides? | Installation guide and user guide (3.4 sections 6 and 8), `README.md` | Ready |

## 4. Baseline vs actual

| Dimension | Baseline | Actual | Variance and reason |
|---|---|---|---|
| Scope | 12 user stories, 49 points, FR-1..FR-11 | 12 stories + CR-001..004 (65 points); CR-005 deferred | +16 points by approved change requests |
| Schedule | 55.2 working days, deadline 18 Dec 2026 | about 58 working days, deadline met | Testing and documents started late (CR work in Sprint 3) |
| Effort / cost | 560 h = 84,000 TL (+56 h reserve) | 588 h baseline work + 54 h CR = 642 h | CPI 0.95; +26 h above ceiling |
| Quality | All booking rules tested, 0 double bookings | 33 tests pass, 98% rule-module coverage, 0 double bookings, DRE 100% (provisional) | Met |
| Size | 1.78 KLOC | 1.93 KLOC | +9% (CRs) |

## 5. Formal closure

**Type of closure: closure by extinction (normal completion).** The project reached its scope, quality and acceptance criteria and the team disbands after the course. The code stays available in GitHub if the clinic wants a version 2 (that would be a new project).

| Dimension | Item | Status |
|---|---|---|
| Technical handover | Acceptance of v1.0 by the sponsor (live demo in the oral defense = UAT sign-off) | Week 13 |
| | Repository, database scripts and demo accounts documented; no credentials held by only one person | Done |
| | Installation and user guide | Done (3.4) |
| Contractual / financial | Final cost compared with BAC (88,200 TL vs 84,000 TL, notional) | Done (3.3) |
| | Clear boundary: any new feature after v1.0 is a **new change request**, not a "free bug fix". Real bugs found within 90 days are fixed (warranty window, used for DRE). | Agreed |
| Administrative | Baseline package archived in Git: charter, WBS, risk register, CR log, EVM report, test report, release tag `v1.0.0` | Done |
| | Lessons learned recorded (section 6) and team released | Week 13 |

**Open items handed over:** O-1 CR-005 (status table, deferred); O-2 backup job for a real database; O-3 change demo passwords; Q-1 measure D for DRE in the 90-day window; technical debt TD-1..TD-5 (document 3.1).

## 6. Post-mortem (blameless retrospective)

We ran a **blameless** post-mortem: we ask "how did our process allow this?", not "who is guilty?". We followed five steps: timeline, numbers (baseline vs actual), what went well, what went wrong with root causes (5 Whys), and actions with owners.

**Timeline:** charter and scope (Weeks 1-4, M1) -> WBS, CPM, estimates, risks (Weeks 4-7, M2) -> three sprints of code (Weeks 4-9) -> 5 change requests (Week 6) -> testing and documents (Weeks 9-12) -> M3 and defense (Week 13).

### Three key lessons

| # | Lesson | What happened | What we do next time |
|---|---|---|---|
| **L-1 What worked well** | **Protecting the core rule in two layers and keeping one source for all numbers.** | Double booking was blocked in code and in the database; the bug DEF-1 was found before release. All PM numbers came from one script, so documents never disagreed. | Keep: put critical business rules also in the database; keep one calculation script. |
| **L-2 What slowed us down** | **Change requests ate the reserve and pushed testing late.** | 54 of 56 reserve hours went to CR-001..004 in Week 6. Testing (J) and documents (K) on the critical path started late; SPI fell to 0.95. | Keep at least half of the management reserve for risks; for each CR ask "what do we remove?" before we approve it. |
| **L-3 What we would do differently** | **Set up the team workflow on day 1.** | Pull requests, branch protection, own Git identities, the GitHub board and CI came late (SCM findings F-1..F-5); hours were collected only per sprint. | Week 1 checklist: repository rules, board, CI, weekly hour log, setup guide for LocalDB. |

**5 Whys for L-2** (why did testing start late?):

1. Why did testing start late? Because Sprint 3 had 32 points instead of 16.
2. Why did Sprint 3 have 32 points? Because four change requests were added to it.
3. Why were they added to the same sprint? Because they were approved together on one day and all were "Should".
4. Why were they all approved? Because the impact check looked at hours, not at the critical path and the remaining reserve.
5. Why? Because our CR template had no field for "critical path impact" and "reserve left after approval". -> **Action:** add these two fields to the CR template (owner: Burak Demir).

### Action items (for future projects)

| Action | Owner |
|---|---|
| Add "critical path impact" and "reserve left" fields to the change request template | Burak Demir |
| Use our real productivity (305 h per KLOC, +5% effort on coding activities) for the next estimate | Burak Demir |
| Week 1 repository checklist: branch protection, PR template, CI, own Git identity | Alper Keskin |
| Write the LocalDB setup guide before the first coding sprint | Davut Ayfer |
| Create the board and issues from the backlog in Week 2 | Enes Küçükkaya |

## 7. Oral defense plan

Total 12 minutes + questions. Presentation: `CAS_M3_Presentation.pptx` (10 slides).

| Part | Slides | Speaker | Time |
|---|---|---|---|
| Problem, scope, team, process model | 1-2 | Burak Demir | 1.5 min |
| Live demo (script below) | 3 | Enes Küçükkaya | 3 min |
| Quality and tests | 4 | Alper Keskin | 1.5 min |
| SCM audit and change control | 5 | Davut Ayfer | 1.5 min |
| EVM report and corrective actions | 6-7 | Burak Demir | 2 min |
| Risk audit, baseline vs actual | 8 | Davut Ayfer | 1 min |
| Lessons learned and closure | 9-10 | Alper Keskin | 1.5 min |

**Demo script** (database prepared with `init-db --seed` before the session):

0. Log in as `reception`; show that admin menus are hidden.
1. Add a patient with a wrong TC Kimlik No (rejected), then with a valid one.
2. Book: choose doctor and date; only free slots appear; reasons fit the department.
3. Try to book the same doctor and time again: rejected (double booking).
4. Cancel the appointment; the slot is free again; complete another one.
5. Dashboard and Reports: filter by date and department, export to Excel (CSV).
6. Log in as `admin`: departments, reasons, users.

**Backup plan:** if the PC or database fails, show the screenshots in document 3.4 and the test run output.
