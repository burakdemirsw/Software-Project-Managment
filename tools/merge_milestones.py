"""Merge the documents of each milestone into one report per milestone.

Run:  python tools/merge_milestones.py   (then python tools/build_docx.py)
Output (generated - edit the source documents, not these files):
  docs/M1_Combined_Report.md   = 1.1 + 1.2 + 1.3
  docs/M2_Combined_Report.md   = 2.1 + 2.2 + 2.3 + 2.4 + 2.5
  docs/M3_Combined_Report.md   = 3.1 + 3.2 + 3.3 + 3.4 + 3.5
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"

TEAM = ("Burak Demir (20091000008), Davut Ayfer (20091000054), "
        "Enes Küçükkaya (22091000275), Alper Keskin (24352525053)")

REPORTS = [
    {
        "out": "M1_Combined_Report.md",
        "folder": "M1_Milestone1",
        "title": "Milestone 1 Report: Project Initiation",
        "milestone": "Milestone 1 (Week 4)",
        "date": "13 November 2026",
        "history": [("1.0", "23 Oct 2026", "Milestone 1 submitted (concept, charter, scope)."),
                    ("1.1", "13 Nov 2026", "Aligned with the lecture-note requirements: lifecycle justification in the "
                     "charter and scope, squad roles, benefit derivation and NPV sensitivity, sprint dates aligned with "
                     "the CPM baseline, backlog/board description; note about change request CR-002.")],
        "intro": ("This report contains all Milestone 1 deliverables of the Clinic Appointment System "
                  "project: the concept proposal and stakeholder analysis, the project charter, and the "
                  "scope statement with assumptions and constraints."),
        "coverage": [
            ("Project Concept Proposal & Stakeholder Analysis (syllabus)", "Chapter 1.1"),
            ("Formal Project Charter: business justification, objectives (syllabus)", "Chapter 1.2"),
            ("High-Level Scope Definition & Assumptions / Constraints (syllabus)", "Chapter 1.3"),
            ("Lifecycle model with technical justification (requirements, architectural risk, "
             "delivery cadence) in the charter and the scope document (Week 2)",
             "Chapter 1.2 section 1.2, Chapter 1.3 section 12 (also 1.1 section 5)"),
            ("Tracking tool that matches the process model: GitHub Projects with 2-week sprints and "
             "story points (Week 2)", "Chapter 1.3 section 11"),
            ("Charter per template: business case, measurable KPIs, squad roles, assumptions, "
             "constraints (Week 3)", "Chapter 1.2 sections 1.1, 2, 3, 10"),
            ("Stakeholder register with at least 6 stakeholders and Mendelow Power-Interest grid (Week 3)",
             "Chapter 1.1 section 6"),
            ("Scope statement: product scope, project scope, acceptance criteria, out-of-scope (Week 3)",
             "Chapter 1.3 sections 1, 5, 6"),
            ("Preliminary feasibility review with TELOS, technical and economic logic (Week 3)",
             "Chapter 1.2 section 2"),
            ("Centralized backlog on GitHub / GitHub Projects reflecting the scope baseline (Week 3)",
             "Chapter 1.3 section 11"),
            ("Visual WBS (100% rule) and WBS dictionary for three core work packages (Week 4)",
             "Chapter 1.3 section 10"),
        ],
    },
    {
        "out": "M2_Combined_Report.md",
        "folder": "M2_Milestone2",
        "title": "Milestone 2 Report: Project Planning",
        "milestone": "Milestone 2 (Week 7)",
        "date": "13 November 2026",
        "history": [("1.0", "13 Nov 2026", "Milestone 2 deliverables: WBS dictionary, CPM/PERT, Gantt, estimation "
                     "(FP, COCOMO, story points), risk register, resource levelling, change requests.")],
        "intro": ("This report contains all Milestone 2 deliverables of the Clinic Appointment System "
                  "project: the WBS and WBS dictionary, the CPM/PERT network and critical path, the "
                  "baseline Gantt chart with the effort estimation, and the initial risk register. All "
                  "numbers come from one calculation script (tools/pm_calculations.py)."),
        "coverage": [
            ("Comprehensive Work Breakdown Structure (WBS & Dictionary) (syllabus)", "Chapter 2.1"),
            ("CPM / PERT Network Diagram & Critical Path Calculation (syllabus)", "Chapter 2.2"),
            ("Baseline Gantt Chart & Algorithmic Effort Estimation (syllabus)", "Chapter 2.3 Parts A and B"),
            ("Initial Risk Register: identification, qualitative matrix (syllabus)", "Chapter 2.4"),
            ("Effort estimate for every bottom-level work package (Week 5)", "Chapter 2.1 sections 5-6"),
            ("Predictive part: algorithmic estimation, FP sizing converted to hours and cost (Weeks 4-5)",
             "Chapter 2.3 Part B"),
            ("Agile part: story points (Fibonacci) and projected sprint velocity (Weeks 2, 5)",
             "Chapter 2.3 Part C"),
            ("Estimates documented on the GitHub board (Week 4)", "Chapter 2.3 Part C (C5); docs/backlog"),
            ("Baseline schedule from the WBS with dependencies and critical path (Week 6)",
             "Chapter 2.2, Chapter 2.3 Part A"),
            ("Risk register with at least 5 risks, mitigation strategies and owners; P-I matrix (Week 6)",
             "Chapter 2.4"),
            ("Resource loading and levelling of the schedule", "Chapter 2.2"),
            ("Change control after the baseline (scope changes CR-001..CR-005)", "Chapter 2.5"),
        ],
    },
    {
        "out": "M3_Combined_Report.md",
        "folder": "M3_Milestone3",
        "title": "Milestone 3 Report: Execution, Quality, Control and Closure",
        "milestone": "Milestone 3 (Week 13)",
        "date": "16 December 2026",
        "history": [("1.0", "16 Dec 2026", "Milestone 3 deliverables: QA and test report, SCM audit with Git branch "
                     "tree, EVM report, final IEEE documentation, risk audit, closure, retrospective and "
                     "oral defense plan.")],
        "intro": ("This report contains all Milestone 3 deliverables of the Clinic Appointment System "
                  "project: quality assurance and testing, the software configuration management (SCM) audit "
                  "with change control, the earned value management (EVM) report, the final project "
                  "documentation in IEEE format, and the risk audit, project closure and retrospective. All "
                  "numbers come from tools/pm_calculations.py and tools/scm_audit.py."),
        "coverage": [
            ("Software Configuration Management Audit (Git branch tree) (syllabus)", "Chapter 3.2"),
            ("Earned Value Management (EVM) Performance Tracking Report (syllabus)", "Chapter 3.3"),
            ("Comprehensive Final Project Documentation (IEEE format) (syllabus)", "Chapter 3.4"),
            ("Live Team Oral Defense & Project Management Retrospective (syllabus)",
             "Chapter 3.5 sections 6-7; presentation file"),
            ("Written Definition of Done on the board / repository (Week 7)",
             "Chapter 3.1 section 2; .github/pull_request_template.md"),
            ("ISO/IEC 25010 profile: top 3 quality attributes, each with a measurable NFR test (Week 7)",
             "Chapter 3.1 section 3"),
            ("Technical debt backlog with a tech-debt label (Week 7)", "Chapter 3.1 section 7"),
            ("Branch protection on main, every change through a PR linked to an issue (Week 8)",
             "Chapter 3.2 sections 8-9 (findings F-2..F-4 and actions)"),
            ("Semantic release tags (v0.1.0-alpha, v0.2.0-beta, v1.0.0) with release notes (Week 8)",
             "Chapter 3.2 section 3; docs/Release_Notes.md"),
            ("Reproducible setup: dependency lock file, .env.example (Week 8)", "Chapter 3.2 section 7"),
            ("Change control log with 2-3 changes, impact evaluation and CCB decision (Week 8)",
             "Chapter 3.2 section 6; docs/Change_Requests.md"),
            ("Baseline and status snapshot: PV, EV, AC at a clear checkpoint (Week 9)", "Chapter 3.3 sections 2-3"),
            ("Variance and trend reporting: SV, CV, SPI, CPI, velocity, root causes (Week 9)",
             "Chapter 3.3 sections 4, 5, 7"),
            ("Corrective action log (Week 9)", "Chapter 3.3 section 6"),
            ("Baseline vs actual comparison with change requests and schedule shifts (Week 10)",
             "Chapter 3.5 section 4; Chapter 3.3 section 8"),
            ("Quality and risk summary: test results, known issues, how top risks played out (Week 10)",
             "Chapter 3.5 sections 2-3; Chapter 3.1 section 5"),
            ("Team post-mortem: 3 honest lessons (worked well, bottleneck, do differently) (Week 10)",
             "Chapter 3.5 section 6"),
        ],
    },
]


def strip_header_table(md_text):
    """Remove the per-document metadata table (it is on the cover page instead)."""
    lines = md_text.splitlines()
    for i, line in enumerate(lines[:15]):
        if line.strip().startswith("| |"):
            j = i
            while j < len(lines) and lines[j].strip().startswith("|"):
                j += 1
            return "\n".join(lines[:i] + lines[j:])
    return md_text


def header(r):
    rows = "\n".join(f"| {req} | {where} |" for req, where in r["coverage"])
    history = "\n".join(f"| {v} | {d} | {c} |" for v, d, c in r["history"])
    return f"""# {r['title']}

| | |
|---|---|
| **Project** | Clinic Appointment System (CAS) |
| **Course** | SEN4100 Software Project Management, Haliç University |
| **Instructor** | Asst. Prof. M. Fatih Mintaş |
| **Milestone** | {r['milestone']} |
| **Version / Date** | {r['history'][-1][0]} / {r['date']} |
| **Team** | {TEAM} |

{r['intro']}

**Revision history**

| Version | Date | Change |
|---|---|---|
{history}

## How this report covers the course requirements

| Course requirement (syllabus and lecture notes) | Where in this report |
|---|---|
{rows}"""


def main():
    for r in REPORTS:
        parts = [header(r)]
        for f in sorted((DOCS / r["folder"]).glob("*.md")):
            text = strip_header_table(f.read_text(encoding="utf-8")).replace("](../figures/", "](figures/")
            number = f.stem.split("_")[0]                         # e.g. "1.1"
            text = re.sub(r"^# (?!\d)", f"# {number} ", text, count=1, flags=re.M)
            parts.append(text.strip())
        (DOCS / r["out"]).write_text("\n\n".join(parts) + "\n", encoding="utf-8")
        print("written:", (DOCS / r["out"]).relative_to(ROOT))


if __name__ == "__main__":
    main()
