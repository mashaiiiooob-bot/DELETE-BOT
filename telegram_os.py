import ast
import io
import sys
import traceback
import contextlib
from utils.logger import logger

class SafeExecutor(ast.NodeVisitor):
    """
    AST-based safety checker. Blocks dangerous imports and calls.
    """
    BLACKLIST_MODULES = {"os", "sys", "subprocess", "shutil", "importlib", "pty", "socket", "ctypes", "multiprocessing"}
    BLACKLIST_NAMES = {"eval", "exec", "open", "compile", "__import__", "input", "globals", "locals"}

    def __init__(self):
        self.violations = []

    def visit_Import(self, node):
        for alias in node.names:
            if alias.name.split('.')[0] in self.BLACKLIST_MODULES:
                self.violations.append(f"Blocked import: {alias.name}")
        self.generic_visit(node)

    def visit_ImportFrom(self, node):
        if node.module and node.module.split('.')[0] in self.BLACKLIST_MODULES:
            self.violations.append(f"Blocked import: {node.module}")
        self.generic_visit(node)

    def visit_Call(self, node):
        if isinstance(node.func, ast.Name) and node.func.id in self.BLACKLIST_NAMES:
            self.violations.append(f"Blocked call: {node.func.id}")
        self.generic_visit(node)

def is_safe(code_str):
    try:
        tree = ast.parse(code_str)
        checker = SafeExecutor()
        checker.visit(tree)
        return not checker.violations, checker.violations
    except SyntaxError as e:
        return False, [f"SyntaxError: {e}"]

def execute_code(code_str, context=None):
    """Executes code and captures stdout/stderr and return value."""
    if context is None:
        context = {}

    is_safe_code, violations = is_safe(code_str)
    if not is_safe_code:
        return None, "\n".join(violations)

    stdout = io.StringIO()
    try:
        # Compile in 'exec' mode to capture prints
        compiled = compile(code_str, "<telegram_os>", "exec")
        with contextlib.redirect_stdout(stdout):
            exec(compiled, context)
        
        output = stdout.getvalue()
        return output.strip() if output else "(no output)", None
    except Exception:
        return None, traceback.format_exc()

# Shared execution context (persists across /run calls)
EXEC_CONTEXT = {}
