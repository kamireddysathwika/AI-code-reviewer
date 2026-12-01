import re
import ast
import os
import subprocess
import tempfile
import shutil


# =========================================================
# PYTHON ANALYZER
# =========================================================

def analyze_python(code):

    issues = []

    lines = code.splitlines()

    total_lines = len(lines)

    code_lines = sum(
        1 for line in lines
        if line.strip() and not line.strip().startswith("#")
    )

    blank_lines = sum(
        1 for line in lines
        if not line.strip()
    )

    comment_lines = sum(
        1 for line in lines
        if line.strip().startswith("#")
    )

    functions = 0
    classes = 0

    # -----------------------------------------------------
    # Python syntax checking
    # -----------------------------------------------------

    try:

        tree = ast.parse(code)

        for node in ast.walk(tree):

            if isinstance(
                node,
                (ast.FunctionDef, ast.AsyncFunctionDef)
            ):
                functions += 1

            elif isinstance(node, ast.ClassDef):
                classes += 1

    except SyntaxError as e:

        issues.append({
            "severity": "High",
            "type": "Syntax Error",
            "line": e.lineno or 0,
            "message": e.msg
        })

    # -----------------------------------------------------
    # Common Python issues
    # -----------------------------------------------------

    for line_number, line in enumerate(
        lines,
        start=1
    ):

        if len(line) > 100:

            issues.append({
                "severity": "Warning",
                "type": "Long Line",
                "line": line_number,
                "message": "Line is longer than 100 characters."
            })

        if "TODO" in line or "FIXME" in line:

            issues.append({
                "severity": "Info",
                "type": "TODO/FIXME",
                "line": line_number,
                "message": "Unfinished work marker found."
            })

        if "eval(" in line:

            issues.append({
                "severity": "High",
                "type": "Security Risk",
                "line": line_number,
                "message": "eval() can execute arbitrary code."
            })

        if "exec(" in line:

            issues.append({
                "severity": "High",
                "type": "Security Risk",
                "line": line_number,
                "message": "exec() can execute arbitrary code."
            })

        if line.strip() == "except:":

            issues.append({
                "severity": "Warning",
                "type": "Exception Handling",
                "line": line_number,
                "message": "Bare except catches every exception."
            })

    return {
        "metrics": {
            "total_lines": total_lines,
            "code_lines": code_lines,
            "blank_lines": blank_lines,
            "comment_lines": comment_lines,
            "functions": functions,
            "classes": classes
        },
        "issues": issues
    }


# =========================================================
# COMPILER / RUNTIME SYNTAX CHECK
# =========================================================

