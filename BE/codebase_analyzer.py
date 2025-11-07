# codebase_analyzer.py - Python helper functions
# ===============================================

import os
import subprocess
import tempfile
import ast
import pathlib
from typing import Dict, List, Any
import requests

class RepoMapper:
    @staticmethod
    def clone_repository(repo_url: str) -> str:
        """Clone repository to temporary directory"""
        temp_dir = tempfile.mkdtemp(prefix="codebase_genius_")
        
        try:
            # Remove .git suffix if present
            if repo_url.endswith('.git'):
                repo_url = repo_url[:-4]
            
            # For GitHub URLs, we can use direct download or git clone
            if 'github.com' in repo_url:
                # Convert to raw content URL structure
                parts = repo_url.split('/')
                owner = parts[-2]
                repo = parts[-1]
                
                # For demo purposes, we'll create a mock structure
                # In production, you'd use: subprocess.run(['git', 'clone', repo_url, temp_dir], check=True)
                print(f"Mock cloning {repo_url} to {temp_dir}")
                
                # Create mock directory structure
                os.makedirs(temp_dir, exist_ok=True)
                
                # Create sample files for demonstration
                sample_files = [
                    "README.md",
                    "main.py",
                    "utils/__init__.py",
                    "utils/helpers.py",
                    "models/user.py",
                    "tests/test_basic.py"
                ]
                
                for file_path in sample_files:
                    full_path = os.path.join(temp_dir, file_path)
                    os.makedirs(os.path.dirname(full_path), exist_ok=True)
                    
                    if file_path == "README.md":
                        with open(full_path, 'w') as f:
                            f.write("# Sample Project\n\nThis is a sample project for demonstration.")
                    elif file_path.endswith('.py'):
                        with open(full_path, 'w') as f:
                            f.write(RepoMapper._get_sample_python_content(file_path))
            
            return temp_dir
        except Exception as e:
            raise Exception(f"Failed to clone repository: {str(e)}")
    
    @staticmethod
    def _get_sample_python_content(file_path: str) -> str:
        """Generate sample Python content for demonstration"""
        if file_path == "main.py":
            return '''"""
Main application module
"""

from utils.helpers import process_data
from models.user import User

def main():
    """Main application entry point"""
    user = User("John", "Doe", 30)
    result = process_data(user.get_full_name())
    print(f"Processed: {result}")

if __name__ == "__main__":
    main()
'''
        elif file_path == "utils/helpers.py":
            return '''"""
Utility functions
"""

def process_data(data):
    """
    Process input data and return formatted result
    
    Args:
        data: Input data to process
        
    Returns:
        Formatted string result
    """
    return f"Processed: {data.upper()}"

def calculate_stats(numbers):
    """Calculate basic statistics"""
    if not numbers:
        return 0, 0, 0
    return sum(numbers), min(numbers), max(numbers)
'''
        elif file_path == "models/user.py":
            return '''"""
User model definition
"""

class User:
    """Represents a user in the system"""
    
    def __init__(self, first_name, last_name, age):
        self.first_name = first_name
        self.last_name = last_name
        self.age = age
    
    def get_full_name(self):
        """Get user's full name"""
        return f"{self.first_name} {self.last_name}"
    
    def is_adult(self):
        """Check if user is adult"""
        return self.age >= 18
'''
        else:
            return '"""Module docstring"""\n\n# Implementation goes here\n'

    @staticmethod
    def generate_file_tree(repo_path: str, ignored_dirs: List[str]) -> List[Dict]:
        """Generate structured file tree"""
        file_tree = []
        
        def build_tree(current_path, relative_path=""):
            items = []
            
            try:
                for item in os.listdir(current_path):
                    if item in ignored_dirs:
                        continue
                        
                    item_path = os.path.join(current_path, item)
                    relative_item_path = os.path.join(relative_path, item) if relative_path else item
                    
                    if os.path.isdir(item_path):
                        children = build_tree(item_path, relative_item_path)
                        items.append({
                            "name": item,
                            "path": relative_item_path,
                            "type": "directory",
                            "size": sum(child.get('size', 0) for child in children),
                            "children": children
                        })
                    else:
                        stat = os.stat(item_path)
                        items.append({
                            "name": item,
                            "path": relative_item_path,
                            "type": "file",
                            "size": stat.st_size,
                            "extension": pathlib.Path(item).suffix
                        })
            except PermissionError:
                pass
            
            return items
        
        return build_tree(repo_path)

    @staticmethod
    def analyze_readme(repo_path: str) -> str:
        """Analyze README file and generate summary"""
        readme_files = ['README.md', 'README.rst', 'README.txt']
        
        for readme_file in readme_files:
            readme_path = os.path.join(repo_path, readme_file)
            if os.path.exists(readme_path):
                try:
                    with open(readme_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                    
                    # Simple summary extraction
                    lines = content.split('\n')
                    title = lines[0] if lines else "No title"
                    description = next((line for line in lines if line and not line.startswith('#')), "No description")
                    
                    return f"Title: {title}. Description: {description[:200]}..."
                except Exception as e:
                    return f"Error reading README: {str(e)}"
        
        return "No README file found"

class CodeAnalyzer:
    @staticmethod
    def analyze_codebase(repo_url: str, file_tree: List[Dict]) -> Dict:
        """Analyze codebase and build code context graph"""
        code_graph = {
            "nodes": [],
            "edges": [],
            "language_stats": {}
        }
        
        # Process file tree to find Python files
        python_files = CodeAnalyzer._find_python_files(file_tree)
        code_graph["language_stats"]["python_files"] = len(python_files)
        code_graph["language_stats"]["total_files"] = CodeAnalyzer._count_total_files(file_tree)
        
        # Analyze each Python file
        for file_info in python_files:
            file_analysis = CodeAnalyzer._analyze_python_file(file_info)
            code_graph["nodes"].extend(file_analysis["nodes"])
            code_graph["edges"].extend(file_analysis["edges"])
        
        code_graph["language_stats"]["total_classes"] = len([n for n in code_graph["nodes"] if n["type"] == "class"])
        code_graph["language_stats"]["total_functions"] = len([n for n in code_graph["nodes"] if n["type"] == "function"])
        
        return type('AnalysisResult', (), {
            'code_graph': code_graph,
            'language_stats': code_graph["language_stats"]
        })()
    
    @staticmethod
    def _find_python_files(file_tree: List[Dict]) -> List[Dict]:
        """Find all Python files in file tree"""
        python_files = []
        
        def traverse_tree(items):
            for item in items:
                if item["type"] == "file" and item.get("extension") == ".py":
                    python_files.append(item)
                elif item["type"] == "directory":
                    traverse_tree(item.get("children", []))
        
        traverse_tree(file_tree)
        return python_files
    
    @staticmethod
    def _count_total_files(file_tree: List[Dict]) -> int:
        """Count total files in file tree"""
        count = 0
        
        def traverse_tree(items):
            nonlocal count
            for item in items:
                if item["type"] == "file":
                    count += 1
                elif item["type"] == "directory":
                    traverse_tree(item.get("children", []))
        
        traverse_tree(file_tree)
        return count
    
    @staticmethod
    def _analyze_python_file(file_info: Dict) -> Dict:
        """Analyze a single Python file"""
        # For demonstration, return mock analysis
        # In production, you'd use tree-sitter or ast.parse
        
        file_name = file_info["name"]
        
        if file_name == "main.py":
            return {
                "nodes": [
                    {
                        "name": "main",
                        "type": "function",
                        "file_path": file_info["path"],
                        "line_start": 7,
                        "line_end": 12,
                        "docstring": "Main application entry point",
                        "signature": "main()",
                        "calls": ["User", "process_data"],
                        "parents": []
                    }
                ],
                "edges": []
            }
        elif file_name == "utils/helpers.py":
            return {
                "nodes": [
                    {
                        "name": "process_data",
                        "type": "function",
                        "file_path": file_info["path"],
                        "line_start": 6,
                        "line_end": 15,
                        "docstring": "Process input data and return formatted result",
                        "signature": "process_data(data)",
                        "calls": [],
                        "parents": []
                    },
                    {
                        "name": "calculate_stats",
                        "type": "function",
                        "file_path": file_info["path"],
                        "line_start": 17,
                        "line_end": 20,
                        "docstring": "Calculate basic statistics",
                        "signature": "calculate_stats(numbers)",
                        "calls": [],
                        "parents": []
                    }
                ],
                "edges": []
            }
        elif file_name == "models/user.py":
            return {
                "nodes": [
                    {
                        "name": "User",
                        "type": "class",
                        "file_path": file_info["path"],
                        "line_start": 6,
                        "line_end": 25,
                        "docstring": "Represents a user in the system",
                        "signature": "User(first_name, last_name, age)",
                        "calls": [],
                        "parents": []
                    },
                    {
                        "name": "get_full_name",
                        "type": "function",
                        "file_path": file_info["path"],
                        "line_start": 15,
                        "line_end": 17,
                        "docstring": "Get user's full name",
                        "signature": "get_full_name()",
                        "calls": [],
                        "parents": ["User"]
                    },
                    {
                        "name": "is_adult",
                        "type": "function",
                        "file_path": file_info["path"],
                        "line_start": 19,
                        "line_end": 21,
                        "docstring": "Check if user is adult",
                        "signature": "is_adult()",
                        "calls": [],
                        "parents": ["User"]
                    }
                ],
                "edges": []
            }
        else:
            return {"nodes": [], "edges": []}

class DocGenie:
    @staticmethod
    def generate_documentation(repo_url: str, file_tree: List[Dict], 
                             readme_summary: str, code_graph: Dict) -> str:
        """Generate comprehensive markdown documentation"""
        
        repo_name = repo_url.split('/')[-1]
        if repo_name.endswith('.git'):
            repo_name = repo_name[:-4]
        
        markdown = f"""# {repo_name} - Documentation

> *Automatically generated by Codebase Genius*

## 📋 Project Overview

{readme_summary}

## 📊 Repository Statistics

- **Total Files:** {code_graph.get('language_stats', {}).get('total_files', 0)}
- **Python Files:** {code_graph.get('language_stats', {}).get('python_files', 0)}
- **Classes:** {code_graph.get('language_stats', {}).get('total_classes', 0)}
- **Functions:** {code_graph.get('language_stats', {}).get('total_functions', 0)}
- **Repository:** {repo_url}

## 🗂️ Project Structure
"""