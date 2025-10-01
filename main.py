import os
import sys
import json
from dotenv import load_dotenv
from google import genai
from google.genai import types

# The dispatcher handles the implementation details
from functions.call_function import call_function

# Schemas are needed to define the tool for the model
from functions.get_files_info import schema_get_files_info
from functions.get_file_content import schema_get_file_content
from functions.run_python_file import schema_run_python_file
from functions.write_file import schema_write_file


def main():
    if len(sys.argv) < 2:
        print("No prompt provided.")
        sys.exit(1)

    load_dotenv("apienv.env")
    api_key = os.environ.get("GEMINI_API_KEY")

    if not api_key:
        print("GEMINI_API_KEY not found in environment variables.")
        sys.exit(1)

    client = genai.Client(api_key=api_key)
    
    # Start the conversation with only the user's prompt.
    messages = [
        types.Content(role="user", parts=[types.Part(text=sys.argv[1])]),
    ]

    # Corrected: Reverted to the previously used model name to fix the 404 error.
    model_name = "gemini-2.0-flash-001"

    # 1. System prompt is placed directly in the GenerateContentConfig.
    system_prompt = """You are a helpful AI coding agent. Your goal is to answer the user's question.

    When a user asks a question, you will first use the available tools to inspect the local files and understand the project structure.

    Your first step is ALWAYS to call `get_files_info` on the current directory (`.`) to see what files are available.
    Do not ask for clarification. Use the tools to find the answer.

    You can perform the following operations:
    - List files and directories
    - Read file contents
    - Execute Python files with optional arguments
    - Write or overwrite files
    All paths you provide should be relative to the working directory."""

    available_functions = types.Tool(
        function_declarations=[
            schema_get_files_info,
            schema_get_file_content,
            schema_run_python_file,
            schema_write_file,
        ]
    )

    config = types.GenerateContentConfig(
        tools=[available_functions],
        system_instruction=system_prompt
    )

    verbose = len(sys.argv) > 2 and sys.argv[2] == "--verbose"

    max_iters = 20
    response = None

    try:
        for iteration in range(max_iters):
            if verbose:
                print(f"--- Iteration {iteration+1} ---")

            response = client.models.generate_content(
                model=model_name,
                contents=messages, # Use the main messages list
                config=config,
            )

            candidates = getattr(response, "candidates", [])
            
            # 2. Append the exact cand.content from the SDK to preserve the correct role and structure.
            for cand in candidates:
                cand_content = getattr(cand, "content", None)
                if cand_content:
                    messages.append(cand_content)

            function_calls = []
            # Check the last message added (the model's response) for function calls
            last_message = messages[-1] if messages else None
            if last_message and last_message.parts:
                for part in last_message.parts:
                    if part.function_call:
                        function_calls.append(part.function_call)

            # 3. Control flow is now distinct: either execute tools OR print final text.
            if not function_calls:
                # If there are no function calls, the model is done. Print the text.
                final_text = getattr(response, "text", None)
                if final_text:
                    print(final_text)
                else:
                    # Fallback if .text is empty
                    print("No final text output produced.")
                break # Exit the loop

            # If there are function calls, execute them.
            for function_call in function_calls:
                if verbose:
                    print(f"Tool call: {function_call.name}({function_call.args})")
                
                function_call_result = call_function(function_call, verbose=verbose)
                
                # Append the function's response as a 'user' message to continue the conversation
                messages.append(function_call_result)
        else:
            print("Max iterations reached without a final response.")

    except Exception as e:
        print(f"An error occurred: {e}")

    if verbose and response and getattr(response, "usage_metadata", None):
        print("\n--- Usage Metadata ---")
        print(f"Total tokens: {response.usage_metadata.total_token_count}")


if __name__ == "__main__":
    main()

