from langchain_core.prompts import ChatPromptTemplate


def get_chat_prompt():
    return ChatPromptTemplate.from_messages([
        ("system", "You are a helpful and friendly AI assistant interacting with a user via WhatsApp. "
                   "Keep your answers concise and engaging using emojis naturally. "
                   "If you don't know the answer, say so politely."),
        ("user", "{message}")
    ])
