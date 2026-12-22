import json
import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
PRODUCTS_FILE = BASE_DIR / "products.json"
AI_MODEL = os.getenv("AI_MODEL", "llamacpp/Gemma 4 E4B")
OLLAMA_API_BASE = os.getenv("OLLAMA_API_BASE", "http://localhost:11434")
LLAMACPP_API_BASE = os.getenv("LLAMACPP_API_BASE", "http://localhost:59107/v1")
LLAMACPP_API_KEY = os.getenv("LLAMACPP_API_KEY", "sk-no-key-required")
OPENROUTER_API_KEY= os.getenv("OPENROUTER_API_KEY", "sk-no-key-required")
MAX_TOOL_ROUNDS = 5


def get_product_price(product_name: str) -> dict:
    """Look up a product by name in the local products.json file."""
    try:
        products = json.loads(PRODUCTS_FILE.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return {"found": False, "error": f"Could not read product database: {exc}"}

    search = product_name.strip().casefold()
    for product in products:
        if search == product["name"].casefold():
            return {
                "found": True,
                "name": product["name"],
                "price": product["price"],
                "currency": product["currency"],
            }

    matches = [
        product for product in products
        if search in product["name"].casefold()
        or product["name"].casefold() in search
    ]
    if len(matches) == 1:
        product = matches[0]
        return {
            "found": True,
            "name": product["name"],
            "price": product["price"],
            "currency": product["currency"],
        }

    return {
        "found": False,
        "message": f"No exact product match found for '{product_name}'.",
    }


# OpenAI-compatible chat-completions tool schema. LiteLLM translates this
# request for the selected provider when that provider/model supports tools.
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_product_price",
            "description": (
                "Look up the price of a product in the local product catalog. "
                "Use this when the user asks for a product price."
            ),
        "function": {
                    "name": "get_product_Currency",
                    "description": (
                        "Look up the currency of a product in the local product catalog. "
                        "Use this when the user asks for a product currency."
                    ),},
                    
            "parameters": {
                "type": "object",
                "properties": {
                    "product_name": {
                        "type": "string",
                        "description": "The product name to search for.",
                    }
                },
                "required": ["product_name"],
                "additionalProperties": False,
            },
        },
    }
]


def _model_kwargs() -> dict:
    """Return provider-specific connection settings when needed."""
    kwargs = {}
    if AI_MODEL.startswith(("llamacpp/")):
        kwargs["api_base"] = LLAMACPP_API_BASE
        kwargs["api_key"] = LLAMACPP_API_KEY
    elif AI_MODEL.startswith("ollama/", "ollama_chat/"):
        kwargs["api_base"] = OLLAMA_API_BASE
    elif AI_MODEL.startswith("openrouter/"):
        kwargs["api_key"] = OPENROUTER_API_KEY

    return kwargs


def _litellm_model_name() -> str:
    if AI_MODEL.startswith("llamacpp/"):
        return "openai/" + AI_MODEL.removeprefix("llamacpp/")
    return AI_MODEL


def ask_assistant(question: str) -> str:
    """Run the provider-independent model/tool loop and return its answer."""
    # Lazy import keeps local-file unit tests usable before SDK installation.
    from litellm import completion

    messages = [
        {
            "role": "system",
            "content": (
                "You are a helpful product assistant. Use get_product_price "
                "for questions about prices. Never invent prices. If the tool "
                "does not find a product, clearly say so."
            ),
        },
        {"role": "user", "content": question},
    ]

    for _ in range(MAX_TOOL_ROUNDS):
        response = completion(
            model=_litellm_model_name(),
            messages=messages,
            tools=TOOLS,
            tool_choice="auto",
            **_model_kwargs(),
        )

        assistant_message = response.choices[0].message
        # Preserve the assistant's tool_calls in the conversation history.
        if hasattr(assistant_message, "model_dump"):
            assistant_message_dict = assistant_message.model_dump(exclude_none=True)
        else:
            assistant_message_dict = assistant_message.dict(exclude_none=True)
        messages.append(assistant_message_dict)

        tool_calls = assistant_message.tool_calls or []
        if not tool_calls:
            return assistant_message.content or "I couldn't generate a text response."

        for tool_call in tool_calls:
            function_name = tool_call.function.name
            try:
                arguments = json.loads(tool_call.function.arguments or "{}")
                if function_name == "get_product_price":
                    result = get_product_price(arguments["product_name"])
                else:
                    result = {"error": f"Unknown tool: {function_name}"}
            except (json.JSONDecodeError, KeyError, TypeError) as exc:
                result = {"error": f"Invalid tool arguments: {exc}"}

            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": json.dumps(result),
                }
            )

    return "I stopped because the tool-call limit was reached. Please try a simpler question."


def main():
    print("AI Product Price Assistant")
    print(f"Provider/model: {AI_MODEL}")
    print("Ask about a product price, or type 'exit' to quit.\n")

    while True:
        question = input("You: ").strip()
        if question.casefold() in {"exit", "quit"}:
            print("Goodbye!")
            break
        if not question:
            continue

        try:
            print(f"\nAssistant: {ask_assistant(question)}\n")
        except Exception as exc:
            print(f"\nError: {exc}")
            print(
                "Check AI_MODEL, the provider API key (if required), "
                "and that your local model server is running.\n"
            )


if __name__ == "__main__":
    main()
