


## 4. BE/code_analyzer.py

import ast
from pathlib import Path

class CodeAnalyzer:
    @staticmethod
    def analyze_codebase(repo_path):
        code_graph = {
            "modules": {},
            "classes": {},
            "functions": {},
            "relationships": []
        }
        
        # Analyze Python files
        python_files = list(Path(repo_path).rglob("*.py"))
        
        for file_path in python_files:
            CodeAnalyzer._analyze_python_file(file_path, code_graph, repo_path)
        
        return {"code_graph": code_graph}
    
    @staticmethod
    def _analyze_python_file(file_path, code_graph, repo_path):
        try:
            relative_path = file_path.relative_to(repo_path)
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            
            tree = ast.parse(content)
            
            # Module info
            module_name = file_path.stem
            code_graph["modules"][str(relative_path)] = {
                "name": module_name,
                "path": str(relative_path),
                "classes": [],
                "functions": []
            }
            
            # Extract classes and functions
            for node in ast.walk(tree):
                if isinstance(node, ast.ClassDef):
                    class_info = {
                        "name": node.name,
                        "line": node.lineno,
                        "methods": [n.name for n in node.body if isinstance(n, ast.FunctionDef)]
                    }
                    full_name = f"{module_name}.{node.name}"
                    code_graph["classes"][full_name] = class_info
                    code_graph["modules"][str(relative_path)]["classes"].append(node.name)
                
                elif isinstance(node, ast.FunctionDef):
                    func_info = {
                        "name": node.name,
                        "line": node.lineno
                    }
                    full_name = f"{module_name}.{node.name}"
                    code_graph["functions"][full_name] = func_info
                    code_graph["modules"][str(relative_path)]["functions"].append(node.name)
                    
        except Exception as e:
            print(f"Error analyzing {file_path}: {e}")