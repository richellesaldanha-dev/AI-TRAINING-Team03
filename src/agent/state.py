
from typing import Annotated, Any, Literal, TypedDict

from langchain_core.messages import AnyMessage
from langgraph.graph.message import add_messages


class DeliveryIQState(TypedDict, total=False):
    """
    Shared state passed between nodes in the DeliveryIQ LangGraph workflow.
    """

    # Conversation history
    messages: Annotated[list[AnyMessage], add_messages]

    # User input
    question: str

    # Intent classification
    intent: Literal[
        "policy",
        "analytics",
        "investigation",
        "general"
    ]

    # Context and extracted entities
    city: str | None

    # SQL and analytical results
    sql_results: dict[str, Any]
    analysis: str

    # RAG results
    policy_context: list[dict[str, Any]]
    sources: list[dict[str, Any]]

    # Final response
    answer: str

    # Error handling
    error: str | None
