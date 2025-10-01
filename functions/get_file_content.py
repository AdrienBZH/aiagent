import os 
import subprocess
import sys
import json
from google.genai import types

def get_file_content(working_directory, file_path):
        try:
                working_directory_abs = os.path.abspath(working_directory)
                file_full_path = os.path.abspath(os.path.join(working_directory_abs, file_path))

                MAX_CHARS = 10000

                if os.path.commonpath([working_directory_abs, file_full_path]) != working_directory_abs:   
                        return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'

                if not os.path.isfile(file_full_path):
                        return f'Error: File not found or is not a regular file: "{file_path}"'

                try:
                        with open(file_full_path, "r") as f:
                                file_content_string = f.read()  

                                if len(file_content_string) > MAX_CHARS:
                                        file_content_string = (
                                                file_content_string[:MAX_CHARS]
                                                + f'\n[...File "{file_path}" truncated at {MAX_CHARS} characters]'
                                        )

                        return file_content_string

                except Exception as e:
                        return f'Error: Could not read file "{file_path}": {e}'

        except Exception as e:
                return f"Error: {e}"



schema_get_file_content = types.FunctionDeclaration(
        name="get_file_content",
        description="Returns the content of a file (relative to the working directory).",
        parameters=types.Schema(
                type=types.Type.OBJECT,
                properties={
                        "file_path": types.Schema(
                                type=types.Type.STRING,
                                description="The path to the file to read, relative to the working directory.",
                        ),
                },
        ),
)