-- =============================================================
-- Clinic Appointment System - database schema for SQLite
-- Used by the online demo and CI (CLINIC_DB_ENGINE=sqlite).
-- Same tables, keys and rules as schema.sql (SQL Server); keep both files in step.
-- WARNING: drops and re-creates all tables (all data is deleted).
-- =============================================================
PRAGMA foreign_keys = OFF;
DROP TABLE IF EXISTS appointments;
DROP TABLE IF EXISTS appointment_reasons;
DROP TABLE IF EXISTS patients;
DROP TABLE IF EXISTS doctors;
DROP TABLE IF EXISTS departments;
DROP TABLE IF EXISTS users;
PRAGMA foreign_keys = ON;

CREATE TABLE users (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    username       TEXT NOT NULL UNIQUE,
    full_name      TEXT NOT NULL,
    password_hash  TEXT NOT NULL,
    role           TEXT NOT NULL DEFAULT 'RECEPTIONIST' CHECK (role IN ('ADMIN', 'RECEPTIONIST')),
    is_active      INTEGER NOT NULL DEFAULT 1,
    created_at     DATETIME2 NOT NULL DEFAULT (datetime('now', 'localtime')),
    last_login_at  DATETIME2 NULL
);

CREATE TABLE departments (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    name         TEXT NOT NULL UNIQUE,
    description  TEXT NULL,
    is_active    INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE doctors (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name      TEXT NOT NULL,
    department_id  INTEGER NOT NULL REFERENCES departments(id),
    phone          TEXT NULL,
    email          TEXT NULL,
    start_hour     INTEGER NOT NULL DEFAULT 9  CHECK (start_hour BETWEEN 0 AND 23),
    end_hour       INTEGER NOT NULL DEFAULT 17 CHECK (end_hour BETWEEN 1 AND 24),
    CONSTRAINT ck_doctor_hours CHECK (end_hour > start_hour)
);

CREATE TABLE patients (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    national_id  TEXT NOT NULL UNIQUE CHECK (length(national_id) = 11),
    full_name    TEXT NOT NULL,
    birth_date   DATE NOT NULL,
    phone        TEXT NULL,
    email        TEXT NULL,
    created_at   DATETIME2 NOT NULL DEFAULT (datetime('now', 'localtime'))
);

CREATE TABLE appointment_reasons (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    name           TEXT NOT NULL UNIQUE,
    department_id  INTEGER NULL REFERENCES departments(id),
    description    TEXT NULL,
    is_active      INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE appointments (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_id  INTEGER NOT NULL REFERENCES patients(id),
    doctor_id   INTEGER NOT NULL REFERENCES doctors(id),
    appt_date   DATE NOT NULL,
    appt_time   TEXT NOT NULL,                   -- HH:MM (30-minute slots)
    reason_id   INTEGER NULL REFERENCES appointment_reasons(id),
    notes       TEXT NULL,
    status      TEXT NOT NULL DEFAULT 'BOOKED' CHECK (status IN ('BOOKED', 'COMPLETED', 'CANCELLED')),
    created_by  INTEGER NULL REFERENCES users(id),
    created_at  DATETIME2 NOT NULL DEFAULT (datetime('now', 'localtime'))
);

-- Same double-booking rules as SQL Server (partial unique indexes).
CREATE UNIQUE INDEX ux_doctor_slot ON appointments (doctor_id, appt_date, appt_time)
    WHERE status IN ('BOOKED', 'COMPLETED');
CREATE UNIQUE INDEX ux_patient_slot ON appointments (patient_id, appt_date, appt_time)
    WHERE status IN ('BOOKED', 'COMPLETED');
CREATE INDEX ix_appointments_date ON appointments (appt_date);
CREATE INDEX ix_appointments_reason ON appointments (reason_id);
