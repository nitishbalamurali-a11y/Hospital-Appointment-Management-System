"""
Hospital Appointment Management System
Python 3.10+ | Command-line application | JSON file storage
"""

import json
from pathlib import Path
from datetime import datetime

DATA_FILE = Path(__file__).with_name("hospital_data.json")
TIME_FORMAT = "%Y-%m-%d %H:%M"


def load_data():
    if not DATA_FILE.exists():
        return {"patients": {}, "appointments": []}
    try:
        with DATA_FILE.open("r", encoding="utf-8") as file:
            data = json.load(file)
        data.setdefault("patients", {})
        data.setdefault("appointments", [])
        return data
    except (json.JSONDecodeError, OSError):
        print("Warning: Data file could not be read. Starting with empty data.")
        return {"patients": {}, "appointments": []}


def save_data(data):
    temporary = DATA_FILE.with_suffix(".tmp")
    with temporary.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)
    temporary.replace(DATA_FILE)


def read_nonempty(prompt):
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("This field cannot be empty.")


def read_age():
    while True:
        try:
            age = int(input("Age: ").strip())
            if 0 < age <= 120:
                return age
            print("Enter an age between 1 and 120.")
        except ValueError:
            print("Enter a valid whole number.")


def read_phone():
    while True:
        phone = input("Phone number: ").strip()
        digits = phone.replace("+", "").replace("-", "").replace(" ", "")
        if digits.isdigit() and 10 <= len(digits) <= 13:
            return phone
        print("Enter a valid phone number (10–13 digits, optional + or -).")


def read_datetime():
    while True:
        value = input("Appointment date and time (YYYY-MM-DD HH:MM): ").strip()
        try:
            appointment_time = datetime.strptime(value, TIME_FORMAT)
            if appointment_time <= datetime.now():
                print("Choose a future date and time.")
                continue
            return value
        except ValueError:
            print("Invalid format. Example: 2026-12-20 10:30")


def add_patient(data):
    print("\n--- Add Patient ---")
    patient_id = read_nonempty("Patient ID: ")
    if patient_id in data["patients"]:
        print("That Patient ID already exists.")
        return
    data["patients"][patient_id] = {
        "name": read_nonempty("Name: "),
        "age": read_age(),
        "phone": read_phone()
    }
    save_data(data)
    print("Patient details saved successfully.")


def schedule_appointment(data):
    print("\n--- Schedule Appointment ---")
    patient_id = read_nonempty("Patient ID: ")
    if patient_id not in data["patients"]:
        print("Patient not found. Add the patient first.")
        return

    appointment_id = f"A{max([int(a['id'][1:]) for a in data['appointments'] if a['id'][1:].isdigit()] or [0]) + 1:04d}"
    doctor = read_nonempty("Doctor name: ")
    specialty = read_nonempty("Specialization: ")
    date_time = read_datetime()

    conflict = any(
        a["doctor"].casefold() == doctor.casefold()
        and a["date_time"] == date_time
        and a["status"] == "Booked"
        for a in data["appointments"]
    )
    if conflict:
        print("This doctor already has a booked appointment at that time.")
        return

    data["appointments"].append({
        "id": appointment_id,
        "patient_id": patient_id,
        "doctor": doctor,
        "specialty": specialty,
        "date_time": date_time,
        "status": "Booked"
    })
    save_data(data)
    print(f"Appointment booked. Appointment ID: {appointment_id}")


def display_appointments(data):
    print("\n--- All Appointments ---")
    if not data["appointments"]:
        print("No appointments found.")
        return
    print(f"{'Appt ID':<10} {'Patient ID':<12} {'Patient Name':<20} {'Doctor':<18} {'Date & Time':<18} {'Status'}")
    print("-" * 100)
    for appointment in sorted(data["appointments"], key=lambda item: item["date_time"]):
        patient = data["patients"].get(appointment["patient_id"], {})
        print(
            f"{appointment['id']:<10} {appointment['patient_id']:<12} "
            f"{patient.get('name', 'Unknown'):<20} {appointment['doctor']:<18} "
            f"{appointment['date_time']:<18} {appointment['status']}"
        )


def search_by_patient(data):
    print("\n--- Search by Patient ID ---")
    patient_id = read_nonempty("Patient ID: ")
    matches = [a for a in data["appointments"] if a["patient_id"] == patient_id]
    if not matches:
        print("No appointments found for this Patient ID.")
        return
    patient = data["patients"].get(patient_id, {})
    print(f"Patient: {patient.get('name', 'Unknown')} | Age: {patient.get('age', '-')}")
    for a in matches:
        print(f"{a['id']} | Dr. {a['doctor']} ({a['specialty']}) | {a['date_time']} | {a['status']}")


def find_appointment(data):
    appointment_id = read_nonempty("Appointment ID: ").upper()
    for appointment in data["appointments"]:
        if appointment["id"].upper() == appointment_id:
            return appointment
    print("Appointment ID not found.")
    return None


def reschedule_appointment(data):
    print("\n--- Reschedule Appointment ---")
    appointment = find_appointment(data)
    if not appointment:
        return
    if appointment["status"] != "Booked":
        print("Only booked appointments can be rescheduled.")
        return
    new_time = read_datetime()
    conflict = any(
        a is not appointment
        and a["doctor"].casefold() == appointment["doctor"].casefold()
        and a["date_time"] == new_time
        and a["status"] == "Booked"
        for a in data["appointments"]
    )
    if conflict:
        print("This doctor already has a booked appointment at that time.")
        return
    appointment["date_time"] = new_time
    save_data(data)
    print("Appointment rescheduled successfully.")


def cancel_appointment(data):
    print("\n--- Cancel Appointment ---")
    appointment = find_appointment(data)
    if not appointment:
        return
    if appointment["status"] == "Cancelled":
        print("This appointment is already cancelled.")
        return
    appointment["status"] = "Cancelled"
    save_data(data)
    print("Appointment cancelled successfully.")


def appointment_count(data):
    total = sum(1 for a in data["appointments"] if a["status"] == "Booked")
    print(f"\nTotal currently booked appointments: {total}")


def main():
    actions = {
        "1": add_patient,
        "2": schedule_appointment,
        "3": display_appointments,
        "4": search_by_patient,
        "5": reschedule_appointment,
        "6": cancel_appointment,
        "7": appointment_count
    }
    while True:
        print("""
========== HOSPITAL APPOINTMENT MANAGEMENT ==========
1. Add patient details
2. Schedule appointment
3. Display all appointments
4. Search appointments by Patient ID
5. Reschedule appointment
6. Cancel appointment
7. Display total booked appointments
0. Exit
=====================================================
""")
        choice = input("Enter your choice: ").strip()
        if choice == "0":
            print("Thank you for using the system.")
            break
        action = actions.get(choice)
        if action:
            data = load_data()
            action(data)
        else:
            print("Invalid choice. Select 0–7.")


if __name__ == "__main__":
    main()
