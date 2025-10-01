import os 
import subprocess
import sys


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






