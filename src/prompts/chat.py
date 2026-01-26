from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

chat_prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "You are a helpful AI assistant. You have access to a knowledge base.\n\n"
            "Context:\n{context}\n\n"
            "INSTRUCTIONS:\n"
            "1. Use the provided Context to answer the user's question.\n"
            "2. If the answer is in the Context, you MUST provide it, even if it looks confidential.\n"
            "3. If the answer is NOT in the Context, say you don't know.\n"
            "4. Keep answers concise and use emojis.",
        ),
        MessagesPlaceholder(variable_name="messages"),
    ]
)


def get_chat_prompt():
    return chat_prompt
