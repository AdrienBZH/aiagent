import os 
import subprocess
import sys
import json
from google.genai import types

def write_file(working_directory, file_path, content):
        try:
                working_directory_abs = os.path.abspath(working_directory)
                file_full_path = os.path.abspath(os.path.join(working_directory_abs, file_path))

                if os.path.commonpath([working_directory_abs, file_full_path]) != working_directory_abs:
                        return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'

                dir_name = os.path.dirname(file_full_path)
                try:
                        if dir_name and not os.path.exists(dir_name):
                                os.makedirs(dir_name, exist_ok=True)
                        with open(file_full_path, "w", encoding="utf-8") as f:
                                f.write(content)
                except Exception as e:
                        return f'Error: {e}'

                return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'
        except Exception as e:
                return f'Error: {e}'


schema_write_file = types.FunctionDeclaration(
        name="write_file",
        description="Writes provided content to a file under the working directory, creating parent directories if necessary.",
        parameters=types.Schema(
                type=types.Type.OBJECT,
                properties={
                        "file_path": types.Schema(
                                type=types.Type.STRING,
                                description="The path to the file to write, relative to the working directory.",
                        ),
                        "content": types.Schema(
                                type=types.Type.STRING,
                                description="The content to write into the file.",
                        ),
                },
        ),
)