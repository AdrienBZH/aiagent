import os
from functions.get_files_info import get_files_info
from functions.get_file_content import get_file_content
from functions.run_python_file import run_python_file
from functions.write_file import write_file
from functions.call_function import call_function

def run_local_tests():
    wd = "./calculator"

    print('1) Liste du répertoire racine (calculator):')
    print(get_files_info(wd, "."))
    print()

    print("2) Liste du sous-dossier pkg:")
    print(get_files_info(wd, "pkg"))
    print()

    print("3) Lecture de main.py:")
    print(get_file_content(wd, "main.py"))
    print()

    print("4) Écriture d'un nouveau fichier test_write.txt:")
    print(write_file(wd, "test_write.txt", "hello from run_local_tests"))
    print()

    print("5) Exécution de main.py sans args:")
    print(run_python_file(wd, "main.py", []))
    print()

    print("6) Exécution de main.py avec arg ['3 + 5']:")
    print(run_python_file(wd, "main.py", ["3 + 5"]))
    print()

    print("7) Exécution de tests.py (dans calculator):")
    print(run_python_file(wd, "tests.py", []))
    print()

    print("8) Tentative d'écriture en dehors du working dir (/tmp/temp.txt) -> doit échouer:")
    print(write_file(wd, "/tmp/temp.txt", "nope"))
    print()

    print("9) Tentative d'exécution d'un fichier hors du working dir (../main.py) -> doit échouer:")
    print(run_python_file(wd, "../main.py", []))
    print()

    print("10) Tentative d'exécution d'un fichier inexistant -> doit retourner une erreur:")
    print(run_python_file(wd, "nonexistent.py", []))
    print()

if __name__ == "__main__":
    run_local_tests()