"""
Hospital Management System
Author: Katta Ganesh Sai
Tech Stack: Python | SQL Server / SQLite | RDBMS
Description: A complete hospital management system with patient, doctor,
             appointment, and billing management.
"""

import sqlite3
import datetime
import os

DB_NAME = "hospital.db"


# ─────────────────────────────────────────────
#  DATABASE SETUP
# ─────────────────────────────────────────────

def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def initialize_database():
    """Create all tables with proper constraints and indexes."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.executescript("""
        CREATE TABLE IF NOT EXISTS patients (
            patient_id   INTEGER PRIMARY KEY AUTOINCREMENT,
            name         TEXT    NOT NULL,
            age          INTEGER NOT NULL CHECK(age > 0 AND age < 150),
            gender       TEXT    NOT NULL CHECK(gender IN ('Male', 'Female', 'Other')),
            phone        TEXT    NOT NULL UNIQUE,
            address      TEXT,
            blood_group  TEXT,
            created_at   TEXT    DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS doctors (
            doctor_id    INTEGER PRIMARY KEY AUTOINCREMENT,
            name         TEXT    NOT NULL,
            specialization TEXT  NOT NULL,
            phone        TEXT    NOT NULL UNIQUE,
            available    INTEGER DEFAULT 1
        );

        CREATE TABLE IF NOT EXISTS appointments (
            appointment_id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id     INTEGER NOT NULL,
            doctor_id      INTEGER NOT NULL,
            appointment_date TEXT  NOT NULL,
            status         TEXT    DEFAULT 'Scheduled'
                           CHECK(status IN ('Scheduled', 'Completed', 'Cancelled')),
            notes          TEXT,
            FOREIGN KEY (patient_id) REFERENCES patients(patient_id),
            FOREIGN KEY (doctor_id)  REFERENCES doctors(doctor_id)
        );

        CREATE TABLE IF NOT EXISTS billing (
            bill_id        INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id     INTEGER NOT NULL,
            appointment_id INTEGER NOT NULL,
            amount         REAL    NOT NULL CHECK(amount >= 0),
            paid           INTEGER DEFAULT 0,
            bill_date      TEXT    DEFAULT (datetime('now')),
            FOREIGN KEY (patient_id)     REFERENCES patients(patient_id),
            FOREIGN KEY (appointment_id) REFERENCES appointments(appointment_id)
        );

        CREATE INDEX IF NOT EXISTS idx_patient_name ON patients(name);
        CREATE INDEX IF NOT EXISTS idx_appointment_date ON appointments(appointment_date);
        CREATE INDEX IF NOT EXISTS idx_billing_patient ON billing(patient_id);
    """)

    # Insert sample doctors if table is empty
    cursor.execute("SELECT COUNT(*) FROM doctors")
    if cursor.fetchone()[0] == 0:
        sample_doctors = [
            ("Dr. Ramesh Kumar",   "Cardiology",       "9000000001"),
            ("Dr. Priya Sharma",   "Neurology",        "9000000002"),
            ("Dr. Arjun Reddy",    "Orthopedics",      "9000000003"),
            ("Dr. Sunita Patel",   "Dermatology",      "9000000004"),
            ("Dr. Vikram Singh",   "General Medicine", "9000000005"),
        ]
        cursor.executemany(
            "INSERT INTO doctors (name, specialization, phone) VALUES (?, ?, ?)",
            sample_doctors
        )

    conn.commit()
    conn.close()
    print("✅ Database initialized successfully.")


# ─────────────────────────────────────────────
#  PATIENT OPERATIONS
# ─────────────────────────────────────────────

def add_patient(name, age, gender, phone, address="", blood_group="Unknown"):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO patients (name, age, gender, phone, address, blood_group)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (name, age, gender, phone, address, blood_group))
        conn.commit()
        pid = cursor.lastrowid
        print(f"✅ Patient '{name}' added successfully. Patient ID: {pid}")
        return pid
    except sqlite3.IntegrityError:
        print(f"❌ Error: Phone number '{phone}' already registered.")
        return None
    finally:
        conn.close()


def search_patient(keyword):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT patient_id, name, age, gender, phone, blood_group
        FROM patients
        WHERE name LIKE ? OR phone LIKE ?
        ORDER BY name
    """, (f"%{keyword}%", f"%{keyword}%"))
    rows = cursor.fetchall()
    conn.close()

    if rows:
        print(f"\n{'ID':<6} {'Name':<25} {'Age':<5} {'Gender':<8} {'Phone':<15} {'Blood':<8}")
        print("-" * 70)
        for r in rows:
            print(f"{r[0]:<6} {r[1]:<25} {r[2]:<5} {r[3]:<8} {r[4]:<15} {r[5]:<8}")
    else:
        print("No patients found.")
    return rows


