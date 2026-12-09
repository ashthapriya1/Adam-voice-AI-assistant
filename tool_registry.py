
import requests

from google.genai import types
from weather_service import get_weather


TOOL_DECLARATIONS = types.Tool(
    function_declarations=[
        types.FunctionDeclaration(
            name="get_weather",
            description=(
                "Retrieve current weather conditions "
                "for a specified city."
            ),
            parameters=types.Schema(
                type=types.Type.OBJECT,
                properties={
                    "city": types.Schema(
                        type=types.Type.STRING,
                        description=(
                            "Name of the city, "
                            "for example Bhilai or Delhi."
                        )
                    )
                },
                required=["city"]
            )
        )
    ]
)


TOOL_FUNCTIONS = {
    "get_weather": get_weather
}


def execute_tool(name: str, arguments: dict) -> dict:

    print(f"[TOOL CALL] {name}")
    print(f"[ARGUMENTS] {arguments}")

    if name not in TOOL_FUNCTIONS:
        return {
            "error": f"Unknown tool: {name}"
        }

    if name == "get_weather":

        city = arguments.get("city")

        if not isinstance(city, str) or not city.strip():
            return {
                "error": "A valid city name is required."
            }

        if len(city) > 100:
            return {
                "error": "City name is too long."
            }

        try:
            result = TOOL_FUNCTIONS[name](
                city=city.strip()
            )

            return {
                "success": True,
                "data": result
            }

        except (
            requests.RequestException,
            ValueError,
            KeyError
        ) as e:

            return {
                "success": False,
                "error": str(e)
            }


if __name__ == "__main__":

    print("\nTest 1: Valid city")
    print(execute_tool(
        "get_weather",
        {"city": "Bhilai"}
    ))

    print("\nTest 2: Missing argument")
    print(execute_tool(
        "get_weather",
        {}
    ))

    print("\nTest 3: Invalid argument type")
    print(execute_tool(
        "get_weather",
        {"city": 123}
    ))

    print("\nTest 4: Unknown tool")
    print(execute_tool(
        "delete_files",
        {}
    ))

    print("\nTest 5: Invalid city")
    print(execute_tool(
        "get_weather",
        {"city": "xyzabc123"}
    ))
