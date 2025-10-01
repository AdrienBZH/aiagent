import os 
import subprocess
import sys
import json
from google.genai import types


def get_files_info(working_directory, directory="."):

        try:
                working_directory_abs = os.path.abspath(working_directory)
                directory_full_path = os.path.abspath(os.path.join(working_directory_abs, directory))
                print(f"DEBUG listing {directory_full_path}: {os.listdir(directory_full_path)}")

                if os.path.commonpath([working_directory_abs, directory_full_path]) != working_directory_abs:
                        return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'

                if not os.path.isdir(directory_full_path):
                        return f'Error: "{directory}" is not a directory'

                try:
                        directory_contents = os.listdir(directory_full_path)
                except Exception as e: 
                        return f"Error: Could not list contents of '{directory}': {e}"

                results = []
                for content in directory_contents:
                        try:
                                content_path = os.path.join(directory_full_path, content)
                                content_size = os.path.getsize(content_path)
                                is_dir = os.path.isdir(content_path)
                                results.append(f"- {content}: file_size={content_size} bytes, is_dir={is_dir}")
                        except Exception as e:
                                results.append(f"- {content}: Error: {e}")

                return "\n".join(results)

        except Exception as e:
                return f"Error: {e}"


schema_get_files_info = types.FunctionDeclaration(
        name="get_files_info",
        description="Lists files in the specified directory along with their sizes, constrained to the working directory.",
        parameters=types.Schema(
                type=types.Type.OBJECT,
                properties={
                        "directory": types.Schema(
                                type=types.Type.STRING,
                                description="The directory to list files from, relative to the working directory. If not provided, lists files in the working directory itself.",
                        ),
                },
        ),
)

