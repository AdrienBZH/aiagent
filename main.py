import os
import sys
import json
from dotenv import load_dotenv
from google import genai
from google.genai import types
from functions.get_files_info import schema_get_files_info
from functions.get_files_info import schema_get_file_content
from functions.get_files_info import schema_run_python_file
from functions.get_files_info import schema_write_file
from functions.get_files_info import call_function


def main():
    if len(sys.argv) < 2:
        print("No prompt provided.")
        sys.exit(1)

    load_dotenv("apienv.env")    
    api_key = os.environ.get("GEMINI_API_KEY")

    client = genai.Client(api_key=api_key)
    messages = [
        types.Content(role="user", parts=[types.Part(text=sys.argv[1])]),
    ]

    model_name = "gemini-2.0-flash-001"

    system_prompt = """You are a helpful AI coding agent. When a user asks a question or makes a request, make a function call plan. You can perform the following operations:
    - List files and directories
    - Read file contents
    - Execute Python files with optional arguments
    - Write or overwrite files
    All paths you provide should be relative to the working directory. You do not need to specify the working directory in your function calls as it is automatically injected for security reasons."""

    available_functions = types.Tool(
        function_declarations=[
            schema_get_files_info,
            schema_get_file_content,
            schema_run_python_file,
            schema_write_file,
        ]
    )

    config=types.GenerateContentConfig(
        tools=[available_functions], system_instruction=system_prompt
    )

    response = client.models.generate_content(
        model=model_name,
        contents=messages,
        config=config,
    )
    
    verbose = len(sys.argv) > 2 and sys.argv[2] == "--verbose"

    if getattr(response, "function_calls", None):
        for function_call in response.function_calls:
            raw_args = getattr(function_call, "args", {}) or {}
            try:
                if isinstance(raw_args, str):
                    args_dict = json.loads(raw_args)
                else:
                    args_dict = dict(raw_args)
            except Exception:
                args_dict = {}

            if function_call.name == "get_files_info" and "directory" not in args_dict:
                args_dict["directory"] = "."

            function_call.args = args_dict
            
            function_call_result = call_function(function_call, verbose=verbose)

            parts = getattr(function_call_result, "parts", None)
            if not parts or len(parts) == 0:
                raise RuntimeError(f"Fatal: function call did not return parts for {function_call.name}")

            fr = getattr(parts[0], "function_response", None)
            if not fr or not getattr(fr, "response", None):
                raise RuntimeError(f"Fatal: function call did not return a function_response.response for {function_call.name}")

            if verbose:
                print(f"-> {fr.response}")

            else:
                resp = fr.response
                if isinstance(resp, dict):
                    if "result" in resp:
                        print(resp["result"])
                    else:
                        print(resp)
                else:
                    print(resp)

    else:
        print(response.text)


    if verbose:
        if getattr(response, "usage_metadata", None):
            print(f"User prompt: {sys.argv[1]}")
            print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
            print(f"Response tokens: {response.usage_metadata.candidates_token_count}")

if __name__ == "__main__":
    main()
