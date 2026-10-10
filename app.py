
import streamlit as st
from rag import answer_question

st.set_page_config(
    page_title="Scheme Saathi AI",
    page_icon="🇮🇳",
    layout="centered"
)

st.title("🇮🇳 Scheme Saathi AI")
st.subheader("Government schemes, ab aapki language mein")

st.write(
    "Sarkari yojnaon ke benefits, eligibility aur "
    "apply karne ke process ke baare mein poochhein."
)

language = st.selectbox(
    "Choose your response language",
    ["Hinglish", "Hindi", "English"]
)

if "messages" not in st.session_state:
    st.session_state.messages = []

# Display previous messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

        if message.get("sources"):
            with st.expander("View source documents"):
                for source in message["sources"]:
                    st.write(
                        f"- {source['source']}, "
                        f"page {source['page']}"
                    )

question = st.chat_input("Apna question yahan likhein...")

if question:
    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.markdown(question)

    instructions = {
        "Hinglish": (
            "Reply in Hinglish using Roman script."
        ),
        "Hindi": (
            "Reply in Hindi using Devanagari script."
        ),
        "English": (
            "Reply in English."
        )
    }

    enhanced_question = (
        f"{question}\n\n"
        f"Response language: {instructions[language]}"
    )

    with st.chat_message("assistant"):
        with st.spinner(
            "Scheme documents search ho rahe hain..."
        ):
            try:
                result = answer_question(enhanced_question)

                answer = result["answer"]
                sources = result["sources"]

                st.markdown(answer)

                if sources:
                    with st.expander("View source documents"):
                        for source in sources:
                            st.write(
                                f"- {source['source']}, "
                                f"page {source['page']}"
                            )

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer,
                    "sources": sources
                })

            except Exception as error:
                st.error(
                    "Answer generate nahi ho paya. "
                    "Ollama, model aur vector database "
                    "ka connection check karein."
                )
                st.caption(str(error))
