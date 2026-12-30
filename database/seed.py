from database.db import create_tables, add_doctor, get_doctors
from database.sample_data import SAMPLE_DOCTORS

create_tables()

existing_emails = {
    doctor["email"] for doctor in get_doctors()
}

for doctor in SAMPLE_DOCTORS:
    if doctor["email"] not in existing_emails:
        add_doctor(doctor)

print("Sample doctors inserted successfully!")