
import json
from pathlib import Path
from openai import OpenAI
from dotenv import load_dotenv
from tools import get_exchange_rate
load_dotenv(
    dotenv_path=Path(__file__).with_name(".env"),
    override=True
)
client = OpenAI(
    api_key=__import__("os").getenv("XAI_API_KEY"),
    base_url="https://api.x.ai/v1"
)
MODEL = "grok-4.7"
tools = [
    {
        "type": "function",
        "function": {
            "name": "get_exchange_rate",
            "description": (
                "Convert an amount from one currency "
                "to another using live exchange rates."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "base": {
                        "type": "string",
                        "description": "Original currency, such as USD"
                    },
                    "target": {
                        "type": "string",
                        "description": "Target currency, such as INR"
                    },
                    "amount": {
                        "type": "number",
                        "description": "Amount to convert"
                    }
                },
                "required": ["base", "target", "amount"]
            }
        }
    }
]
user_input = input(
    "Ask Grok about currency conversion: "
)
messages = [
    {
        "role": "system",
        "content": (
            "You are a helpful currency conversion assistant. "
            "When the user requests a currency conversion, "
            "use the get_exchange_rate function. "
            "Only accept positive amounts. "
            "Never invent exchange rates."
        )
    },
    {
        "role": "user",
        "content": user_input
    }
]

try:
    response = client.chat.completions.create(
        model=MODEL,
        messages=messages,
        tools=tools,
        tool_choice="auto"
    )

    assistant_message = response.choices[0].message
    if assistant_message.tool_calls:
        messages.append(assistant_message)
        for tool_call in assistant_message.tool_calls:

            arguments = json.loads(
                tool_call.function.arguments
            )

            if tool_call.function.name == "get_exchange_rate":
                amount = arguments["amount"]
                if amount <= 0:
                    result = {
                        "error": "Amount must be greater than zero."
                    }
                else:
                    result = get_exchange_rate(**arguments)
                    if result is None:
                        result = {
                            "error": "Currency not found."
                        }

            else:
                result = {"error": "Unknown function."}
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps(result)
            })
        final_response = client.chat.completions.create(
            model=MODEL,
            messages=messages
        )

        print("\nGROK RESPONSE:")
        print(final_response.choices[0].message.content)

    else:
        print("\nGROK RESPONSE:")
        print(assistant_message.content)


except Exception as e:
    print("\nSomething went wrong:")
    print(type(e).__name__)
    print(e)
