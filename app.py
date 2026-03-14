import streamlit as st
import os
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(
    page_title="HEERA — Seismic Risk Assessor",
    page_icon="",
    layout="wide",
    initial_sidebar_state="expanded",
)


with st.sidebar:
    st.markdown("## HEERA Foundation")
    st.markdown("### Seismic Risk Assessor")
    st.markdown("*Digital Iron Dome for Dhaka*")
    st.divider()

    api_key = st.text_input(
        "OpenRouter API Key",
        type="password",
        value=os.getenv("OPENROUTER_API_KEY", ""),
        help="Get your key from https://openrouter.ai/keys",
    )

    st.divider()
    st.markdown("### How to Use")
    st.markdown("""
    Describe your building and the AI consultant will:

    1. **Extract** building parameters
    2. **Calculate** vulnerability score using research-backed tools
    3. **Estimate** retrofitting costs from PWD 2022 rates
    4. **Generate** a professional safety report

    **Example:**
    > *"I have a 5-story building in Mirpur built in 1995 with open ground-floor parking."*
    """)

    st.divider()
    st.markdown("### Dhaka Soil Map Guide")
    st.markdown("""
    | Area | Soil Type |
    |------|-----------|
    | Old Dhaka, Dhanmondi, Lalmatia | Madhupur Clay (S2) |
    | Motijheel, Demra, Jatrabari | Alluvial (S3) |
    | Uttara, Mirpur, Aftabnagar | Reclaimed Fill (S4) |
    """)

    st.divider()
    st.markdown("### Research Sources")
    st.markdown("""
    - Ansary et al. (2004) — Soil amplification
    - CDMP (2009) — Seismic risk assessment
    - BNBC 2015 — Building code
    - PWD (2022) — Retrofit cost rates
    """)

    st.divider()
    if st.button("New Assessment", use_container_width=True):
        st.session_state.messages = []
        if "agent" in st.session_state:
            st.session_state.agent.reset()
        st.rerun()

if "messages" not in st.session_state:
    st.session_state.messages = []
if "agent" not in st.session_state:
    st.session_state.agent = None


def get_agent():
    if not api_key:
        return None
    if st.session_state.agent is None:
        try:
            from agent import SeismicRiskAgent
            st.session_state.agent = SeismicRiskAgent(api_key=api_key)
        except Exception as e:
            st.error(f"Failed to initialize agent: {e}")
            return None
    return st.session_state.agent


st.markdown("# Seismic Risk Assessor")
st.markdown(
    "*An agentic AI consultant for earthquake vulnerability assessment in Dhaka. "
    "Powered by deterministic engineering tools — not hallucinations.*"
)
st.divider()

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if prompt := st.chat_input("Describe your building (location, year built, number of floors, parking type)..."):
    if not api_key:
        st.error("Please enter your OpenRouter API key in the sidebar.")
        st.stop()

    with st.chat_message("user"):
        st.markdown(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})

    agent = get_agent()
    if agent is None:
        st.error("Failed to initialize the AI agent. Check your OpenRouter API key.")
        st.stop()

    with st.chat_message("assistant"):
        with st.spinner("Analyzing building parameters and calling engineering tools..."):
            try:
                response = agent.chat(prompt)
                st.markdown(response)
            except Exception as e:
                response = f"Error: {str(e)}"
                st.error(response)

    st.session_state.messages.append({"role": "assistant", "content": response})
