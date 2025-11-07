import streamlit as st
import requests
import json

st.set_page_config(
    page_title="Codebase Genius",
    page_icon="📚",
    layout="wide"
)

st.title("📚 Codebase Genius")
st.markdown("AI-powered code documentation system")

# Configuration
api_url = st.sidebar.text_input("Jac Server URL", "http://localhost:8000")
github_url = st.text_input("GitHub Repository URL", placeholder="https://github.com/username/repo")

if st.button("Generate Documentation"):
    if not github_url:
        st.error("Please enter a GitHub URL")
    else:
        with st.spinner("Generating documentation..."):
            try:
                response = requests.post(
                    f"{api_url}/js/walker_run",
                    json={
                        "name": "api_generate",
                        "ctx": {"github_url": github_url}
                    }
                )
                
                if response.status_code == 200:
                    result = response.json()
                    if "report" in result and result["report"]:
                        report_data = result["report"][0]
                        if report_data.get("status") == "success":
                            st.success("Documentation generated successfully!")
                            st.json(report_data)
                        else:
                            st.error(f"Error: {report_data.get('message')}")
                else:
                    st.error(f"API Error: {response.text}")
                    
            except Exception as e:
                st.error(f"Connection error: {str(e)}")

