
import streamlit as st
from datetime import date

from frontend.chat_manager import send_chat_message
from frontend.ai_engine import suggest_department

from database.db import (
    get_patients,
    get_doctors_by_department,
    get_available_slots,
    add_appointment
)

from frontend.email_service import send_appointment_confirmation


def render_chat(session_id, chat_history=None, language="english"):

    st.title("🤖 AI Patient Assistant")
    st.caption("AI Smart Hospital - Intelligent Appointment Assistant")

    st.info(
        "Describe your health concerns. AI can suggest a hospital "
        "department and help arrange an appointment. "
        "AI does not provide medical diagnosis or prescriptions."
    )

    st.warning(
        "For chest pain, severe breathing difficulty, unconsciousness, "
        "severe bleeding or stroke warning signs, seek emergency medical "
        "care immediately. Do not wait for an online appointment."
    )

    # -----------------------------------------
    # SESSION INITIALIZATION
    # -----------------------------------------

    if "chat_history" not in st.session_state:
        st.session_state.chat_history = chat_history or []

    if "pending_booking" not in st.session_state:
        st.session_state.pending_booking = None

    if "selected_patient_id" not in st.session_state:
        st.session_state.selected_patient_id = None

    if "chat_booking_number" not in st.session_state:
        st.session_state.chat_booking_number = 0

    # -----------------------------------------
    # PATIENT SELECTION
    # -----------------------------------------

    patients = get_patients()

    st.subheader("👤 Select Registered Patient")

    if not patients:
        st.warning("No patients registered. Register a patient first.")
        return

    patient_options = {
        f"{p['patient_code']} - {p['name']}": p["id"]
        for p in patients
    }

    selected_patient_label = st.selectbox(
        "Choose Patient",
        options=list(patient_options.keys()),
        key="chat_patient_select"
    )

    selected_patient_id = patient_options[selected_patient_label]

    patient = next(
        (p for p in patients if p["id"] == selected_patient_id),
        None
    )

    if not patient:
        st.error("Patient details not found.")
        return

    # Reset pending booking when patient changes

    if st.session_state.selected_patient_id != selected_patient_id:

        st.session_state.selected_patient_id = selected_patient_id
        st.session_state.pending_booking = None

        st.session_state.chat_booking_number += 1

    st.caption(
        f"Selected patient: {patient['name']} | "
        f"Patient ID: {patient['patient_code']}"
    )

    st.divider()

    # -----------------------------------------
    # CHAT HISTORY
    # -----------------------------------------

    st.subheader("💬 Chat with AI")

    for item in st.session_state.chat_history:

        role = item.get("role", "assistant")

        if role not in ("user", "assistant"):
            continue

        with st.chat_message(role):
            st.write(item.get("content", ""))

    # -----------------------------------------
    # CHAT INPUT
    # -----------------------------------------

    message = st.chat_input(
        "Describe your symptoms here..."
    )

    if message:

        with st.chat_message("user"):
            st.write(message)

        with st.spinner("AI is responding..."):

            answer, updated_history = send_chat_message(
                session_id=session_id,
                message=message,
                chat_history=st.session_state.chat_history,
                language=language
            )

        st.session_state.chat_history = updated_history

        with st.chat_message("assistant"):
            st.write(answer)

        # Emergency keyword screening

        emergency_keywords = [
            "chest pain",
            "severe breathing",
            "difficulty breathing",
            "cannot breathe",
            "unconscious",
            "severe bleeding",
            "stroke",
            "மார்பு வலி",
            "மூச்சு விட சிரமம்",
            "மூச்சு திணறல்",
            "நினைவிழப்பு",
            "அதிக இரத்தப்போக்கு"
        ]

        message_lower = message.lower()

        if any(
            keyword in message_lower
            for keyword in emergency_keywords
        ):

            st.session_state.pending_booking = None

            st.error(
                "Possible emergency symptoms detected. "
                "Please seek immediate emergency medical care. "
                "Do not wait for a routine appointment."
            )

            st.rerun()

        # AI department suggestion

        with st.spinner("AI is checking the suitable department..."):

            department = suggest_department(
                message,
                language=language
            )

        if department == "EMERGENCY":

            st.session_state.pending_booking = None

            st.error(
                "AI identified a possible emergency. "
                "Please seek immediate medical attention."
            )

        elif department:

            st.session_state.pending_booking = {
                "patient_id": selected_patient_id,
                "symptoms": message,
                "department": department
            }

            st.success(
                f"Suggested department: {department}"
            )

        else:

            st.session_state.pending_booking = None

            st.info(
                "AI could not confidently suggest a department. "
                "Please provide more information or contact hospital staff."
            )

        st.rerun()

    # -----------------------------------------
    # APPOINTMENT BOOKING
    # -----------------------------------------

    pending = st.session_state.pending_booking

    if not pending:
        return

    if pending["patient_id"] != selected_patient_id:

        st.session_state.pending_booking = None

        st.warning("Please select the correct patient.")

        return

    st.divider()

    st.subheader("📅 Book Your Appointment")

    st.info(
        f"AI Suggested Department: {pending['department']}"
    )

    # -----------------------------------------
    # AVAILABLE DOCTORS
    # -----------------------------------------

    doctors = get_doctors_by_department(
        pending["department"]
    )

    # Safety filter for doctor availability

    doctors = [
        doctor for doctor in doctors
        if doctor["available"]
    ]

    if not doctors:

        st.warning(
            "No available doctors found in this department. "
            "Please contact hospital staff."
        )

        return

    doctor_options = {
        f"Dr. {doctor['name']} - "
        f"{doctor['department']} "
        f"(ID: {doctor['id']})": doctor["id"]
        for doctor in doctors
    }

    booking_number = st.session_state.chat_booking_number

    selected_doctor_label = st.selectbox(
        "Select Doctor",
        options=list(doctor_options.keys()),
        key=f"chat_doctor_{booking_number}"
    )

    doctor_id = doctor_options[selected_doctor_label]

    # -----------------------------------------
    # APPOINTMENT DATE
    # -----------------------------------------

    appointment_date = st.date_input(
        "Appointment Date",
        min_value=date.today(),
        value=date.today(),
        key=f"chat_date_{booking_number}"
    )

    # -----------------------------------------
    # AVAILABLE TIME SLOTS
    # -----------------------------------------

    available_slots = get_available_slots(
        doctor_id,
        appointment_date.isoformat()
    )

    if not available_slots:

        st.warning(
            "No available time slots for this doctor on this date. "
            "Please select another date or doctor."
        )

        return

    appointment_time = st.selectbox(
        "Available Appointment Time",
        options=available_slots,
        key=(
            f"chat_time_{booking_number}_"
            f"{doctor_id}_{appointment_date.isoformat()}"
        )
    )

    # -----------------------------------------
    # APPOINTMENT SUMMARY
    # -----------------------------------------

    st.divider()

    st.subheader("Appointment Summary")

    st.write(f"**Patient:** {patient['name']}")

    st.write(f"**Patient ID:** {patient['patient_code']}")

    st.write(f"**Department:** {pending['department']}")

    st.write(f"**Doctor:** {selected_doctor_label}")

    st.write(f"**Date:** {appointment_date}")

    st.write(f"**Time:** {appointment_time}")

    st.caption(
        "Please verify all details before confirming."
    )

    confirmation = st.checkbox(
        "I confirm that I want to book this appointment.",
        key=f"chat_confirmation_{booking_number}"
    )

    # -----------------------------------------
    # CONFIRM APPOINTMENT
    # -----------------------------------------

    if st.button(
        "✅ Confirm & Book Appointment",
        type="primary",
        use_container_width=True,
        disabled=not confirmation
    ):

        appointment_data = {
            "patient_id": selected_patient_id,
            "doctor_id": doctor_id,
            "symptoms": pending["symptoms"],
            "suggested_department": pending["department"],
            "appointment_date": appointment_date.isoformat(),
            "appointment_time": appointment_time
        }

        try:

            with st.spinner("Booking your appointment..."):

                appointment_id = add_appointment(
                    appointment_data
                )

            st.success(
                f"Appointment booked successfully! "
                f"Appointment ID: {appointment_id}"
            )

            # ---------------------------------
            # EMAIL CONFIRMATION
            # ---------------------------------

            if patient["email"]:

                doctor_name = next(
                    (
                        doctor["name"]
                        for doctor in doctors
                        if doctor["id"] == doctor_id
                    ),
                    "Hospital Doctor"
                )

                try:

                    email_result = send_appointment_confirmation(
                        patient_email=patient["email"],
                        patient_name=patient["name"],
                        doctor_name=doctor_name,
                        department=pending["department"],
                        appointment_date=appointment_date.isoformat(),
                        appointment_time=appointment_time,
                        appointment_id=appointment_id
                    )

                    if isinstance(email_result, tuple):

                        email_ok, email_message = email_result

                        if email_ok:
                            st.success(email_message)
                        else:
                            st.warning(
                                "Appointment booked, but email was not sent: "
                                + str(email_message)
                            )

                    else:

                        st.info(
                            "Appointment booked. "
                            "Please verify email delivery in your SMTP logs."
                        )

                except Exception as email_error:

                    st.warning(
                        "Appointment booked successfully, "
                        "but confirmation email failed."
                    )

                    st.caption(str(email_error))

            else:

                st.warning(
                    "Patient email is not registered. "
                    "No confirmation email was sent."
                )

            # Clear pending booking after successful booking

            st.session_state.pending_booking = None

            st.session_state.chat_booking_number += 1

            st.rerun()

        except ValueError as error:

            st.error(str(error))

        except Exception as error:

            st.error(
                f"Appointment booking failed: {error}"
            )
