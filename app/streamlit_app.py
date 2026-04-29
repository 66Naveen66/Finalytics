import streamlit as st
import subprocess
import webbrowser
import time
import os
import sys

# Ensure this script routes out of classic Streamlit UI into the new decoupled architecture.
st.set_page_config(page_title="FINALYTICS System Redirect", page_icon="🚀", layout="centered")

st.markdown("""
# 🚀 FINALYTICS AI Platform
**Architecture Upgrade Complete**

The system has successfully migrated from the classic Streamlit webview to a high-performance **Decoupled Architecture** (Native FastAPI + Custom Glassmorphism UI).

### Booting Backend Engine...
Please wait while the AI RAG server starts up gracefully...
""")

# We run Uvicorn programmatically as a detached process when Streamlit boots.
# Added process polling to ensure it restarts if it crashes.
is_running = False
if "fastapi_server" in st.session_state:
    if st.session_state.fastapi_server.poll() is None:
        is_running = True
    else:
        st.warning("⚠️ **Backend Engine detected a crash.** Attempting autonomic recovery...")

if not is_running:
    with st.spinner("Initializing Vector Engine and Groq Integrations..."):
        # Get path to root
        root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
        
        # Smart Python Discovery (Prefer Virtual Environment)
        venv_python = os.path.join(root_dir, ".venv", "bin", "python")
        if not os.path.exists(venv_python):
             venv_python = os.path.join(root_dir, "venv", "bin", "python")
        
        python_exec = venv_python if os.path.exists(venv_python) else sys.executable
        
        # Start the FastAPI Server
        st.session_state.fastapi_server = subprocess.Popen(
            [python_exec, "-m", "uvicorn", "app.api:app", "--host", "127.0.0.1", "--port", "8000"],
            cwd=root_dir
        )
        
        # Give it a second to bind to port
        time.sleep(3)
        
        # Open the user's browser automatically if not already tracked
        if "browser_opened" not in st.session_state:
            webbrowser.open_new_tab("http://127.0.0.1:8000/dashboard.html")
            st.session_state.browser_opened = True

if st.button("🔄 Force Restart Backend (Emergency)"):
    if "fastapi_server" in st.session_state:
        st.session_state.fastapi_server.terminate()
        del st.session_state.fastapi_server
    st.rerun()

st.success("✅ **System Online**. The platform has launched securely in your default web browser.")
st.info("💡 **Link:** [http://127.0.0.1:8000/dashboard.html](http://127.0.0.1:8000/dashboard.html)")

st.warning("⚠️ **Keep this terminal window running** to keep the core AI background tasks alive. Press `Ctrl+C` in your terminal when you wish to shut down.")
