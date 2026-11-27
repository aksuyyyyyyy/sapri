
from sapri.core.config import (
    validate_config,
    MEMORY_WINDOW_SIZE,
)

from sapri.providers.openrouter_provider import OpenRouterProvider
from sapri.providers.openrouter_multimodal import (
    OpenRouterMultimodalProvider,
)

from sapri.database.db import (
    init_db,
    create_conversation,
    add_message,
    get_messages,
    get_summary_state,
    update_conversation_summary,
)


def generate_conversation_title(prompt: str) -> str:
    """Generate a conversation title from the first user message."""

    title = " ".join(prompt.strip().split())

    if not title:
        return "New Conversation"

    if len(title) > 50:
        title = title[:47].rstrip() + "..."

    return title[0].upper() + title[1:]


def build_summary_prompt(previous_summary, messages):
    """Build a prompt for updating conversation summary."""

    conversation_text = ""

    for message in messages:
        role = message["role"].upper()
        content = message["content"]
        conversation_text += f"{role}: {content}\n"

    return f"""
You are SAPRI's conversation memory summarizer.

PREVIOUS SUMMARY:
{previous_summary or "No previous summary."}

NEW CONVERSATION MESSAGES:
{conversation_text}

INSTRUCTIONS:
1. Combine the previous summary with the new messages.
2. Preserve important project details, user preferences,
   decisions, technical information, and ongoing tasks.
3. Keep important names, file paths, and technical terms.
4. Remove repetitive or irrelevant information.
5. Do not invent facts.
6. Write the summary in concise Indonesian.
7. Return only the updated summary.
"""


class AIAssistant:

    def __init__(self):
        validate_config()

        self.provider = OpenRouterProvider()
        self.multimodal_provider = OpenRouterMultimodalProvider()

        init_db()

    def chat(
        self,
        prompt: str,
        conversation_id=None,
        attachment=None,
    ):

        if not prompt or not prompt.strip():
            raise ValueError("Prompt cannot be empty.")

        # Create a new conversation
        if conversation_id is None:
            title = generate_conversation_title(prompt)
            conversation_id = create_conversation(title)

        # Load conversation history
        stored_messages = get_messages(conversation_id)

        summary_state = get_summary_state(conversation_id)

        previous_summary = summary_state["summary"]
        last_summary_message_id = summary_state["summary_message_id"]

        # Keep recent messages inside the context window
        recent_messages = stored_messages[-MEMORY_WINDOW_SIZE:]

        # Identify messages that need summarization
        if recent_messages:
            first_recent_message_id = recent_messages[0]["id"]

            messages_to_summarize = [
                message for message in stored_messages
                if (
                    message["id"] > last_summary_message_id
                    and message["id"] < first_recent_message_id
                )
            ]
        else:
            messages_to_summarize = []

        # Update conversation summary
        if messages_to_summarize:

            summary_prompt = build_summary_prompt(
                previous_summary,
                messages_to_summarize,
            )

            try:
                updated_summary = self.provider.generate(
                    summary_prompt
                )

                last_message_id = messages_to_summarize[-1]["id"]

                update_conversation_summary(
                    conversation_id,
                    updated_summary,
                    last_message_id,
                )

                previous_summary = updated_summary

            except Exception as error:
                print(f"Warning: Summary generation failed: {error}")

        # Build conversation context
        history = []

        if previous_summary:
            history.append(
                "Earlier conversation summary:\n"
                + previous_summary
            )

        for message in recent_messages:
            history.append(
                f"{message['role'].upper()}: {message['content']}"
            )

        # Generate response
        if attachment is None:

            response = self.provider.generate(
                prompt,
                history=[
                    {
                        "role": "system",
                        "content": "\n\n".join(history),
                    }
                ] if history else [],
            )

            saved_user_content = prompt

        else:

            context = "\n\n".join(history)

            multimodal_prompt = prompt

            if context:
                multimodal_prompt = (
                    "CONVERSATION CONTEXT:\n"
                    + context
                    + "\n\nCURRENT USER REQUEST:\n"
                    + prompt
                )

            file_type = attachment.get("file_type")

            if file_type == "image":
                response = self.multimodal_provider.analyze_image(
                    attachment,
                    multimodal_prompt,
                )

            elif file_type == "pdf":
                response = self.multimodal_provider.analyze_pdf(
                    attachment,
                    multimodal_prompt,
                )

            else:
                raise ValueError(
                    f"Unsupported attachment type: {file_type}"
                )

            saved_user_content = (
                f"[Attachment: {attachment['filename']}]\n"
                f"{prompt}"
            )

        # Save conversation messages
        add_message(
            conversation_id,
            "user",
            saved_user_content,
        )

        add_message(
            conversation_id,
            "assistant",
            response,
        )

        return response, conversation_id
