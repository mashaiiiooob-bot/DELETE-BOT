import ast
import os
import json
from utils.logger import logger

class DependencyAnalyzer:
    def __init__(self, root_dir="."):
        self.root_dir = root_dir
        self.graph = {} # {file: [dependencies]}

    def analyze_all(self):
        for f in os.listdir(self.root_dir):
            if f.endswith(".py"):
                self.graph[f] = self.analyze_file(f)
        return self.graph

    def analyze_file(self, filepath):
        deps = set()
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                tree = ast.parse(f.read())
                
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        deps.add(alias.name.split('.')[0])
                elif isinstance(node, ast.ImportFrom):
                    if node.module:
                        deps.add(node.module.split('.')[0])
        except Exception as e:
            logger.error(f"Failed to analyze {filepath}: {e}")
            
        # Filter out standard libs and external libs
        local_deps = [d for d in deps if f"{d}.py" in self.graph or os.path.exists(f"{d}.py")]
        return local_deps

    def save_graph(self, filename="dependency_graph.json"):
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(self.graph, f, indent=2, ensure_ascii=False)
        logger.info(f"💾 Saved dependency graph to {filename}")
