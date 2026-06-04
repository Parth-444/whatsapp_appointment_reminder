from __future__ import annotations

from datetime import date, datetime, time

import requests
import streamlit as st


API_BASE_URL = "http://127.0.0.1:8000"

st.set_page_config(page_title="Appointment Booking", page_icon="📅", layout="centered")

def format_appointment_datetime(value: str) -> str:
    appointment_datetime = datetime.fromisoformat(value)
    return appointment_datetime.strftime("%d %B %Y, %I:%M %p").lstrip("0")


def render_create_appointment_page() -> None:
    st.title("Appointment Booking")
    st.write("Fill out the form below to create an appointment.")

    with st.form("appointment_form"):
        name = st.text_input("Name")
        phone_number = st.text_input("Phone Number", placeholder="+918126468387")
        appointment_day = st.date_input("Appointment Date", min_value=date.today())
        appointment_time = st.time_input("Appointment Time", value=time(hour=9, minute=0))
        submitted = st.form_submit_button("Create Appointment")

    if submitted:
        appointment_datetime = datetime.combine(appointment_day, appointment_time)
        payload = {
            "name": name.strip(),
            "phone_number": phone_number.strip(),
            "appointment_date": appointment_datetime.isoformat(),
        }

        try:
            response = requests.post(
                f"{API_BASE_URL}/appointments",
                json=payload,
                timeout=10,
            )
        except requests.RequestException as exc:
            st.error(f"Could not connect to the backend: {exc}")
        else:
            if response.status_code == 201:
                st.success("Appointment created successfully.")
            else:
                try:
                    error_detail = response.json()
                except ValueError:
                    error_detail = response.text
                st.error(f"Failed to create appointment: {error_detail}")


def render_dashboard_page() -> None:
    st.title("Appointments Dashboard")
    st.write("View all scheduled appointments.")

    try:
        response = requests.get(f"{API_BASE_URL}/appointments", timeout=10)
    except requests.RequestException as exc:
        st.error(f"Could not connect to the backend: {exc}")
        return

    if response.status_code != 200:
        try:
            error_detail = response.json()
        except ValueError:
            error_detail = response.text
        st.error(f"Failed to fetch appointments: {error_detail}")
        return

    appointments = response.json()
    if not appointments:
        st.info("No appointments have been created yet.")
        return

    dashboard_rows = [
        {
            "ID": appointment["id"],
            "Name": appointment["name"],
            "Phone Number": appointment["phone_number"],
            "Appointment": format_appointment_datetime(appointment["appointment_date"]),
        }
        for appointment in appointments
    ]
    st.table(dashboard_rows)


page = st.sidebar.radio("Navigation", ["Create Appointment", "Dashboard"])

if page == "Create Appointment":
    render_create_appointment_page()
else:
    render_dashboard_page()
