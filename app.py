import json
import os
import uuid
import streamlit as st
from dotenv import load_dotenv
from langgraph.types import Command
from agent.graph import build_graph, to_markdown

load_dotenv()
st.set_page_config(page_title="Talent Market Scout")
try:  # Streamlit Cloud keeps keys in st.secrets
    os.environ.update({k: str(v) for k, v in st.secrets.items()})
except Exception:
    pass


@st.cache_resource
def graph():
    return build_graph()


def run(payload):
    with st.spinner("Scouting the market. Free-tier limits can make this take a few minutes."):
        try:
            st.session_state.result = graph().invoke(payload, st.session_state.config)
        except Exception as e:
            st.error(f"The run stopped ({type(e).__name__}). Check your API keys and limits, then try again.")
            st.stop()
    st.rerun()


st.title("Talent Market Scout")
with st.form("request"):
    role = st.text_input("Role", placeholder="Data Analyst")
    location = st.text_input("Location", placeholder="Bangalore")
    details = st.text_input("Other details (seniority, remote or on-site)")
    currency = st.text_input("Currency (optional)", placeholder="INR")
    approve = st.checkbox("Let me approve the search plan")
    if st.form_submit_button("Create brief"):
        st.session_state.config = {"configurable": {"thread_id": str(uuid.uuid4())}, "max_concurrency": 2}
        run({"request": {"role": role, "location": location, "details": details, "currency": currency},
             "approve_plan": approve})

result = st.session_state.get("result")
if result and "__interrupt__" in result:
    ask = result["__interrupt__"][0].value
    if ask["type"] == "clarify":
        st.info("\n".join(f"- {q}" for q in ask["questions"]))
        reply = st.text_input("Your answer")
        ready = st.button("Send answer", disabled=not reply)
    else:
        st.json(ask["plan"])
        reply = st.text_input("New titles, comma separated (leave empty to approve)")
        ready = st.button("Continue")
    if ready:
        run(Command(resume=reply or "ok"))
elif result:
    md = to_markdown(result["brief"])
    st.markdown(md)
    st.download_button("Download Markdown", md, "brief.md")
    st.download_button("Download JSON", json.dumps(result["brief"], indent=2), "brief.json")
