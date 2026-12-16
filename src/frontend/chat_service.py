from src.agent.graph import ask_deliveryiq
from src.frontend.dashboard_service import serialize_data


def process_chat(question, history=None):
    """Connect the Flask chatbot to the existing LangGraph agent."""

    if not isinstance(question, str) or not question.strip():
        raise ValueError("Please enter a valid question.")

    question = question.strip()

    if len(question) > 2000:
        raise ValueError("Question must not exceed 2000 characters.")

    history = history or []

    messages = history[-10:] + [
        {"role": "user", "content": question}
    ]

    result = ask_deliveryiq(
        question=question,
        messages=messages
    )

    if result.get("error"):
        raise RuntimeError("The AI assistant could not complete the request.")

    answer = result.get("answer")

    if not answer:
        raise RuntimeError("The AI assistant returned an empty response.")

    sources = []
    seen = set()

    for document in result.get("policy_context", []) or []:
        source = document.get("source")
        page = document.get("page")

        if source and (source, page) not in seen:
            sources.append({
                "source": source,
                "page": page
            })
            seen.add((source, page))

    updated_history = messages + [
        {"role": "assistant", "content": answer}
    ]

    return serialize_data({
        "answer": answer,
        "intent": result.get("intent", "general"),
        "city": result.get("city"),
        "sources": sources,
        "sql_results": result.get("sql_results", {}),
        "history": updated_history[-12:]
    })
