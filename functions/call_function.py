import os 
import subprocess
import sys
import json
from google.genai import types


def call_function(function_call_part, verbose=False):
        function_name = getattr(function_call_part, "name", None)

        if verbose:
                print(f"Calling function: {function_call_part.name}({function_call_part.args})")
        else:
                print(f" - Calling function: {function_call_part.name}")

        raw_args = getattr(function_call_part, "args", {}) or {}
        if isinstance(raw_args, str):
                try:
                        args = json.loads(raw_args)
                except Exception:
                        args = {}
        elif isinstance(raw_args, dict):
                args = raw_args.copy()
        else:
                try:
                        args = dict(raw_args)
                except Exception:
                        args = {}

        args["working_directory"] = "./calculator"

        func_map = {
                "get_files_info": get_files_info,
                "get_file_content": get_file_content,
                "run_python_file": run_python_file,
                "write_file": write_file,
        }

        func = func_map.get(function_name)
        if not func:
                return types.Content(
                        role="tool",
                        parts=[
                                types.Part.from_function_response(
                                        name=function_name,
                                        response={"error": f"Unknown function: {function_name}"},
                                )
                        ],
                )

        try:
                result = func(**args)
        except Exception as e:
                return types.Content(
                        role="tool",
                        parts=[
                                types.Part.from_function_response(
                                        name=function_name,
                                        response={"error": f"Exception calling function: {e}"},
                                )
                        ],
                )

        return types.Content(
                role="tool",
                parts=[
                        types.Part.from_function_response(
                                name=function_name,
                                response={"result": result},
                        )
                ],
        )