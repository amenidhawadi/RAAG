import uuid
from pathlib import Path

import streamlit as st

from src.config import text_of
from src.factory import build_single_agent
from src.graph import ask
from src.multi_agent import build_multi_agent

st.set_page_config(page_title="Assistant universitaire", page_icon="🎓")
st.title("Assistant universitaire")
st.caption("Documents, base de données et Web")

mode = st.sidebar.radio("Architecture", ["Single Agent", "Multi-Agent"])
if st.sidebar.button("Nouvelle conversation") or st.session_state.get("mode") != mode:
    st.session_state.update(mode=mode, tid=str(uuid.uuid4()), history=[])
    try:
        st.session_state.graph = (build_single_agent() if mode == "Single Agent"
                                  else build_multi_agent())
    except Exception as e:
        st.session_state.mode = None
        st.error(f"Initialisation impossible : {e}. Vérifiez le fichier .env et la base.")
        st.stop()


def show(item):
    with st.chat_message(item["role"]):
        st.markdown(item["text"])
        for path in item.get("charts", []):
            if Path(path).exists():
                st.image(path)
        if "trace" in item:
            with st.expander("Traces et sources"):
                st.json(item["trace"])
                st.write(item["stats"])


for item in st.session_state.history:
    show(item)

if question := st.chat_input("Posez votre question"):
    user = {"role": "user", "text": question}
    show(user)
    try:
        with st.spinner("Recherche en cours"):
            out = ask(st.session_state.graph, question, st.session_state.tid)
        charts = [s for t in out["trace"] for s in t.get("sources", []) if s.endswith(".png")]
        tokens = sum(i + o for i, o in out["calls"])
        reply = {"role": "assistant", "text": text_of(out["messages"][-1]),
                 "trace": out["trace"], "charts": charts,
                 "stats": f"Appels LLM : {len(out['calls'])}, tokens : {tokens}"}
        st.session_state.history += [user, reply]
        show(reply)
    except Exception as e:
        st.error(f"La requête a échoué : {e}")
