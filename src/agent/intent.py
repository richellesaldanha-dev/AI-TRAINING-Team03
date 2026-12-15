import os
import json
import requests
from pathlib import Path
from typing import Literal

from dotenv import load_dotenv

from src.agent.state import DeliveryIQState

load_dotenv(Path(__file__).resolve().parents[2] / ".env")


def classify_intent(state: DeliveryIQState) -> dict:
    api_key = os.getenv("GOOGLE_API_KEY")
    model_name = os.getenv("GOOGLE_MODEL", "gemini-3.5-flash-lite")

    if not api_key:
        return {
            "intent": "general",
            "city": None,
            "error": "GOOGLE_API_KEY is missing"
        }

    history = state.get("messages", [])
    conversation = []

    for message in history[-6:]:
        role = getattr(message, "type", "user")
        content = getattr(message, "content", "")
        conversation.append(f"{role}: {content}")

    question = state.get("question", "")

    prompt = f"""
You are the Intent Classification Agent for DeliveryIQ.

Classify the latest user question into one category:

- policy: Questions about business policies, SLA rules,
  cancellation policies and operational guidelines.
- analytics: Questions requesting operational metrics,
  statistics, comparisons or database calculations.
- investigation: Questions asking why an operational problem
  is happening, including delivery delays.
- general: Greetings or unrelated general conversation.

Identify the city if mentioned or clearly implied by conversation.
Never invent a city.

Recent conversation:
{chr(10).join(conversation)}

Latest question:
{question}

Return ONLY valid JSON in this exact format:
{{"intent": "analytics", "city": null}}

Allowed intent values: policy, analytics, investigation, general.
"""

    try:
        response = requests.post(
            "https://generativelanguage.googleapis.com/v1beta/interactions",
            headers={
                "Content-Type": "application/json",
                "x-goog-api-key": api_key
            },
            json={
                "model": model_name,
                "input": prompt
            },
            timeout=(10, 60)
        )

        response.raise_for_status()
        data = response.json()

        output_text = ""

        for step in data.get("steps", []):
            if step.get("type") == "model_output":
                for item in step.get("content", []):
                    if item.get("type") == "text":
                        output_text += item.get("text", "")

        result = json.loads(
            output_text.strip().replace("```json", "").replace("```", "")
        )

        intent = result.get("intent", "general")
        city = result.get("city")

        question_lower = question.lower()

        investigation_keywords = [
            "investigate",
            "investigation",
            "root cause",
            "possible causes",
            "identify causes",
            "causes of delays",
            "cause of delay",
            "why are deliveries",
            "why are orders",
            "what is causing"
        ]

        if any(keyword in question_lower for keyword in investigation_keywords):
            intent = "investigation"

        if intent not in ("policy", "analytics", "investigation", "general"):
            intent = "general"

        return {
            "intent": intent,
            "city": city,
            "error": None
        }

    except Exception as exc:
        return {
            "intent": "general",
            "city": None,
            "error": str(exc)
        }
