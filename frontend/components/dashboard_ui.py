
import streamlit as st
import pandas as pd

from database.db import (
    get_total_patients,
    get_total_doctors,
    get_total_appointments,
    get_patients,
    get_appointments
)


def dashboard_ui():

    st.title("🏥 AI Smart Hospital Dashboard")
    st.caption("Hospital overview and activity monitoring")

    # -----------------------------------
    # Dashboard Statistics
    # -----------------------------------

    total_patients = get_total_patients()
    total_doctors = get_total_doctors()
    total_appointments = get_total_appointments()

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "👥 Total Patients",
        total_patients
    )

    col2.metric(
        "🩺 Total Doctors",
        total_doctors
    )

    col3.metric(
        "📅 Total Appointments",
        total_appointments
    )

    st.divider()

    # -----------------------------------
    # Recent Patient Registrations
    # -----------------------------------

    st.subheader("👥 Recent Patient Registrations")

    patients = get_patients()

    if patients:

        rows = [
            {
                "Patient ID": p["patient_code"],
                "Name": p["name"],
                "Phone": p["phone"],
                "Email": p["email"],
                "Registered": p["created_at"]
            }
            for p in patients[:10]
        ]

        st.dataframe(
            pd.DataFrame(rows),
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info("No patients registered yet.")

    st.divider()

    # -----------------------------------
    # Recent Appointments
    # -----------------------------------

    st.subheader("📅 Recent Appointments")

    appointments = get_appointments()

    if appointments:

        appointment_rows = [
            {
                "Appointment ID": a["id"],
                "Patient": a["patient_name"],
                "Doctor": a["doctor_name"],
                "Department": a["department"],
                "Date": a["appointment_date"],
                "Time": a["appointment_time"],
                "Status": a["status"]
            }
            for a in appointments[:10]
        ]

        st.dataframe(
            pd.DataFrame(appointment_rows),
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info("No appointments booked yet.")

    st.divider()

    # -----------------------------------
    # Hospital Summary
    # -----------------------------------

    st.subheader("📊 Hospital Summary")

    summary_col1, summary_col2 = st.columns(2)

    with summary_col1:

        st.write("**Patient Registration**")

        if total_patients > 0:
            st.progress(1.0)
            st.caption(
                f"{total_patients} registered patients"
            )
        else:
            st.caption("Waiting for patient registrations.")

    with summary_col2:

        st.write("**Appointment Activity**")

        if total_appointments > 0:
            st.progress(1.0)
            st.caption(
                f"{total_appointments} appointments recorded"
            )
        else:
            st.caption("No appointments recorded yet.")
