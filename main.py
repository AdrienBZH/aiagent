import os
import sys
import json
from dotenv import load_dotenv
from google import genai
from google.genai import types
from functions.get_files_info import schema_get_files_info
from functions.get_file_content import schema_get_file_content
from functions.run_python_file import schema_run_python_file
from functions.write_file import schema_write_file
from functions.call_function import call_function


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

    config=types.GenerateContentConfig(
        tools=[available_functions], system_instruction=system_prompt
    )

    response = client.models.generate_content(
        model=model_name,
        contents=messages,
        config=config,
    )
    
    verbose = len(sys.argv) > 2 and sys.argv[2] == "--verbose"

    max_iters = 20
    response = None # Initialize response to None

    try:
        # Loop for a maximum number of iterations
        for iteration in range(max_iters):
            if verbose:
                print(f"--- Iteration {iteration+1} ---")

            # Always pass the full message history
            response = client.models.generate_content(
                model=model_name,
                contents=messages,
                config=config,
            )


            # Append each candidate's content into the conversation so the LLM's "next step" is preserved
            candidates = getattr(response, "candidates", [])
            for cand in candidates:
                cand_content = getattr(cand, "content", None)
                if cand_content:
                    # cand_content is already a types.Content; append directly
                    messages.append(cand_content)
                else:
                    # Fallback for older SDK versions or different response structures
                    cand_text = getattr(cand, "text", None)
                    if cand_text:
                        messages.append(types.Content(role="assistant", parts=[types.Part(text=cand_text)]))


            # Gather function calls from top-level response and candidates
            function_calls = []
            if getattr(response, "function_calls", None):
                function_calls.extend(response.function_calls)
            for cand in candidates:
                cand_content = getattr(cand, "content", None)
                if not cand_content:
                    continue
                for part in getattr(cand_content, "parts", []) or []:
                    fc = getattr(part, "function_call", None)
                    if fc:
                        function_calls.append(fc)


            # If no function calls requested, and response has a final text, print and finish
            if not function_calls:
                # Check for a final text response and break the loop
                final_text = getattr(response, "text", None)
                if final_text:
                    print(final_text)
                    break
                
                # Fallback: inspect candidates for final text if not in the main response
                printed = False
                for cand in candidates:
                    cand_content = getattr(cand, "content", None)
                    if cand_content:
                        for part in getattr(cand_content, "parts", []):
                            if getattr(part, "text", None):
                                print(part.text)
                                printed = True
                                break
                    if printed:
                        break
                if printed:
                    break
                
                # If nothing to print and no function calls, assume it's done or stuck
                if verbose:
                    print("No function calls and no final text. Exiting.")
                break

            # Execute each function call and inject results back into the conversation
            for function_call in function_calls:
                if verbose:
                    print(f"Tool call: {function_call.name}({function_call.args})")

                # Call the local function and get a types.Content result
                function_call_result = call_function(function_call, verbose=verbose)

                # Append the function response to the message history
                messages.append(function_call_result)
        else:
            # This 'else' belongs to the 'for' loop and executes if the loop finishes without a 'break'
            print("Max iterations reached without a final response.")

    except Exception as e:
        print(f"An error occurred: {e}")
    

    if verbose and getattr(response, "usage_metadata", None):
        print(f"User prompt: {sys.argv[1]}")
        print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
        print(f"Response tokens: {response.usage_metadata.candidates_token_count}")

if __name__ == "__main__":
    main()
