
import streamlit as st
import pandas as pd

from datetime import date, time

from database.db import (
    get_patients,
    get_doctors,
    get_appointments,
    get_appointment,
    get_available_slots,
    add_appointment,
    update_appointment_time,
    cancel_appointment
)

from frontend.ai_engine import suggest_department
from frontend.email_service import send_appointment_confirmation


def appointments_management():

    st.title("📅 Appointment Management")
    st.caption("Book, manage and track hospital appointments.")

    book_tab, records_tab, change_tab = st.tabs([
        "📅 Book Appointment",
        "📋 Appointment Records",
        "⚙️ Change / Cancel"
    ])

    patients = get_patients()
    doctors = get_doctors()

    # ==========================================
    # BOOK APPOINTMENT
    # ==========================================

    with book_tab:

        st.subheader("New Appointment")

        if not patients:
            st.warning("Register a patient first.")

        elif not doctors:
            st.warning("Add doctors first.")

        else:

            patient_options = {
                f"{p['patient_code']} - {p['name']}": p["id"]
                for p in patients
            }

            selected_patient = st.selectbox(
                "Select Patient",
                list(patient_options.keys()),
                key="booking_patient"
            )

            patient_id = patient_options[selected_patient]

            patient = next(
                p for p in patients if p["id"] == patient_id
            )

            st.info(
                f"Patient: {patient['name']} | "
                f"Patient ID: {patient['patient_code']}"
            )

            symptoms = st.text_area(
                "Patient Reported Symptoms",
                value=patient["symptoms"] or "",
                key="booking_symptoms"
            )

            # AI department suggestion

            if st.button(
                "🤖 Ask AI for Department Suggestion",
                use_container_width=True
            ):

                if not symptoms.strip():

                    st.warning("Enter patient symptoms first.")

                else:

                    with st.spinner("AI is reviewing the information..."):

                        suggestion = suggest_department(symptoms)

                        st.session_state["appointment_suggestion"] = suggestion
                        st.session_state["appointment_suggestion_checked"] = True

            suggestion = st.session_state.get(
                "appointment_suggestion"
            )

            if st.session_state.get(
                "appointment_suggestion_checked", False
            ):

                if suggestion == "EMERGENCY":

                    st.error(
                        "Emergency symptoms may require immediate medical "
                        "attention. Do not wait for an appointment. "
                        "Contact emergency services or visit the nearest "
                        "emergency department."
                    )

                elif suggestion:

                    st.info(
                        f"AI department suggestion: {suggestion}. "
                        "This is an administrative suggestion, not a diagnosis. "
                        "Hospital staff must confirm the department."
                    )

                else:

                    st.warning(
                        "AI could not suggest a department. "
                        "Please ask qualified hospital staff."
                    )

            # Only available doctors

            available_doctors = [
                d for d in doctors if d["available"]
            ]

            doctor_departments = sorted({
                d["department"] for d in available_doctors
            })

            if not doctor_departments:

                st.warning("No available doctors. Add or enable a doctor.")

            elif suggestion == "EMERGENCY":

                st.error(
                    "Online appointment booking is paused for this request. "
                    "Please seek immediate emergency care."
                )

            else:

                default_department = (
                    suggestion
                    if suggestion in doctor_departments
                    else doctor_departments[0]
                )

                department = st.selectbox(
                    "Confirm Department",
                    doctor_departments,
                    index=doctor_departments.index(default_department),
                    key="booking_department"
                )

                department_doctors = [
                    d for d in available_doctors
                    if d["department"] == department
                ]

                doctor_options = {
                    f"{d['name']} - {d['specialization'] or 'Doctor'} "
                    f"(ID: {d['id']})": d["id"]
                    for d in department_doctors
                }

                selected_doctor = st.selectbox(
                    "Select Doctor",
                    list(doctor_options.keys()),
                    key="booking_doctor"
                )

                doctor_id = doctor_options[selected_doctor]

                appointment_date = st.date_input(
                    "Appointment Date",
                    min_value=date.today(),
                    value=date.today(),
                    key="booking_date"
                )

                # Fetch available time slots from database

                slots = get_available_slots(
                    doctor_id,
                    appointment_date.isoformat()
                )

                if not slots:

                    st.warning(
                        "No available time slots for this doctor "
                        "on the selected date. Choose another date or doctor."
                    )

                else:

                    appointment_time = st.selectbox(
                        "Available Time Slots",
                        slots,
                        key="booking_time"
                    )

                    st.divider()

                    st.markdown("### Confirm Appointment")

                    st.caption(
                        "Please verify the patient, doctor, date and time "
                        "before booking."
                    )

                    confirm_booking = st.checkbox(
                        "I confirm that the appointment details are correct.",
                        key="confirm_new_appointment"
                    )

                    if st.button(
                        "✅ Book Appointment",
                        disabled=not confirm_booking,
                        use_container_width=True
                    ):

                        try:

                            appointment_data = {
                                "patient_id": patient_id,
                                "doctor_id": doctor_id,
                                "symptoms": symptoms.strip(),
                                "suggested_department": (
                                    suggestion
                                    if suggestion in doctor_departments
                                    else department
                                ),
                                "appointment_date": appointment_date.isoformat(),
                                "appointment_time": appointment_time
                            }

                            appointment_id = add_appointment(
                                appointment_data
                            )

                            st.success(
                                f"Appointment booked successfully! "
                                f"Appointment ID: {appointment_id}"
                            )

                            # Send confirmation email

                            if patient["email"]:

                                try:

                                    send_appointment_confirmation(
                                        patient_email=patient["email"],
                                        patient_name=patient["name"],
                                        doctor_name=department_doctors[
                                            [
                                                d["id"] for d in department_doctors
                                            ].index(doctor_id)
                                        ]["name"],
                                        department=department,
                                        appointment_date=appointment_date.isoformat(),
                                        appointment_time=appointment_time,
                                        appointment_id=appointment_id
                                    )

                                    st.success(
                                        "Appointment confirmation email sent."
                                    )

                                except Exception as email_error:

                                    st.warning(
                                        "Appointment was booked, but email "
                                        "could not be sent."
                                    )

                                    st.caption(str(email_error))

                            else:

                                st.info(
                                    "Patient email is not registered. "
                                    "No confirmation email was sent."
                                )

                            st.session_state["confirm_new_appointment"] = False

                        except Exception as error:

                            st.error(
                                f"Booking failed: {error}"
                            )

    # ==========================================
    # APPOINTMENT RECORDS
    # ==========================================

    with records_tab:

        st.subheader("All Appointment Records")

        appointments = get_appointments()

        if appointments:

            records = []

            for appointment in appointments:

                records.append({
                    "Appointment ID": appointment["id"],
                    "Patient ID": appointment["patient_code"],
                    "Patient": appointment["patient_name"],
                    "Doctor": appointment["doctor_name"],
                    "Department": appointment["department"],
                    "Date": appointment["appointment_date"],
                    "Time": appointment["appointment_time"],
                    "Status": appointment["status"]
                })

            df = pd.DataFrame(records)

            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )

            st.caption(
                f"Total appointments: {len(appointments)}"
            )

        else:

            st.info("No appointments found.")

    # ==========================================
    # CHANGE / CANCEL APPOINTMENT
    # ==========================================

    with change_tab:

        st.subheader("Change or Cancel Appointment")

        appointments = [
            a for a in get_appointments()
            if a["status"] == "Scheduled"
        ]

        if not appointments:

            st.info("No active appointments available.")

        else:

            appointment_options = {
                f"#{a['id']} - {a['patient_name']} - "
                f"{a['appointment_date']} {a['appointment_time']}": a["id"]
                for a in appointments
            }

            selected = st.selectbox(
                "Select Appointment",
                list(appointment_options.keys()),
                key="manage_appointment"
            )

            appointment_id = appointment_options[selected]

            appointment = get_appointment(appointment_id)

            if appointment:

                st.info(
                    f"Patient: {appointment['patient_name']} | "
                    f"Doctor: {appointment['doctor_name']} | "
                    f"Date: {appointment['appointment_date']} | "
                    f"Time: {appointment['appointment_time']}"
                )

                available_doctors = [
                    d for d in get_doctors()
                    if d["available"]
                ]

                doctor_options = {
                    f"{d['name']} - {d['department']} "
                    f"(ID: {d['id']})": d["id"]
                    for d in available_doctors
                }

                if not doctor_options:

                    st.warning("No available doctors.")

                else:

                    doctor_ids = list(doctor_options.values())

                    current_index = (
                        doctor_ids.index(appointment["doctor_id"])
                        if appointment["doctor_id"] in doctor_ids
                        else 0
                    )

                    selected_doctor = st.selectbox(
                        "Change Doctor",
                        list(doctor_options.keys()),
                        index=current_index,
                        key=f"change_doctor_{appointment_id}"
                    )

                    new_doctor_id = doctor_options[selected_doctor]

                    new_date = st.date_input(
                        "New Appointment Date",
                        value=max(
                            date.today(),
                            date.fromisoformat(
                                appointment["appointment_date"]
                            )
                        ),
                        min_value=date.today(),
                        key=f"new_date_{appointment_id}"
                    )

                    # Get available slots for selected doctor/date

                    new_slots = get_available_slots(
                        new_doctor_id,
                        new_date.isoformat()
                    )

                    if new_slots:

                        new_time = st.selectbox(
                            "New Available Time",
                            new_slots,
                            key=f"new_time_{appointment_id}"
                        )

                        if st.button(
                            "🔄 Update Appointment",
                            use_container_width=True
                        ):

                            try:

                                update_appointment_time(
                                    appointment_id,
                                    new_doctor_id,
                                    new_date.isoformat(),
                                    new_time
                                )

                                st.success(
                                    "Appointment updated successfully."
                                )

                                st.rerun()

                            except Exception as error:

                                st.error(
                                    f"Update failed: {error}"
                                )

                    else:

                        st.warning(
                            "No available slots for the selected doctor "
                            "and date."
                        )

                st.divider()

                st.markdown("### Cancel Appointment")

                confirm_cancel = st.checkbox(
                    "I confirm cancellation of this appointment.",
                    key=f"cancel_confirm_{appointment_id}"
                )

                if st.button(
                    "❌ Cancel Appointment",
                    disabled=not confirm_cancel,
                    use_container_width=True
                ):

                    try:

                        cancel_appointment(appointment_id)

                        st.success(
                            "Appointment cancelled successfully."
                        )

                        st.rerun()

                    except Exception as error:

                        st.error(
                            f"Cancellation failed: {error}"
                        )
