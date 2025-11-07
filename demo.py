
"""
Codebase Genius Demo
Run from project root directory
"""

import requests
import os
import sys

def main():
    print("🚀 Codebase Genius Demo")
    print("=" * 40)
    
    # Check backend
    try:
        response = requests.get("http://localhost:8000/", timeout=5)
        print("✅ Backend is running")
    except:
        print("❌ Backend not found")
        print("Run: cd BE && jac serve main.jac")
        return
    
    # Test with sample repo
    test_url = "https://github.com/jaseci-labs/jac-workflow-engine"
    print(f"Testing with: {test_url}")
    
    try:
        response = requests.post(
            "http://localhost:8000/js/walker_run",
            json={
                "name": "generate_documentation", 
                "ctx": {"github_url": test_url}
            },
            timeout=120
        )
        
        if response.status_code == 200:
            result = response.json()
            if result.get('status') == 'success':
                print("✅ Documentation generated!")
                print(f"📁 File: {result.get('documentation_path')}")
                
                # Show file contents preview
                docs_path = result.get('documentation_path')
                if docs_path and os.path.exists(docs_path):
                    with open(docs_path, 'r') as f:
                        content = f.read()
                    print(f"📄 Generated {len(content)} characters of documentation")
            else:
                print(f"❌ Failed: {result.get('error')}")
        else:
            print(f"❌ HTTP Error: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()