def check_compilation(code, language):

    issues = []

    temp_dir = tempfile.mkdtemp()

    try:

        # -------------------------------------------------
        # JAVASCRIPT
        # -------------------------------------------------

        if language == "JavaScript":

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

            result = subprocess.run(
                [
                    "node",
                    "--check",
                    file_path
                ],
                capture_output=True,
                text=True,
                timeout=5
            )

            if result.returncode != 0:

                error = result.stderr.strip()

                lines = error.splitlines()

                line_number = 0
                message = error

                for line in lines:

                    match = re.search(
                        r"program\.js:(\d+)",
                        line
                    )

                    if match:

                        line_number = int(
                            match.group(1)
                        )

                    if "SyntaxError:" in line:

                        message = line.split(
                            "SyntaxError:",
                            1
                        )[-1].strip()

                issues.append({
                    "severity": "High",
                    "type": "Syntax Error",
                    "line": line_number,
                    "message": message
                })


        # -------------------------------------------------
        # C
        # -------------------------------------------------

        elif language == "C":

            source_file = os.path.join(
                temp_dir,
                "program.c"
            )

            object_file = os.path.join(
                temp_dir,
                "program.o"
            )

            with open(
                source_file,
                "w",
                encoding="utf-8"
            ) as file:

                file.write(code)

            result = subprocess.run(
                [
                    "gcc",
                    "-fsyntax-only",
                    source_file
                ],
                capture_output=True,
                text=True,
                timeout=5
            )

            if result.returncode != 0:

                issues.extend(
                    parse_compiler_errors(
                        result.stderr,
                        "program.c"
                    )
                )


        # -------------------------------------------------
        # C++
        # -------------------------------------------------

        elif language == "C++":

            source_file = os.path.join(
                temp_dir,
                "program.cpp"
            )

            with open(
                source_file,
                "w",
                encoding="utf-8"
            ) as file:

                file.write(code)

            result = subprocess.run(
                [
                    "g++",
                    "-fsyntax-only",
                    source_file
                ],
                capture_output=True,
                text=True,
                timeout=5
            )

            if result.returncode != 0:

                issues.extend(
                    parse_compiler_errors(
                        result.stderr,
                        "program.cpp"
                    )
                )


        # -------------------------------------------------
        # JAVA
        # -------------------------------------------------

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

            result = subprocess.run(
                [
                    "javac",
                    source_file
                ],
                capture_output=True,
                text=True,
                timeout=5
            )

            if result.returncode != 0:

                issues.extend(
                    parse_java_errors(
                        result.stderr
                    )
                )


    except subprocess.TimeoutExpired:

        issues.append({
            "severity": "High",
            "type": "Compilation Timeout",
            "line": 0,
            "message": "Syntax checking took too long."
        })

    except FileNotFoundError:

        issues.append({
            "severity": "Warning",
            "type": "Compiler Not Found",
            "line": 0,
            "message": (
                f"The required compiler/runtime for "
                f"{language} was not found in PATH."
            )
        })

    except Exception as e:

        issues.append({
            "severity": "Warning",
            "type": "Analysis Error",
            "line": 0,
            "message": str(e)
        })

    finally:

        shutil.rmtree(
            temp_dir,
            ignore_errors=True
        )

    return issues


# =========================================================
# C / C++ ERROR PARSER
# =========================================================

def parse_compiler_errors(error_text, filename):

    issues = []

    for line in error_text.splitlines():

        if "error:" not in line:
            continue

        line_number = 0

        # Example:
        # program.c:6:5: error: expected ';'

        match = re.search(
            rf"{re.escape(filename)}:(\d+):(\d+):\s*error:\s*(.*)",
            line
        )

        if match:

            line_number = int(
                match.group(1)
            )

            message = match.group(3).strip()

        else:

            message = line.split(
                "error:",
                1
            )[-1].strip()

        issues.append({
            "severity": "High",
            "type": "Compilation Error",
            "line": line_number,
            "message": message
        })

    return issues


# =========================================================
# JAVA ERROR PARSER
# =========================================================

def parse_java_errors(error_text):

    issues = []

    for line in error_text.splitlines():

        # Example:
        # Main.java:8: error: ';' expected

        match = re.search(
            r"Main\.java:(\d+):\s*error:\s*(.*)",
            line
        )

        if match:

            line_number = int(
                match.group(1)
            )

            message = match.group(2).strip()

            issues.append({
                "severity": "High",
                "type": "Compilation Error",
                "line": line_number,
                "message": message
            })

    return issues


# =========================================================
# GENERAL ANALYZER
# =========================================================

