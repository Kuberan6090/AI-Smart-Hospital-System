
import os
import requests
from dotenv import load_dotenv

load_dotenv()

OLLAMA_BASE_URL = os.getenv(
    "OLLAMA_BASE_URL",
    "http://localhost:11434"
)

OLLAMA_MODEL = os.getenv(
    "OLLAMA_MODEL",
    "llama3.2"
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

SYSTEM_PROMPT = """
You are the AI assistant for AI Smart Hospital.

Your responsibilities:
1. Communicate politely with patients.
2. Understand the patient's reported symptoms.
3. Suggest an appropriate hospital department for appointment purposes.
4. Never claim to diagnose a disease.
5. Never prescribe medicines or treatments.
6. Never guarantee that a department suggestion is medically correct.
7. Ask simple follow-up questions when necessary.
8. Do not book appointments without explicit patient confirmation.

IMPORTANT EMERGENCY SAFETY:
If a patient reports chest pain, severe breathing difficulty,
unconsciousness, severe bleeding, or stroke warning signs,
tell them to seek immediate emergency medical care.
Do not continue normal appointment booking for an emergency.

Available departments:
General Medicine, Cardiology, Dermatology, Orthopedics,
ENT, Neurology, Pediatrics, Gynecology.

Explain that department suggestions are administrative guidance
and not a medical diagnosis.
"""


def generate_response(chat_history, language="english"):
    """
    Generate an AI response using Ollama.
    """

    language_instruction = (
        "Respond in simple Tamil."
        if language.lower() == "tamil"
        else "Respond in simple English."
    )

    messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT + "\n" + language_instruction
        }
    ]

    for item in chat_history:
        role = item.get("role")
        content = item.get("content", "")

        if role in ["user", "assistant"]:
            messages.append({
                "role": role,
                "content": content
            })

    try:
        response = requests.post(
            f"{OLLAMA_BASE_URL}/api/chat",
            json={
                "model": OLLAMA_MODEL,
                "messages": messages,
                "stream": False
            },
            timeout=120
        )

        response.raise_for_status()

        result = response.json()

        return result.get(
            "message", {}
        ).get(
            "content",
            "Sorry, I couldn't generate a response."
        )

    except requests.exceptions.ConnectionError:
        return (
            "AI server connection failed. "
            "Please check whether Ollama is running."
        )

    except requests.exceptions.Timeout:
        return "AI response timed out. Please try again."

    except requests.exceptions.RequestException as error:
        return f"AI service error: {error}"

    except (ValueError, KeyError):
        return "Invalid response received from AI server."


def suggest_department(symptoms, language="english"):
    """
    Suggest a hospital department based on patient-reported symptoms.
    This is not a medical diagnosis.
    """

    if not symptoms or not symptoms.strip():
        return None

    prompt = f"""
    Patient-reported symptoms:
    {symptoms}

    Select the most relevant department for appointment routing.

    Choose ONLY one department from this list:
    {", ".join(DEPARTMENTS)}

    If the information is insufficient, return:
    NEED_MORE_INFO

    If this appears to be an emergency, return:
    EMERGENCY

    Return only the department name or one of the two special values.
    Do not provide a diagnosis.
    """

    try:
        response = requests.post(
            f"{OLLAMA_BASE_URL}/api/chat",
            json={
                "model": OLLAMA_MODEL,
                "messages": [
                    {
                        "role": "system",
                        "content": (
                            "You are an administrative hospital "
                            "department-routing assistant. "
                            "Never diagnose or prescribe."
                        )
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "stream": False
            },
            timeout=120
        )

        response.raise_for_status()

        result = response.json()

        answer = result.get(
            "message", {}
        ).get(
            "content", ""
        ).strip()

        normalized = answer.casefold()

        if "emergency" in normalized:
            return "EMERGENCY"

        if "need_more_info" in normalized:
            return None

        for department in DEPARTMENTS:
            if department.casefold() == normalized:
                return department

        return None

    except requests.exceptions.RequestException:
        return None

    except (ValueError, KeyError):
        return None


def check_ollama_connection():
    """
    Check Ollama server availability.
    """

    try:
        response = requests.get(
            f"{OLLAMA_BASE_URL}/api/tags",
            timeout=5
        )

        response.raise_for_status()

        return True

    except requests.exceptions.RequestException:
        return False
