import os
import sys
import argparse
from dotenv import load_dotenv
from google import genai
from google.genai import types
from functions.get_files_info import schema_get_files_info
from functions.get_file_content import schema_get_file_content
from functions.run_python_file import schema_run_python_file
from functions.write_file import schema_write_file
from functions.get_files_info import get_files_info
from functions.get_file_content import get_file_content
from functions.run_python_file import run_python_file
from functions.write_file import write_file

load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)

system_prompt = """
You are a helpful AI coding agent.

When a user asks a question or makes a request, make a function call plan. You can perform the following operations:

- List files and directories
- Read file contents
- Execute Python files with optional arguments
- Write or overwrite files

All paths you provide should be relative to the working directory. You do not need to specify the working directory in your function calls as it is automatically injected for security reasons.
"""

available_functions = types.Tool(
    function_declarations=[
        schema_get_files_info,
        schema_get_file_content,
        schema_run_python_file,
        schema_write_file
    ]
)


def pass_prompt():
    if len(sys.argv) < 2:
        print("Error: Missing input string.")
        sys.exit(1)
    prompt = sys.argv[1]
    return prompt

def call_function(function_call_part, verbose=False):

    my_functions = {
        "get_files_info": get_files_info,
        "get_file_content": get_file_content,
        "run_python_file": run_python_file,
        "write_file": write_file
    }


    name = function_call_part.name
    func = my_functions.get(name)
    if not func:
        return types.Content(
            role="tool",
            parts=[
                types.Part.from_function_response(
                    name=name,
                    response={"error": f"Unknown function: {name}"},
                )
            ],
        )

    if verbose:
        print(f"Calling function: {name}({function_call_part.args})")
    else:
        print(f" - Calling function: {name}")

    kwargs = dict(function_call_part.args)
    kwargs["working_directory"] = "./calculator"
    result = func(**kwargs)

    return types.Content(
        role="tool",
        parts=[
            types.Part.from_function_response(
                name=name,
                response={"result": result},
            )
        ],
    )



def main():

    parser = argparse.ArgumentParser(description="Process a string with optional verbosity.")
    parser.add_argument("prompt", nargs='?', help="The input string to process")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")

    args = parser.parse_args()

    if not args.prompt:
        print("Error: Missing input string.")
        sys.exit(1)

    messages = [
        types.Content(role="user", parts=[types.Part(text=args.prompt)]),
    ]

    for i in range(20):
        try:
            response = client.models.generate_content(
            model="gemini-2.0-flash-001",
            contents=messages,
            config=types.GenerateContentConfig(
            tools=[available_functions], system_instruction=system_prompt
                ),
            )
        except Exception as e:
            print(f"Error: {e}")
            break

        for part in response.candidates:
            messages.append(part.content)

        if args.verbose:
            print(f"User prompt: {args.prompt}")
            print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
            print(f"Response tokens: {response.usage_metadata.candidates_token_count}")


        if response.function_calls:
            fc = response.function_calls[0]
            function_call_result = call_function(fc, args.verbose)

            # must have .parts[0].function_response.response
            if (
                not function_call_result.parts
                or not function_call_result.parts[0].function_response
                or function_call_result.parts[0].function_response.response is None
            ):
                raise RuntimeError("Function call returned invalid tool response")

            if args.verbose:
                print(f"-> {function_call_result.parts[0].function_response.response}")

            messages.append(types.Content(role="user",parts=[function_call_result.parts[0]]))
            continue

        if response.text:
            print(response.text)
            break

if __name__ == "__main__":
    main()
