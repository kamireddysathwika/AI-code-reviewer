import os
import subprocess
import tempfile
import shutil


def run_command(command, cwd, timeout=5):

    try:

        result = subprocess.run(
            command,
            cwd=cwd,
            capture_output=True,
            text=True,
            timeout=timeout
        )

        return {
            "success": True,
            "stdout": result.stdout,
            "stderr": result.stderr,
            "returncode": result.returncode
        }

    except subprocess.TimeoutExpired:

        return {
            "success": False,
            "stdout": "",
            "stderr": "⏱️ Program execution timed out.",
            "returncode": -1
        }

    except FileNotFoundError:

        return {
            "success": False,
            "stdout": "",
            "stderr": (
                "Required compiler or runtime was not found. "
                "Please make sure it is installed and added to PATH."
            ),
            "returncode": -1
        }

    except Exception as e:

        return {
            "success": False,
            "stdout": "",
            "stderr": str(e),
            "returncode": -1
        }


def run_code(code, language):

    temp_dir = tempfile.mkdtemp()

    try:

        # =====================================
        # PYTHON
        # =====================================

        if language == "Python":

            file_path = os.path.join(
                temp_dir,
                "program.py"
            )

            with open(
                file_path,
                "w",
                encoding="utf-8"
            ) as file:

                file.write(code)

            return run_command(
                ["python", file_path],
                temp_dir
            )


        # =====================================
        # JAVASCRIPT
        # =====================================

        elif language == "JavaScript":

            file_path = os.path.join(
                temp_dir,
                "program.js"
            )

            with open(
                file_path,
                "w",
                encoding="utf-8"
            ) as file:

                file.write(code)

            return run_command(
                ["node", file_path],
                temp_dir
            )


        # =====================================
        # C
        # =====================================

        elif language == "C":

            source_file = os.path.join(
                temp_dir,
                "program.c"
            )

            executable = os.path.join(
                temp_dir,
                "program.exe"
            )

            with open(
                source_file,
                "w",
                encoding="utf-8"
            ) as file:

                file.write(code)

            compile_result = run_command(
                [
                    "gcc",
                    source_file,
                    "-o",
                    executable
                ],
                temp_dir
            )

            if compile_result["returncode"] != 0:

                return {
                    "success": False,
                    "stdout": "",
                    "stderr": (
                        "❌ C compilation failed.\n\n"
                        + compile_result["stderr"]
                    ),
                    "returncode": compile_result["returncode"]
                }

            return run_command(
                [executable],
                temp_dir
            )


        # =====================================
        # C++
        # =====================================

        elif language == "C++":

            source_file = os.path.join(
                temp_dir,
                "program.cpp"
            )

            executable = os.path.join(
                temp_dir,
                "program.exe"
            )

            with open(
                source_file,
                "w",
                encoding="utf-8"
            ) as file:

                file.write(code)

            compile_result = run_command(
                [
                    "g++",
                    source_file,
                    "-o",
                    executable
                ],
                temp_dir
            )

            if compile_result["returncode"] != 0:

                return {
                    "success": False,
                    "stdout": "",
                    "stderr": (
                        "❌ C++ compilation failed.\n\n"
                        + compile_result["stderr"]
                    ),
                    "returncode": compile_result["returncode"]
                }

            return run_command(
                [executable],
                temp_dir
            )


        # =====================================
        # JAVA
        # =====================================

        elif language == "Java":

            source_file = os.path.join(
                temp_dir,
                "Main.java"
            )

            with open(
                source_file,
                "w",
                encoding="utf-8"
            ) as file:

                file.write(code)

            compile_result = run_command(
                [
                    "javac",
                    source_file
                ],
                temp_dir
            )

            if compile_result["returncode"] != 0:

                return {
                    "success": False,
                    "stdout": "",
                    "stderr": (
                        "❌ Java compilation failed.\n\n"
                        + compile_result["stderr"]
                    ),
                    "returncode": compile_result["returncode"]
                }

            return run_command(
                [
                    "java",
                    "-cp",
                    temp_dir,
                    "Main"
                ],
                temp_dir
            )


        # =====================================
        # UNSUPPORTED LANGUAGE
        # =====================================

        else:

            return {
                "success": False,
                "stdout": "",
                "stderr": f"Unsupported language: {language}",
                "returncode": -1
            }

    finally:

        shutil.rmtree(
            temp_dir,
            ignore_errors=True
        )