def get_all_patients():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT patient_id, name, age, gender, phone, blood_group, created_at
        FROM patients ORDER BY created_at DESC
    """)
    rows = cursor.fetchall()
    conn.close()
    return rows


# ─────────────────────────────────────────────
#  DOCTOR OPERATIONS
# ─────────────────────────────────────────────

def list_doctors():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT doctor_id, name, specialization, phone,
               CASE available WHEN 1 THEN 'Available' ELSE 'Unavailable' END AS status
        FROM doctors ORDER BY specialization
    """)
    rows = cursor.fetchall()
    conn.close()

    print(f"\n{'ID':<5} {'Name':<25} {'Specialization':<20} {'Phone':<15} {'Status'}")
    print("-" * 75)
    for r in rows:
        print(f"{r[0]:<5} {r[1]:<25} {r[2]:<20} {r[3]:<15} {r[4]}")
    return rows


# ─────────────────────────────────────────────
#  APPOINTMENT OPERATIONS
# ─────────────────────────────────────────────

def book_appointment(patient_id, doctor_id, appointment_date, notes=""):
    conn = get_connection()
    cursor = conn.cursor()

    # Check if patient and doctor exist
    cursor.execute("SELECT name FROM patients WHERE patient_id = ?", (patient_id,))
    patient = cursor.fetchone()
    cursor.execute("SELECT name FROM doctors WHERE doctor_id = ? AND available = 1", (doctor_id,))
    doctor = cursor.fetchone()

    if not patient:
        print("❌ Patient not found.")
        conn.close()
        return None
    if not doctor:
        print("❌ Doctor not found or unavailable.")
        conn.close()
        return None

    cursor.execute("""
        INSERT INTO appointments (patient_id, doctor_id, appointment_date, notes)
        VALUES (?, ?, ?, ?)
    """, (patient_id, doctor_id, appointment_date, notes))
    conn.commit()
    appt_id = cursor.lastrowid
    print(f"✅ Appointment booked! ID: {appt_id} | {patient[0]} → {doctor[0]} on {appointment_date}")
    conn.close()
    return appt_id


def update_appointment_status(appointment_id, status):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE appointments SET status = ? WHERE appointment_id = ?
    """, (status, appointment_id))
    conn.commit()
    conn.close()
    print(f"✅ Appointment {appointment_id} updated to '{status}'.")


def get_appointments_by_patient(patient_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT a.appointment_id, d.name AS doctor, d.specialization,
               a.appointment_date, a.status, a.notes
        FROM appointments a
        JOIN doctors d ON a.doctor_id = d.doctor_id
        WHERE a.patient_id = ?
        ORDER BY a.appointment_date DESC
    """, (patient_id,))
    rows = cursor.fetchall()
    conn.close()

    if rows:
        print(f"\n{'AID':<6} {'Doctor':<22} {'Specialization':<18} {'Date':<22} {'Status':<12} {'Notes'}")
        print("-" * 90)
        for r in rows:
            print(f"{r[0]:<6} {r[1]:<22} {r[2]:<18} {r[3]:<22} {r[4]:<12} {r[5] or ''}")
    else:
        print("No appointments found for this patient.")
    return rows


# ─────────────────────────────────────────────
#  BILLING OPERATIONS
# ─────────────────────────────────────────────

def generate_bill(patient_id, appointment_id, amount):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO billing (patient_id, appointment_id, amount)
        VALUES (?, ?, ?)
    """, (patient_id, appointment_id, amount))
    conn.commit()
    bill_id = cursor.lastrowid
    print(f"✅ Bill generated. Bill ID: {bill_id} | Amount: ₹{amount:.2f}")
    conn.close()
    return bill_id


def mark_bill_paid(bill_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE billing SET paid = 1 WHERE bill_id = ?", (bill_id,))
    conn.commit()
    conn.close()
    print(f"✅ Bill {bill_id} marked as paid.")


def get_billing_summary(patient_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT b.bill_id, a.appointment_date, d.name AS doctor,
               b.amount,
               CASE b.paid WHEN 1 THEN 'Paid' ELSE 'Pending' END AS status,
               b.bill_date
        FROM billing b
        JOIN appointments a ON b.appointment_id = a.appointment_id
        JOIN doctors d ON a.doctor_id = d.doctor_id
        WHERE b.patient_id = ?
        ORDER BY b.bill_date DESC
    """, (patient_id,))
    rows = cursor.fetchall()

    cursor.execute("""
        SELECT SUM(amount), SUM(CASE paid WHEN 0 THEN amount ELSE 0 END)
        FROM billing WHERE patient_id = ?
    """, (patient_id,))
    totals = cursor.fetchone()
    conn.close()

    if rows:
        print(f"\n{'BID':<6} {'Appt Date':<22} {'Doctor':<22} {'Amount':<10} {'Status':<10} {'Bill Date'}")
        print("-" * 88)
        for r in rows:
            print(f"{r[0]:<6} {r[1]:<22} {r[2]:<22} ₹{r[3]:<9.2f} {r[4]:<10} {r[5]}")
        print("-" * 88)
        print(f"Total: ₹{totals[0] or 0:.2f}   |   Outstanding: ₹{totals[1] or 0:.2f}")
    else:
        print("No billing records found.")
    return rows


