import os
import json
import requests
from pathlib import Path

from dotenv import load_dotenv
from langgraph.graph import StateGraph, START, END

from src.agent.state import DeliveryIQState
from src.agent.intent import classify_intent
from src.tools import sql_tools
from src.rag.retriever import retrieve_policy

load_dotenv(Path(__file__).resolve().parents[2] / ".env")


def call_gemini(prompt: str) -> str:
    import time

    api_key = os.getenv("GOOGLE_API_KEY")
    model = os.getenv("GOOGLE_MODEL", "gemini-3.5-flash-lite")

    if not api_key:
        raise ValueError("GOOGLE_API_KEY is missing")

    url = "https://generativelanguage.googleapis.com/v1beta/interactions"

    for attempt in range(3):
        try:
            response = requests.post(
                url,
                headers={
                    "Content-Type": "application/json",
                    "x-goog-api-key": api_key
                },
                json={
                    "model": model,
                    "input": prompt
                },
                timeout=(10, 60)
            )

            response.raise_for_status()
            data = response.json()

            for step in data.get("steps", []):
                if step.get("type") == "model_output":
                    for item in step.get("content", []):
                        if item.get("type") == "text":
                            return item.get("text", "")

            return "I could not generate an answer."

        except requests.exceptions.RequestException:
            if attempt == 2:
                raise

            wait_time = 2 ** (attempt + 1)
            print(f"Gemini API temporarily unavailable. Retrying in {wait_time} seconds...")
            time.sleep(wait_time)

def serialize_result(result):
    if hasattr(result, "to_dict"):
        return result.to_dict(orient="records")

    if hasattr(result, "to_json"):
        return json.loads(result.to_json(orient="records"))

    if isinstance(result, (list, dict)):
        return result

    return str(result)


# ---------------- ANALYTICS NODE ----------------

def analytics_node(state: DeliveryIQState):
    question = state.get("question", "").lower()

    selected_tools = []

    if any(word in question for word in ["cancel", "cancellation"]):
        selected_tools.append(
            ("cancellation_rates", sql_tools.get_cancellation_rate_by_city)
        )
        selected_tools.append(
            ("cancellation_reasons", sql_tools.get_cancellation_reasons)
        )

    if any(word in question for word in ["delivery time", "delivery duration", "slow delivery"]):
        selected_tools.append(
            ("delivery_time", sql_tools.get_delivery_time_by_city)
        )

    if any(word in question for word in ["merchant", "preparation", "prep time"]):
        selected_tools.append(
            ("merchant_prep_time", sql_tools.get_merchant_prep_time)
        )

    if any(word in question for word in ["courier", "availability"]):
        selected_tools.append(
            ("courier_availability", sql_tools.get_courier_availability)
        )

    if any(word in question for word in ["sla", "breach", "late delivery"]):
        selected_tools.append(
            ("sla_breach", sql_tools.get_sla_breach_rate)
        )

    if any(word in question for word in ["performance", "compare", "comparison"]):
        selected_tools.append(
            ("city_performance", sql_tools.get_city_performance)
        )
        selected_tools.append(
            ("customer_ratings", sql_tools.get_customer_ratings)
        )

    if any(word in question for word in ["rating", "feedback", "customer satisfaction"]):
        selected_tools.append(
            ("customer_ratings", sql_tools.get_customer_ratings)
        )

    if not selected_tools:
        selected_tools = [
            ("city_performance", sql_tools.get_city_performance)
        ]

    results = {}

    try:
        for name, function in selected_tools:
            results[name] = serialize_result(function())

        return {
            "sql_results": results,
            "error": None
        }

    except Exception as exc:
        return {
            "sql_results": results,
            "error": f"SQL analytics error: {exc}"
        }


# ---------------- POLICY RAG NODE ----------------

def policy_node(state: DeliveryIQState):
    try:
        question = state.get("question", "")
        documents = retrieve_policy(question, top_k=3)

        return {
            "policy_context": serialize_result(documents),
            "error": None
        }

    except Exception as exc:
        return {
            "policy_context": [],
            "error": f"Policy retrieval error: {exc}"
        }


