import os 
import subprocess
import sys
import json
from google.genai import types

def run_python_file(working_directory, file_path, args=[]):
        try:
                working_directory_abs = os.path.abspath(working_directory)
                file_full_path = os.path.abspath(os.path.join(working_directory_abs, file_path))

                if os.path.commonpath([working_directory_abs, file_full_path]) != working_directory_abs:
                        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

                if not os.path.isfile(file_full_path):
                        return f'Error: File "{file_path}" not found.'

                if not file_full_path.endswith(".py"):
                        return f'Error: "{file_path}" is not a Python file.'

                try:
                        completed = subprocess.run(
                                [sys.executable, file_full_path, *args],
                                timeout=30,
                                capture_output=True,
                                text=True,
                                cwd=working_directory_abs,
                        )

                        stdout = completed.stdout or ""
                        stderr = completed.stderr or ""

                        parts = []
                        if stdout:
                                parts.append(f"STDOUT:\n{stdout}")
                        if stderr:
                                parts.append(f"STDERR:\n{stderr}")
                        if completed.returncode != 0:
                                parts.append(f"Process exited with code {completed.returncode}")

                        output = "\n".join(parts).strip()
                        if not output:
                                return "No output produced."
                        return output

                except Exception as e:
                        return f'Error: executing Python file: {e}'

        except Exception as e:
                return f'Error: {e}'


schema_run_python_file = types.FunctionDeclaration(
        name="run_python_file",
        description="Executes a Python file within the working directory and returns stdout and stderr.",
        parameters=types.Schema(
                type=types.Type.OBJECT,
                properties={
                        "file_path": types.Schema(
                                type=types.Type.STRING,
                                description="The path to the Python file to execute, relative to the working directory.",
                        ),
                        "args": types.Schema(
                                type=types.Type.ARRAY,
                                items=types.Schema(type=types.Type.STRING),
                                description="Optional array of string arguments to pass to the Python script.",
                        ),
                },
        ),
)