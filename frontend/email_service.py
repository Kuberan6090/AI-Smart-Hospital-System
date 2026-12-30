
import os
import smtplib

from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv

load_dotenv()

SMTP_EMAIL = os.getenv("SMTP_EMAIL")
SMTP_APP_PASSWORD = os.getenv("SMTP_APP_PASSWORD")
SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))

HOSPITAL_NAME = os.getenv(
    "HOSPITAL_NAME",
    "AI Smart Hospital"
)


def send_appointment_confirmation(
    patient_email,
    patient_name,
    doctor_name,
    department,
    appointment_date,
    appointment_time,
    appointment_id=None
):
    """
    Send appointment confirmation email using Gmail SMTP.

    Do not include patient symptoms or medical information
    in the email.
    """

    if not patient_email:
        return False, "Patient email address is missing."

    if not SMTP_EMAIL or not SMTP_APP_PASSWORD:
        return False, "Gmail SMTP configuration is missing."

    subject = f"{HOSPITAL_NAME} - Appointment Confirmation"

    appointment_reference = (
        f"APT-{appointment_id}"
        if appointment_id is not None
        else "Confirmed Appointment"
    )

    body = f"""
Hello {patient_name},

Your hospital appointment has been successfully confirmed.

Appointment Details
------------------------------
Appointment ID : {appointment_reference}
Hospital       : {HOSPITAL_NAME}
Doctor         : {doctor_name}
Department     : {department}
Date           : {appointment_date}
Time           : {appointment_time}

Please arrive a little early for your appointment.

Thank you for choosing {HOSPITAL_NAME}.

Regards,
{HOSPITAL_NAME}
"""

    try:
        message = MIMEMultipart()

        message["From"] = SMTP_EMAIL
        message["To"] = patient_email
        message["Subject"] = subject

        message.attach(MIMEText(body, "plain"))

        with smtplib.SMTP(
            SMTP_SERVER,
            SMTP_PORT,
            timeout=30
        ) as server:

            server.starttls()

            server.login(
                SMTP_EMAIL,
                SMTP_APP_PASSWORD
            )

            server.send_message(message)

        return True, "Appointment confirmation email sent successfully."

    except smtplib.SMTPAuthenticationError:
        return False, (
            "Gmail authentication failed. "
            "Check your Google App Password."
        )

    except Exception as error:
        return False, f"Email sending failed: {error}"
