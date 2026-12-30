
import re
import streamlit as st
import pandas as pd

from database.db import (
    add_doctor,
    get_doctors,
    get_doctor,
    update_doctor,
    delete_doctor
)


DEPARTMENTS = [
    "General Medicine",
    "Cardiology",
    "Dermatology",
    "Orthopedics",
    "ENT",
    "Neurology",
    "Pediatrics",
    "Gynecology"
]


def valid_email(email):
    if not email:
        return True

    pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
    return bool(re.match(pattern, email))


def valid_phone(phone):
    if not phone:
        return True

    return phone.isdigit() and 7 <= len(phone) <= 15


def doctor_management():

    st.title("🩺 Doctor Management")
    st.caption("Manage hospital doctors, departments and availability.")

    add_tab, view_tab, edit_tab = st.tabs([
        "➕ Add Doctor",
        "👨‍⚕️ View Doctors",
        "⚙️ Edit / Delete"
    ])

    # ----------------------------------
    # ADD DOCTOR
    # ----------------------------------

    with add_tab:

        st.subheader("Register New Doctor")

        with st.form("add_doctor_form", clear_on_submit=True):

            name = st.text_input("Doctor Name *")
            email = st.text_input("Email Address")
            phone = st.text_input("Phone Number")

            department = st.selectbox(
                "Department",
                DEPARTMENTS
            )

            specialization = st.text_input(
                "Specialization"
            )

            qualification = st.text_input(
                "Qualification"
            )

            available = st.checkbox(
                "Available for appointments",
                value=True
            )

            submitted = st.form_submit_button(
                "Add Doctor",
                use_container_width=True
            )

            if submitted:

                if not name.strip():
                    st.error("Doctor name is required.")

                elif not valid_email(email.strip()):
                    st.error("Enter a valid email address.")

                elif not valid_phone(phone.strip()):
                    st.error("Phone number must contain 7–15 digits.")

                else:

                    try:

                        doctor_data = {
                            "name": name.strip(),
                            "email": email.strip(),
                            "phone": phone.strip(),
                            "department": department,
                            "specialization": specialization.strip(),
                            "qualification": qualification.strip(),
                            "available": available
                        }

                        doctor_id = add_doctor(doctor_data)

                        st.success(
                            f"Doctor added successfully! ID: {doctor_id}"
                        )

                        st.rerun()

                    except Exception as error:
                        st.error(f"Could not add doctor: {error}")

    # ----------------------------------
    # VIEW DOCTORS
    # ----------------------------------

    with view_tab:

        st.subheader("Registered Doctors")

        doctors = get_doctors()

        if doctors:

            doctor_data = []

            for doctor in doctors:

                doctor_data.append({
                    "Doctor ID": doctor["id"],
                    "Doctor Name": doctor["name"],
                    "Department": doctor["department"],
                    "Specialization": doctor["specialization"] or "-",
                    "Qualification": doctor["qualification"] or "-",
                    "Phone": doctor["phone"] or "-",
                    "Email": doctor["email"] or "-",
                    "Status": (
                        "Available"
                        if doctor["available"]
                        else "Unavailable"
                    )
                })

            df = pd.DataFrame(doctor_data)

            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )

            available_count = sum(
                1 for doctor in doctors if doctor["available"]
            )

            st.caption(
                f"Total Doctors: {len(doctors)} | "
                f"Available: {available_count} | "
                f"Unavailable: {len(doctors) - available_count}"
            )

        else:

            st.info("No doctors registered yet.")

    # ----------------------------------
    # EDIT / DELETE DOCTORS
    # ----------------------------------

    with edit_tab:

        st.subheader("Manage Doctor Details")

        doctors = get_doctors()

        if not doctors:

            st.info("No doctors available to edit.")

        else:

            options = {
                f"{doctor['name']} - {doctor['department']} "
                f"(ID: {doctor['id']})": doctor["id"]
                for doctor in doctors
            }

            selected = st.selectbox(
                "Select Doctor",
                list(options.keys()),
                key="selected_doctor"
            )

            doctor_id = options[selected]
            doctor = get_doctor(doctor_id)

            if doctor is None:

                st.warning("Doctor details not found.")

            else:

                st.divider()

                st.markdown("### Update Doctor Information")

                with st.form(
                    f"edit_doctor_form_{doctor_id}"
                ):

                    name = st.text_input(
                        "Doctor Name",
                        value=doctor["name"] or ""
                    )

                    email = st.text_input(
                        "Email Address",
                        value=doctor["email"] or ""
                    )

                    phone = st.text_input(
                        "Phone Number",
                        value=doctor["phone"] or ""
                    )

                    department_index = (
                        DEPARTMENTS.index(doctor["department"])
                        if doctor["department"] in DEPARTMENTS
                        else 0
                    )

                    department = st.selectbox(
                        "Department",
                        DEPARTMENTS,
                        index=department_index
                    )

                    specialization = st.text_input(
                        "Specialization",
                        value=doctor["specialization"] or ""
                    )

                    qualification = st.text_input(
                        "Qualification",
                        value=doctor["qualification"] or ""
                    )

                    available = st.checkbox(
                        "Available for appointments",
                        value=bool(doctor["available"])
                    )

                    update_submitted = st.form_submit_button(
                        "Update Doctor",
                        use_container_width=True
                    )

                    if update_submitted:

                        if not name.strip():
                            st.error("Doctor name is required.")

                        elif not valid_email(email.strip()):
                            st.error("Enter a valid email address.")

                        elif not valid_phone(phone.strip()):
                            st.error(
                                "Phone number must contain 7–15 digits."
                            )

                        else:

                            try:

                                updated_data = {
                                    "name": name.strip(),
                                    "email": email.strip(),
                                    "phone": phone.strip(),
                                    "department": department,
                                    "specialization": specialization.strip(),
                                    "qualification": qualification.strip(),
                                    "available": available
                                }

                                update_doctor(
                                    doctor_id,
                                    updated_data
                                )

                                st.success(
                                    "Doctor details updated successfully."
                                )

                                st.rerun()

                            except Exception as error:
                                st.error(
                                    f"Update failed: {error}"
                                )

                st.divider()

                st.markdown("### Delete Doctor")

                st.warning(
                    "Doctors with existing appointments may not be "
                    "deleted. Mark them unavailable instead."
                )

                confirm = st.checkbox(
                    "I confirm that I want to delete this doctor.",
                    key=f"confirm_delete_{doctor_id}"
                )

                if st.button(
                    "🗑️ Delete Doctor",
                    disabled=not confirm,
                    type="secondary",
                    use_container_width=True
                ):

                    try:

                        delete_doctor(doctor_id)

                        st.success(
                            "Doctor deleted successfully."
                        )

                        st.rerun()

                    except Exception as error:

                        st.error(
                            "Unable to delete this doctor. "
                            "They may have linked appointments. "
                            "Mark the doctor as unavailable instead."
                        )

                        st.caption(f"Database detail: {error}")
