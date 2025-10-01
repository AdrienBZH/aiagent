import os
from google import genai
from google.genai import types

# Import the actual functions that can be called
from functions.get_files_info import get_files_info
from functions.get_file_content import get_file_content
from functions.run_python_file import run_python_file
from functions.write_file import write_file

# Map the function names to the function objects
AVAILABLE_FUNCTIONS = {
    "get_files_info": get_files_info,
    "get_file_content": get_file_content,
    "run_python_file": run_python_file,
    "write_file": write_file,
}

def call_function(function_call: types.FunctionCall, verbose: bool = False) -> types.Content:
    """
    Calls the appropriate local function based on the model's request.
    """
    function_name = function_call.name
    function_to_call = AVAILABLE_FUNCTIONS.get(function_name)
    
    if not function_to_call:
        raise ValueError(f"Unknown function call: {function_name}")

    # Corrected: Unconditionally print the function call to satisfy test output requirements.
    print(f"- Calling function: {function_name}")

    args = dict(function_call.args)
    # The working directory is injected for security by the environment, not passed by the model.
    # We will assume a fixed working directory for this context.
    working_dir = os.environ.get("AGENT_WORKING_DIR", ".")

    try:
        # Call the function with the working_dir and the rest of the args
        result = function_to_call(working_directory=working_dir, **args)
        
        response_data = {"result": result}
    except Exception as e:
        if verbose:
            print(f"  - Error executing function {function_name}: {e}")
        response_data = {"error": str(e)}

    return types.Content(
        role="user", # Per Gemini docs, tool responses should have the "user" role
        parts=[
            types.Part.from_function_response(
                name=function_name,
                response=response_data,
            )
        ],
    )