# ─────────────────────────────────────────────
#  REPORTS
# ─────────────────────────────────────────────

def daily_report(date=None):
    if not date:
        date = datetime.date.today().isoformat()
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT COUNT(*) FROM appointments WHERE appointment_date LIKE ?
    """, (f"{date}%",))
    total_appts = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COALESCE(SUM(amount), 0), COUNT(*) FROM billing
        WHERE bill_date LIKE ? AND paid = 1
    """, (f"{date}%",))
    revenue, paid_bills = cursor.fetchone()

    cursor.execute("""
        SELECT COUNT(*) FROM patients WHERE created_at LIKE ?
    """, (f"{date}%",))
    new_patients = cursor.fetchone()[0]

    conn.close()
    print(f"\n📊 Daily Report — {date}")
    print("=" * 40)
    print(f"  Appointments : {total_appts}")
    print(f"  New Patients : {new_patients}")
    print(f"  Revenue      : ₹{revenue:.2f}")
    print(f"  Bills Paid   : {paid_bills}")


# ─────────────────────────────────────────────
#  MAIN MENU (CLI)
# ─────────────────────────────────────────────

def print_menu():
    print("""
╔══════════════════════════════════════╗
║    HOSPITAL MANAGEMENT SYSTEM        ║
╠══════════════════════════════════════╣
║  1. Add Patient                      ║
║  2. Search Patient                   ║
║  3. List All Doctors                 ║
║  4. Book Appointment                 ║
║  5. View Patient Appointments        ║
║  6. Update Appointment Status        ║
║  7. Generate Bill                    ║
║  8. View Patient Billing             ║
║  9. Mark Bill as Paid                ║
║ 10. Daily Report                     ║
║  0. Exit                             ║
╚══════════════════════════════════════╝
""")


def main():
    initialize_database()
    print("\nWelcome to Hospital Management System")

    while True:
        print_menu()
        choice = input("Enter your choice: ").strip()

        if choice == "1":
            name   = input("Patient Name   : ").strip()
            age    = int(input("Age            : ").strip())
            gender = input("Gender (Male/Female/Other): ").strip().capitalize()
            phone  = input("Phone          : ").strip()
            addr   = input("Address        : ").strip()
            blood  = input("Blood Group    : ").strip()
            add_patient(name, age, gender, phone, addr, blood)

        elif choice == "2":
            kw = input("Search by name or phone: ").strip()
            search_patient(kw)

        elif choice == "3":
            list_doctors()

        elif choice == "4":
            patient_id = int(input("Patient ID     : ").strip())
            list_doctors()
            doctor_id  = int(input("Doctor ID      : ").strip())
            date       = input("Date (YYYY-MM-DD HH:MM): ").strip()
            notes      = input("Notes (optional): ").strip()
            book_appointment(patient_id, doctor_id, date, notes)

        elif choice == "5":
            pid = int(input("Patient ID: ").strip())
            get_appointments_by_patient(pid)

        elif choice == "6":
            aid    = int(input("Appointment ID : ").strip())
            status = input("Status (Scheduled/Completed/Cancelled): ").strip()
            update_appointment_status(aid, status)

        elif choice == "7":
            pid    = int(input("Patient ID     : ").strip())
            aid    = int(input("Appointment ID : ").strip())
            amount = float(input("Amount (₹)     : ").strip())
            generate_bill(pid, aid, amount)

        elif choice == "8":
            pid = int(input("Patient ID: ").strip())
            get_billing_summary(pid)

        elif choice == "9":
            bid = int(input("Bill ID: ").strip())
            mark_bill_paid(bid)

        elif choice == "10":
            date = input("Date (YYYY-MM-DD, leave blank for today): ").strip()
            daily_report(date if date else None)

        elif choice == "0":
            print("Goodbye!")
            break
        else:
            print("Invalid choice. Please try again.")


if __name__ == "__main__":
    main()
