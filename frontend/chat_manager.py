
from frontend.ai_engine import generate_response
from database.db import save_message, get_history


def send_chat_message(
    session_id,
    message,
    chat_history=None,
    language="english"
):
    """
    Save patient message, generate AI response,
    and save the AI response in database.
    """

    message = message.strip()

    if not message:
        return "Please enter your message.", chat_history or []

    # Get previous conversation from database
    history = get_history(session_id)

    # Save patient message
    save_message(
        session_id=session_id,
        role="user",
        message=message
    )

    # Add new message to conversation
    history.append({
        "role": "user",
        "content": message
    })

    # Generate AI response
    ai_response = generate_response(
        chat_history=history,
        language=language
    )

    # Save AI response
    save_message(
        session_id=session_id,
        role="assistant",
        message=ai_response
    )

    # Update conversation history
    history.append({
        "role": "assistant",
        "content": ai_response
    })

    return ai_response, history
