
import sqlite3
from pathlib import Path
from datetime import datetime, date, time, timedelta

DB_PATH = Path(__file__).resolve().parent / "hospital.db"


def get_connection():
    conn = sqlite3.connect(DB_PATH, timeout=15)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def create_tables():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS patients (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_code TEXT UNIQUE,
                name TEXT NOT NULL,
                age INTEGER,
                gender TEXT,
                phone TEXT NOT NULL,
                email TEXT,
                address TEXT,
                symptoms TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS doctors (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE,
                phone TEXT,
                department TEXT NOT NULL,
                specialization TEXT,
                qualification TEXT,
                available INTEGER DEFAULT 1,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS appointments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_id INTEGER NOT NULL,
                doctor_id INTEGER NOT NULL,
                symptoms TEXT,
                suggested_department TEXT,
                appointment_date TEXT NOT NULL,
                appointment_time TEXT NOT NULL,
                status TEXT DEFAULT 'Scheduled',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(patient_id) REFERENCES patients(id) ON DELETE RESTRICT,
                FOREIGN KEY(doctor_id) REFERENCES doctors(id) ON DELETE RESTRICT
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS chat_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                role TEXT NOT NULL,
                message TEXT NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_appointment_slot
            ON appointments(doctor_id, appointment_date, appointment_time, status)
        """)

        conn.commit()


# PATIENT CRUD

def add_patient(data):
    with get_connection() as conn:
        cursor = conn.execute("""
            INSERT INTO patients
            (name, age, gender, phone, email, address, symptoms)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            data["name"], data.get("age"), data.get("gender"),
            data["phone"], data.get("email") or None,
            data.get("address") or None, data.get("symptoms") or None
        ))

        patient_id = cursor.lastrowid
        patient_code = f"P{patient_id:05d}"

        conn.execute(
            "UPDATE patients SET patient_code=? WHERE id=?",
            (patient_code, patient_id)
        )

        conn.commit()
        return patient_code


def get_patients():
    with get_connection() as conn:
        return conn.execute(
            "SELECT * FROM patients ORDER BY id DESC"
        ).fetchall()


def get_patient(patient_id):
    with get_connection() as conn:
        return conn.execute(
            "SELECT * FROM patients WHERE id=?",
            (patient_id,)
        ).fetchone()


def search_patients(keyword):
    value = f"%{keyword}%"

    with get_connection() as conn:
        return conn.execute("""
            SELECT * FROM patients
            WHERE name LIKE ? OR patient_code LIKE ? OR phone LIKE ?
            ORDER BY id DESC
        """, (value, value, value)).fetchall()


def update_patient(patient_id, data):
    with get_connection() as conn:
        cursor = conn.execute("""
            UPDATE patients
            SET name=?, age=?, gender=?, phone=?, email=?, address=?, symptoms=?
            WHERE id=?
        """, (
            data["name"], data.get("age"), data.get("gender"),
            data["phone"], data.get("email") or None,
            data.get("address") or None, data.get("symptoms") or None,
            patient_id
        ))

        conn.commit()
        return cursor.rowcount > 0


def delete_patient(patient_id):
    with get_connection() as conn:
        cursor = conn.execute(
            "DELETE FROM patients WHERE id=?",
            (patient_id,)
        )

        conn.commit()
        return cursor.rowcount > 0


def get_total_patients():
    with get_connection() as conn:
        return conn.execute(
            "SELECT COUNT(*) AS total FROM patients"
        ).fetchone()["total"]


# DOCTOR CRUD

def add_doctor(data):
    with get_connection() as conn:
        cursor = conn.execute("""
            INSERT INTO doctors
            (name, email, phone, department, specialization, qualification, available)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            data["name"], data.get("email") or None,
            data.get("phone"), data["department"],
            data.get("specialization"), data.get("qualification"),
            int(data.get("available", True))
        ))

        conn.commit()
        return cursor.lastrowid


def get_doctors():
    with get_connection() as conn:
        return conn.execute(
            "SELECT * FROM doctors ORDER BY name"
        ).fetchall()


def get_doctor(doctor_id):
    with get_connection() as conn:
        return conn.execute(
            "SELECT * FROM doctors WHERE id=?",
            (doctor_id,)
        ).fetchone()


def update_doctor(doctor_id, data):
    with get_connection() as conn:
        cursor = conn.execute("""
            UPDATE doctors
            SET name=?, email=?, phone=?, department=?, specialization=?,
                qualification=?, available=?
            WHERE id=?
        """, (
            data["name"], data.get("email") or None,
            data.get("phone"), data["department"],
            data.get("specialization"), data.get("qualification"),
            int(data.get("available", True)), doctor_id
        ))

        conn.commit()
        return cursor.rowcount > 0


def delete_doctor(doctor_id):
    with get_connection() as conn:
        cursor = conn.execute(
            "DELETE FROM doctors WHERE id=?",
            (doctor_id,)
        )

        conn.commit()
        return cursor.rowcount > 0


def get_doctors_by_department(department):
    with get_connection() as conn:
        return conn.execute("""
            SELECT * FROM doctors
            WHERE department=? AND available=1
            ORDER BY name
        """, (department,)).fetchall()


# DOCTOR AVAILABLE SLOTS

def get_available_slots(doctor_id, appointment_date):
    """Returns unbooked 30-minute slots from 09:00 to 17:00."""

    day = date.fromisoformat(appointment_date)

    if day < date.today():
        return []

    opening = datetime.combine(day, time(9, 0))
    closing = datetime.combine(day, time(17, 0))

    all_slots = []
    current = opening

    while current < closing:
        all_slots.append(current.strftime("%H:%M"))
        current += timedelta(minutes=30)

    with get_connection() as conn:
        booked = {
            row["appointment_time"]
            for row in conn.execute("""
                SELECT appointment_time FROM appointments
                WHERE doctor_id=?
                AND appointment_date=?
                AND status='Scheduled'
            """, (doctor_id, appointment_date)).fetchall()
        }

        doctor = conn.execute(
            "SELECT available FROM doctors WHERE id=?",
            (doctor_id,)
        ).fetchone()

    if not doctor or not doctor["available"]:
        return []

    return [slot for slot in all_slots if slot not in booked]


# APPOINTMENT CRUD

def add_appointment(data):
    with get_connection() as conn:
        conn.execute("BEGIN IMMEDIATE")

        doctor = conn.execute(
            "SELECT available FROM doctors WHERE id=?",
            (data["doctor_id"],)
        ).fetchone()

        if not doctor or not doctor["available"]:
            raise ValueError("Selected doctor is not available.")

        conflict = conn.execute("""
            SELECT id FROM appointments
            WHERE doctor_id=?
            AND appointment_date=?
            AND appointment_time=?
            AND status='Scheduled'
        """, (
            data["doctor_id"],
            data["appointment_date"],
            data["appointment_time"]
        )).fetchone()

        if conflict:
            raise ValueError(
                "This doctor already has an appointment at that time."
            )

        cursor = conn.execute("""
            INSERT INTO appointments
            (patient_id, doctor_id, symptoms, suggested_department,
             appointment_date, appointment_time)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            data["patient_id"],
            data["doctor_id"],
            data.get("symptoms"),
            data.get("suggested_department"),
            data["appointment_date"],
            data["appointment_time"]
        ))

        conn.commit()
        return cursor.lastrowid


