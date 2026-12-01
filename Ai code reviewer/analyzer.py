import ast
import re


def analyze_python_code(code):
    results = {
        "syntax_error": None,
        "issues": [],
        "metrics": {},
    }

    # -----------------------------
    # 1. Syntax checking
    # -----------------------------
    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        results["syntax_error"] = (
            f"Syntax error on line {e.lineno}: {e.msg}"
        )
        return results

    # -----------------------------
    # 2. Basic metrics
    # -----------------------------
    lines = code.splitlines()

    results["metrics"]["total_lines"] = len(lines)
    results["metrics"]["code_lines"] = len(
        [line for line in lines if line.strip()]
    )
    results["metrics"]["functions"] = len(
        [node for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)]
    )
    results["metrics"]["classes"] = len(
        [node for node in ast.walk(tree) if isinstance(node, ast.ClassDef)]
    )

    # -----------------------------
    # 3. Long lines
    # -----------------------------
    for line_number, line in enumerate(lines, start=1):
        if len(line) > 100:
            results["issues"].append({
                "type": "Code Quality",
                "severity": "Warning",
                "line": line_number,
                "message": "Line is longer than 100 characters."
            })

    # -----------------------------
    # 4. TODO / FIXME
    # -----------------------------
    for line_number, line in enumerate(lines, start=1):
        if "TODO" in line.upper() or "FIXME" in line.upper():
            results["issues"].append({
                "type": "Code Quality",
                "severity": "Info",
                "line": line_number,
                "message": "TODO/FIXME comment found."
            })

    # -----------------------------
    # 5. Dangerous eval()
    # -----------------------------
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name):
                if node.func.id == "eval":
                    results["issues"].append({
                        "type": "Security",
                        "severity": "High",
                        "line": node.lineno,
                        "message": "Use of eval() can execute arbitrary code."
                    })

    # -----------------------------
    # 6. Dangerous exec()
    # -----------------------------
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name):
                if node.func.id == "exec":
                    results["issues"].append({
                        "type": "Security",
                        "severity": "High",
                        "line": node.lineno,
                        "message": "Use of exec() can execute arbitrary code."
                    })

    # -----------------------------
    # 7. Bare except
    # -----------------------------
    for node in ast.walk(tree):
        if isinstance(node, ast.ExceptHandler):
            if node.type is None:
                results["issues"].append({
                    "type": "Code Quality",
                    "severity": "Warning",
                    "line": node.lineno,
                    "message": "Bare except detected. Catch specific exceptions instead."
                })

    return results