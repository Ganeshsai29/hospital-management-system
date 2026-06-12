# 🏥 Hospital Management System

A command-line Hospital Management System built with **Python** and **SQLite (SQL)**, demonstrating real-world database design, normalised schema, and CRUD operations.

## 👨‍💻 Author
**Katta Ganesh Sai** | B.Tech CSE, KL University | AWS Certified (SAA-C03 + CCP)

## 🛠️ Tech Stack
- **Language:** Python 3.x
- **Database:** SQLite (easily portable to SQL Server / MySQL)
- **Concepts:** RDBMS, Normalisation, Foreign Keys, Indexes, Stored Queries

## 📋 Features

| Module | Features |
|---|---|
| 👤 Patient Management | Add, search, view patient records |
| 👨‍⚕️ Doctor Management | List doctors by specialization and availability |
| 📅 Appointments | Book, update, and track appointments |
| 💰 Billing | Generate bills, track payments, view summaries |
| 📊 Reports | Daily revenue and appointment reports |

## 🗄️ Database Schema

```
patients       → patient_id, name, age, gender, phone, address, blood_group
doctors        → doctor_id, name, specialization, phone, available
appointments   → appointment_id, patient_id*, doctor_id*, date, status, notes
billing        → bill_id, patient_id*, appointment_id*, amount, paid, bill_date
```

Indexes on `patients.name`, `appointments.appointment_date`, `billing.patient_id` for optimised query performance.

## 🚀 How to Run

```bash
# Clone the repository
git clone https://github.com/Ganeshsai29/hospital-management-system.git
cd hospital-management-system

# Run (no extra packages needed — uses Python standard library)
python hospital_management.py
```

## 📸 Sample Output

```
╔══════════════════════════════════════╗
║    HOSPITAL MANAGEMENT SYSTEM        ║
╠══════════════════════════════════════╣
║  1. Add Patient                      ║
║  2. Search Patient                   ║
║  3. List All Doctors                 ║
║  4. Book Appointment                 ║
...
```

## 📚 Key Concepts Demonstrated
- Normalised relational schema (3NF)
- Foreign key constraints and referential integrity
- Index creation for query optimisation
- Parameterised queries (SQL injection safe)
- Transaction management with commit/rollback
