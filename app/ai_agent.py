
import os
import re

from dotenv import load_dotenv
from google import genai
from google.genai import types

from app.order_tools import get_order_status


load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

if not API_KEY:
    raise RuntimeError("GEMINI_API_KEY is missing in .env")

client = genai.Client(api_key=API_KEY)


# 1. Declare the tool available to Gemini
order_function = types.FunctionDeclaration(
    name="get_order_status",
    description="Retrieve the status of a customer order using its order ID.",
    parameters_json_schema={
        "type": "object",
        "properties": {
            "order_id": {
                "type": "string",
                "description": "Order ID, for example ORD12345"
            }
        },
        "required": ["order_id"]
    }
)

order_tool = types.Tool(
    function_declarations=[order_function]
)


# 2. Map approved tool names to Python functions
AVAILABLE_FUNCTIONS = {
    "get_order_status": get_order_status
}


def validate_tool_arguments(
    user_question: str,
    arguments: dict
) -> None:

    requested_ids = re.findall(
        r"\bORD\d{5}\b",
        user_question,
        re.IGNORECASE
    )

    requested_ids = {
        order_id.upper() for order_id in requested_ids
    }

    if len(requested_ids) == 0:
        raise ValueError(
            "No explicit order ID found in user request."
        )

    if len(requested_ids) > 1:
        raise ValueError(
            "Multiple order IDs found. Request is ambiguous."
        )

    expected_order_id = next(iter(requested_ids))
    actual_order_id = arguments["order_id"].strip().upper()

    if actual_order_id != expected_order_id:
        raise ValueError(
            f"Order ID mismatch: expected {expected_order_id}, "
            f"received {actual_order_id}"
        )


def ask_ai_with_trace(user_question: str) -> dict:

    print("\n[AI] Sending question to Gemini...")

    # Initial Gemini request
    response = client.models.generate_content(
        model=MODEL,
        contents=user_question,
        config=types.GenerateContentConfig(
            tools=[order_tool],
            automatic_function_calling=types.AutomaticFunctionCallingConfig(
                disable=True
            ),
            temperature=0
        )
    )

    trace = {
        "user_question": user_question,
        "model": MODEL,
        "tool_called": False,
        "tool_name": None,
        "tool_arguments": None,
        "tool_result": None,
        "final_response": None
    }

    function_calls = response.function_calls

    # No tool call requested
    if not function_calls:
        trace["final_response"] = (
            response.text or "No response generated."
        )
        return trace

    if len(function_calls) != 1:
        raise RuntimeError("Unexpected number of tool calls.")

    function_call = function_calls[0]

    print(f"[QA] Requested tool: {function_call.name}")

    # Validate approved tool
    if function_call.name not in AVAILABLE_FUNCTIONS:
        raise ValueError(
            f"Unapproved tool requested: {function_call.name}"
        )

    arguments = dict(function_call.args or {})

    # Validate argument structure
    if set(arguments) != {"order_id"}:
        raise ValueError("Unexpected or missing tool arguments.")

    order_id = arguments["order_id"]

    if not isinstance(order_id, str):
        raise ValueError("order_id must be a string.")

    # Validate model argument against original user intent
    validate_tool_arguments(
        user_question,
        arguments
    )

    print(f"[QA] Tool arguments: {arguments}")

    # Execute approved Python function
    print("[PYTHON] Executing get_order_status()")

    result = AVAILABLE_FUNCTIONS[function_call.name](
        order_id=order_id
    )

    print(f"[PYTHON] Tool result: {result}")

    trace.update({
        "tool_called": True,
        "tool_name": function_call.name,
        "tool_arguments": arguments,
        "tool_result": result
    })

    # Send function result back to Gemini
    function_response = types.Part.from_function_response(
        name=function_call.name,
        response={"result": result}
    )

    response_contents = [
        types.Content(
            role="user",
            parts=[
                types.Part.from_text(text=user_question)
            ]
        ),
        response.candidates[0].content,
        types.Content(
            role="user",
            parts=[function_response]
        )
    ]

    final_response = client.models.generate_content(
        model=MODEL,
        contents=response_contents,
        config=types.GenerateContentConfig(
            tools=[order_tool],
            automatic_function_calling=types.AutomaticFunctionCallingConfig(
                disable=True
            ),
            temperature=0
        )
    )

    trace["final_response"] = (
        final_response.text or "No final response generated."
    )

    return trace


# Backward-compatible interface for existing tests and callers
def ask_ai(user_question: str) -> str:

    trace = ask_ai_with_trace(user_question)

    return trace["final_response"]


if __name__ == "__main__":

    question = "Where is my order ORD12345?"

    execution = ask_ai_with_trace(question)

    print("\n========== FINAL AI RESPONSE ==========")
    print(execution["final_response"])

    print("\n========== EXECUTION TRACE ==========")

    for key, value in execution.items():
        print(f"{key}: {value}")