def analyze_general_code(code, language):

    lines = code.splitlines()

    total_lines = len(lines)

    blank_lines = sum(
        1 for line in lines
        if not line.strip()
    )

    code_lines = sum(
        1 for line in lines
        if line.strip()
    )

    comment_lines = 0

    functions = 0

    classes = 0

    # -----------------------------------------------------
    # Count comments
    # -----------------------------------------------------

    for line in lines:

        stripped = line.strip()

        if stripped.startswith("//"):

            comment_lines += 1

        elif stripped.startswith("/*"):

            comment_lines += 1

        elif stripped.startswith("*"):

            comment_lines += 1

        elif stripped.startswith("#"):

            comment_lines += 1


    # =====================================================
    # JAVASCRIPT
    # =====================================================

    if language == "JavaScript":

        functions = len(
            re.findall(
                r"\bfunction\s+\w+\s*\(",
                code
            )
        )

        functions += len(
            re.findall(
                r"=>",
                code
            )
        )

        classes = len(
            re.findall(
                r"\bclass\s+\w+",
                code
            )
        )


    # =====================================================
    # C
    # =====================================================

    elif language == "C":

        functions = len(
            re.findall(
                r"\b[a-zA-Z_]\w*\s*\([^;{}]*\)\s*\{",
                code
            )
        )


    # =====================================================
    # C++
    # =====================================================

    elif language == "C++":

        functions = len(
            re.findall(
                r"\b[a-zA-Z_]\w*\s*\([^;{}]*\)\s*\{",
                code
            )
        )

        classes = len(
            re.findall(
                r"\bclass\s+\w+",
                code
            )
        )


    # =====================================================
    # JAVA
    # =====================================================

    elif language == "Java":

        functions = len(
            re.findall(
                r"\b[a-zA-Z_]\w*\s+\w+\s*\([^;{}]*\)\s*\{",
                code
            )
        )

        classes = len(
            re.findall(
                r"\bclass\s+\w+",
                code
            )
        )


    # =====================================================
    # BASIC ISSUES
    # =====================================================

    issues = []

    for line_number, line in enumerate(
        lines,
        start=1
    ):

        if len(line) > 100:

            issues.append({
                "severity": "Warning",
                "type": "Long Line",
                "line": line_number,
                "message": "Line is longer than 100 characters."
            })

        if "TODO" in line or "FIXME" in line:

            issues.append({
                "severity": "Info",
                "type": "TODO/FIXME",
                "line": line_number,
                "message": "Unfinished work marker found."
            })


    # =====================================================
    # JAVASCRIPT ISSUES
    # =====================================================

    if language == "JavaScript":

        for line_number, line in enumerate(
            lines,
            start=1
        ):

            if "eval(" in line:

                issues.append({
                    "severity": "High",
                    "type": "Security Risk",
                    "line": line_number,
                    "message": "eval() can execute arbitrary code."
                })

            if re.search(
                r"\bvar\s+",
                line
            ):

                issues.append({
                    "severity": "Info",
                    "type": "Code Quality",
                    "line": line_number,
                    "message": (
                        "Consider using let or const "
                        "instead of var."
                    )
                })


    # =====================================================
    # C / C++ ISSUES
    # =====================================================

    if language in ["C", "C++"]:

        for line_number, line in enumerate(
            lines,
            start=1
        ):

            if "gets(" in line:

                issues.append({
                    "severity": "High",
                    "type": "Security Risk",
                    "line": line_number,
                    "message": (
                        "gets() is unsafe and should "
                        "not be used."
                    )
                })

            if "strcpy(" in line:

                issues.append({
                    "severity": "Warning",
                    "type": "Security Risk",
                    "line": line_number,
                    "message": (
                        "strcpy() can cause buffer overflow."
                    )
                })


    # =====================================================
    # JAVA ISSUES
    # =====================================================

    if language == "Java":

        for line_number, line in enumerate(
            lines,
            start=1
        ):

            if "Runtime.getRuntime().exec" in line:

                issues.append({
                    "severity": "High",
                    "type": "Security Risk",
                    "line": line_number,
                    "message": (
                        "Executing system commands "
                        "can be dangerous."
                    )
                })


    # =====================================================
    # COMPILER / SYNTAX CHECK
    # =====================================================

    compiler_issues = check_compilation(
        code,
        language
    )

    issues.extend(
        compiler_issues
    )


    return {
        "metrics": {
            "total_lines": total_lines,
            "code_lines": code_lines,
            "blank_lines": blank_lines,
            "comment_lines": comment_lines,
            "functions": functions,
            "classes": classes
        },
        "issues": issues
    }


# =========================================================
# MAIN ANALYZER FUNCTION
# =========================================================

def analyze_code(code, language):

    if language == "Python":

        return analyze_python(code)

    else:

        return analyze_general_code(
            code,
            language
        )