# ---------------- INVESTIGATION NODE ----------------

def investigation_node(state: DeliveryIQState):
    functions = {
        "delivery_time": sql_tools.get_delivery_time_by_city,
        "merchant_prep_time": sql_tools.get_merchant_prep_time,
        "courier_availability": sql_tools.get_courier_availability,
        "sla_breach": sql_tools.get_sla_breach_rate,
        "cancellation_rates": sql_tools.get_cancellation_rate_by_city
    }

    results = {}

    try:
        for name, function in functions.items():
            results[name] = serialize_result(function())

        return {
            "sql_results": results,
            "error": None
        }

    except Exception as exc:
        return {
            "sql_results": results,
            "error": f"Investigation error: {exc}"
        }


# ---------------- GENERAL NODE ----------------

def general_node(state: DeliveryIQState):
    return {
        "sql_results": {},
        "policy_context": [],
        "error": None
    }


# ---------------- ROUTING ----------------

def route_intent(state: DeliveryIQState):
    intent = state.get("intent", "general")

    if intent == "analytics":
        return "analytics"

    if intent == "policy":
        return "policy"

    if intent == "investigation":
        return "investigation"

    return "general"


# ---------------- ANSWER GENERATION ----------------

def answer_node(state: DeliveryIQState):
    question = state.get("question", "")
    intent = state.get("intent", "general")
    city = state.get("city")
    results = state.get("sql_results", {})
    documents = state.get("policy_context", [])
    error = state.get("error")

    history = []

    for message in state.get("messages", [])[-8:]:
        role = getattr(message, "type", "user")
        content = getattr(message, "content", "")
        history.append(f"{role}: {content}")

    prompt = f"""
You are DeliveryIQ, an AI-powered delivery operations
intelligence assistant for the fictional company QuickDrop.

USER QUESTION:
{question}

INTENT:
{intent}

CITY:
{city}

SQL RESULTS:
{json.dumps(results, default=str)}

POLICY DOCUMENTS:
{json.dumps(documents, default=str)}

ERROR:
{error}

RECENT CONVERSATION:
{chr(10).join(history)}

INSTRUCTIONS:
1. Answer using the supplied SQL results or policy documents.
2. Never invent metrics, facts, or policy rules.
3. For analytics, include supporting numbers where available.
4. For investigations, explain potential contributors supported
   by the data and provide practical recommendations.
5. SQL functions currently return city-wide results. Do not
   describe them as city-filtered results.
6. For policy questions, use retrieved documents and mention
   their source names when available.
7. If data is missing or a tool failed, clearly disclose this.
8. Keep the answer clear and business-friendly.
"""

    try:
        answer = call_gemini(prompt)

        return {
            "answer": answer,
            "messages": [
                {"role": "assistant", "content": answer}
            ]
        }

    except Exception as exc:
        return {
            "answer": f"Unable to generate an answer: {exc}",
            "error": str(exc)
        }


# ---------------- LANGGRAPH ----------------

workflow = StateGraph(DeliveryIQState)

workflow.add_node("intent", classify_intent)
workflow.add_node("analytics", analytics_node)
workflow.add_node("policy", policy_node)
workflow.add_node("investigation", investigation_node)
workflow.add_node("general", general_node)
workflow.add_node("answer", answer_node)

workflow.add_edge(START, "intent")

workflow.add_conditional_edges(
    "intent",
    route_intent,
    {
        "analytics": "analytics",
        "policy": "policy",
        "investigation": "investigation",
        "general": "general"
    }
)

workflow.add_edge("analytics", "answer")
workflow.add_edge("policy", "answer")
workflow.add_edge("investigation", "answer")
workflow.add_edge("general", "answer")

workflow.add_edge("answer", END)

deliveryiq_graph = workflow.compile()


def ask_deliveryiq(question: str, messages=None):
    initial_state = {
        "question": question,
        "messages": messages or [],
        "sql_results": {},
        "policy_context": [],
        "error": None
    }

    return deliveryiq_graph.invoke(initial_state)
