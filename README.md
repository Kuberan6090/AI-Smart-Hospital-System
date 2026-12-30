
# AI-Smart-Hospital
AI Smart Hospital Management System – An intelligent healthcare platform designed to streamline hospital operations, patient management, appointments, and healthcare services using AI technology.

# AI Smart Hospital System

A local hospital management demo built using
Python, Streamlit, SQLite and Ollama AI.

## Technologies

- Python
- Streamlit
- SQLite
- Ollama
- Llama 3.2
- Pandas
- Requests

## Features

1. Patient Management
2. Doctor Management
3. Appointment Management
4. AI Patient Assistant
5. Chat History
6. Hospital Dashboard

## Setup

### 1. Create virtual environment

python -m venv .venv

### 2. Activate environment

Linux:

source .venv/bin/activate

### 3. Install packages

pip install -r requirements.txt

### 4. Configure Ollama

ollama pull llama3.2

### 5. Start Ollama

ollama serve

If Ollama is already running as a service,
you do not need to start it again.

### 6. Run application

python -m streamlit run frontend/streamlit_app.py

## Database

SQLite database is automatically created at:

database/hospital.db

## Disclaimer

This is a demonstration application.
It is not a clinical diagnosis or emergency
triage system. Use synthetic data only.# AI-Smart-Hospital-System