def get_appointments():
    with get_connection() as conn:
        return conn.execute("""
            SELECT a.*, p.patient_code,
                   p.name AS patient_name,
                   p.phone AS patient_phone,
                   p.email AS patient_email,
                   d.name AS doctor_name,
                   d.department
            FROM appointments a
            JOIN patients p ON a.patient_id=p.id
            JOIN doctors d ON a.doctor_id=d.id
            ORDER BY a.appointment_date DESC,
                     a.appointment_time DESC
        """).fetchall()



def get_appointment(appointment_id):
    with get_connection() as conn:
        return conn.execute("""
            SELECT a.*,
                   p.patient_code,
                   p.name AS patient_name,
                   p.phone AS patient_phone,
                   p.email AS patient_email,
                   d.name AS doctor_name,
                   d.department
            FROM appointments a
            JOIN patients p ON a.patient_id = p.id
            JOIN doctors d ON a.doctor_id = d.id
            WHERE a.id = ?
        """, (appointment_id,)).fetchone()



def update_appointment_time(
    appointment_id,
    doctor_id,
    appointment_date,
    appointment_time
):
    with get_connection() as conn:
        conn.execute("BEGIN IMMEDIATE")

        doctor = conn.execute(
            "SELECT available FROM doctors WHERE id=?",
            (doctor_id,)
        ).fetchone()

        if not doctor or not doctor["available"]:
            raise ValueError("Selected doctor is not available.")

        appointment = conn.execute(
            "SELECT status FROM appointments WHERE id=?",
            (appointment_id,)
        ).fetchone()

        if not appointment or appointment["status"] != "Scheduled":
            raise ValueError("Appointment is not active.")

        conflict = conn.execute("""
            SELECT id FROM appointments
            WHERE doctor_id=?
            AND appointment_date=?
            AND appointment_time=?
            AND status='Scheduled'
            AND id != ?
        """, (
            doctor_id,
            appointment_date,
            appointment_time,
            appointment_id
        )).fetchone()

        if conflict:
            raise ValueError(
                "This doctor already has an appointment at that time."
            )

        conn.execute("""
            UPDATE appointments
            SET doctor_id=?, appointment_date=?, appointment_time=?
            WHERE id=?
        """, (
            doctor_id,
            appointment_date,
            appointment_time,
            appointment_id
        ))

        conn.commit()
        return True


def cancel_appointment(appointment_id):
    with get_connection() as conn:
        cursor = conn.execute("""
            UPDATE appointments
            SET status='Cancelled'
            WHERE id=? AND status='Scheduled'
        """, (appointment_id,))

        conn.commit()
        return cursor.rowcount > 0


# CHAT HISTORY

def save_message(session_id, role, message):
    with get_connection() as conn:
        conn.execute("""
            INSERT INTO chat_history(session_id, role, message)
            VALUES (?, ?, ?)
        """, (session_id, role, message))

        conn.commit()


def get_history(session_id):
    with get_connection() as conn:
        rows = conn.execute("""
            SELECT role, message FROM chat_history
            WHERE session_id=?
            ORDER BY id
        """, (session_id,)).fetchall()

        return [
            {"role": row["role"], "content": row["message"]}
            for row in rows
        ]


# DASHBOARD COUNTS

def get_total_doctors():
    with get_connection() as conn:
        return conn.execute(
            "SELECT COUNT(*) AS total FROM doctors"
        ).fetchone()["total"]


def get_total_appointments():
    with get_connection() as conn:
        return conn.execute(
            "SELECT COUNT(*) AS total FROM appointments"
        ).fetchone()["total"]
