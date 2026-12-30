
import streamlit as st
import pandas as pd
import re

from database.db import (
    add_patient,
    get_patients,
    get_patient,
    search_patients,
    update_patient,
    delete_patient
)


def valid_phone(phone):
    return phone.isdigit() and 7 <= len(phone) <= 15


def valid_email(email):
    if not email:
        return True

    return re.match(
        r"^[^@\s]+@[^@\s]+\.[^@\s]+$",
        email
    ) is not None


def patient_management():

    st.title("👥 Patient Management")
    st.caption("Register and manage hospital patient records")

    add_tab, view_tab, edit_tab = st.tabs([
        "➕ Add Patient",
        "📋 All Patients",
        "✏️ Edit / Delete"
    ])

    # -----------------------------------
    # ADD PATIENT
    # -----------------------------------

    with add_tab:

        st.subheader("New Patient Registration")

        with st.form("add_patient_form"):

            name = st.text_input("Patient Name *")

            age = st.number_input(
                "Age",
                min_value=0,
                max_value=120,
                value=25
            )

            gender = st.selectbox(
                "Gender",
                ["Male", "Female", "Other", "Prefer not to say"]
            )

            phone = st.text_input("Phone Number *")

            email = st.text_input("Email")

            address = st.text_area("Address")

            symptoms = st.text_area(
                "Patient Reported Symptoms",
                help="Enter only information needed for hospital administration."
            )

            submitted = st.form_submit_button(
                "Register Patient",
                type="primary"
            )

            if submitted:

                name = name.strip()
                phone = phone.strip()
                email = email.strip()

                if not name or not phone:

                    st.error("Name and phone number are required.")

                elif not valid_phone(phone):

                    st.error("Enter a valid phone number.")

                elif not valid_email(email):

                    st.error("Enter a valid email address.")

                else:

                    try:

                        code = add_patient({
                            "name": name,
                            "age": age,
                            "gender": gender,
                            "phone": phone,
                            "email": email,
                            "address": address.strip(),
                            "symptoms": symptoms.strip()
                        })

                        st.success(
                            f"Patient registered successfully! Patient ID: {code}"
                        )

                    except Exception as error:

                        st.error(
                            f"Registration failed: {error}"
                        )

    # -----------------------------------
    # VIEW PATIENTS
    # -----------------------------------

    with view_tab:

        st.subheader("All Registered Patients")

        keyword = st.text_input(
            "Search Patient ID, Name or Phone",
            key="patient_search"
        )

        patients = (
            search_patients(keyword.strip())
            if keyword.strip()
            else get_patients()
        )

        st.metric(
            "Patients Found",
            len(patients)
        )

        if patients:

            rows = [
                {
                    "Patient ID": p["patient_code"],
                    "Name": p["name"],
                    "Age": p["age"],
                    "Gender": p["gender"],
                    "Phone": p["phone"],
                    "Registered": p["created_at"]
                }
                for p in patients
            ]

            st.dataframe(
                pd.DataFrame(rows),
                use_container_width=True,
                hide_index=True
            )

            with st.expander("View Full Patient Details"):

                codes = [
                    p["patient_code"]
                    for p in patients
                ]

                selected = st.selectbox(
                    "Select Patient ID",
                    codes,
                    key="view_patient_code"
                )

                patient = next(
                    p for p in patients
                    if p["patient_code"] == selected
                )

                st.write(f"**Patient ID:** {patient['patient_code']}")
                st.write(f"**Name:** {patient['name']}")
                st.write(f"**Age:** {patient['age']}")
                st.write(f"**Gender:** {patient['gender']}")
                st.write(f"**Phone:** {patient['phone']}")
                st.write(f"**Email:** {patient['email'] or '-'}")
                st.write(f"**Address:** {patient['address'] or '-'}")
                st.write(
                    f"**Reported symptoms:** {patient['symptoms'] or '-'}"
                )

        else:

            st.info("No patient records found.")

    # -----------------------------------
    # EDIT / DELETE PATIENT
    # -----------------------------------

    with edit_tab:

        st.subheader("Edit or Delete Patient")

        patients = get_patients()

        if not patients:

            st.info("No patients registered.")

        else:

            options = {
                f"{p['patient_code']} - {p['name']}": p["id"]
                for p in patients
            }

            selected = st.selectbox(
                "Select Patient",
                list(options.keys()),
                key="edit_patient_select"
            )

            patient_id = options[selected]

            patient = get_patient(patient_id)

            if patient:

                with st.form("edit_patient_form"):

                    name = st.text_input(
                        "Name",
                        patient["name"]
                    )

                    age = st.number_input(
                        "Age",
                        min_value=0,
                        max_value=120,
                        value=int(patient["age"] or 0)
                    )

                    genders = [
                        "Male",
                        "Female",
                        "Other",
                        "Prefer not to say"
                    ]

                    current_gender = (
                        patient["gender"] or "Prefer not to say"
                    )

                    gender_index = (
                        genders.index(current_gender)
                        if current_gender in genders
                        else 3
                    )

                    gender = st.selectbox(
                        "Gender",
                        genders,
                        index=gender_index
                    )

                    phone = st.text_input(
                        "Phone",
                        patient["phone"]
                    )

                    email = st.text_input(
                        "Email",
                        patient["email"] or ""
                    )

                    address = st.text_area(
                        "Address",
                        patient["address"] or ""
                    )

                    symptoms = st.text_area(
                        "Symptoms",
                        patient["symptoms"] or ""
                    )

                    update_clicked = st.form_submit_button(
                        "Update Patient",
                        type="primary"
                    )

                    if update_clicked:

                        name = name.strip()
                        phone = phone.strip()
                        email = email.strip()

                        if not name or not phone:

                            st.error(
                                "Name and phone are required."
                            )

                        elif not valid_phone(phone):

                            st.error(
                                "Enter a valid phone number."
                            )

                        elif not valid_email(email):

                            st.error(
                                "Enter a valid email address."
                            )

                        else:

                            try:

                                update_patient(patient_id, {
                                    "name": name,
                                    "age": age,
                                    "gender": gender,
                                    "phone": phone,
                                    "email": email,
                                    "address": address.strip(),
                                    "symptoms": symptoms.strip()
                                })

                                st.success(
                                    "Patient updated successfully."
                                )

                                st.rerun()

                            except Exception as error:

                                st.error(
                                    f"Update failed: {error}"
                                )

                st.divider()

                st.subheader("Delete Patient")

                confirm = st.checkbox(
                    "I confirm deletion of this patient record",
                    key=f"delete_patient_{patient_id}"
                )

                if st.button(
                    "🗑️ Delete Patient",
                    disabled=not confirm,
                    type="secondary"
                ):

                    try:

                        deleted = delete_patient(patient_id)

                        if deleted:
                            st.success("Patient deleted successfully.")
                        else:
                            st.warning("Patient record not found.")

                        st.rerun()

                    except Exception:

                        st.error(
                            "This patient has linked appointments. "
                            "Cancel or reassign them before deletion."
                        )
