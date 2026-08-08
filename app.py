import os
import streamlit as st

from utils.pdf_loader import extract_text_from_pdf
from utils.ocr import extract_text_from_image
from utils.cleaner import clean_text
from utils.summarizer import generate_summary, ask_document
from utils.rag import store_document, search_document
from utils.extractor import extract_information

# --------------------------------------------------
# Streamlit Page Config
# --------------------------------------------------
st.set_page_config(
    page_title="DocuMind AI",
    page_icon="📄",
    layout="wide"
)

# --------------------------------------------------
# Sidebar
# --------------------------------------------------
with st.sidebar:
    st.title("📄 DocuMind AI")

    st.markdown("---")

    st.subheader("Supported Files")

    st.write("✅ PDF")
    st.write("✅ JPG")
    st.write("✅ JPEG")
    st.write("✅ PNG")

    st.markdown("---")

    st.info("Upload a document to begin.")

    st.markdown("---")

    st.subheader("About")

    st.write("""
    AI-powered Document Intelligence System

    • OCR

    • AI Summary

    • Document Chat (RAG)

    • Information Extraction
    """)

# --------------------------------------------------
# Directories
# --------------------------------------------------
UPLOAD_DIR = "data/uploads"
EXTRACT_DIR = "data/extracted"

os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(EXTRACT_DIR, exist_ok=True)

# --------------------------------------------------
# Session State
# --------------------------------------------------
if "summary" not in st.session_state:
    st.session_state.summary = ""

if "indexed_file" not in st.session_state:
    st.session_state.indexed_file = ""

if "messages" not in st.session_state:
    st.session_state.messages = []

# --------------------------------------------------
# Main Page
# --------------------------------------------------
st.title("📄 DocuMind AI")
st.subheader("Intelligent Document Assistant")

st.write(
    "Upload PDFs or images to extract text, summarize, and ask questions about your documents."
)

st.divider()

# --------------------------------------------------
# File Upload
# --------------------------------------------------
uploaded_file = st.file_uploader(
    "Upload PDF or Image",
    type=["pdf", "png", "jpg", "jpeg"]
)

# --------------------------------------------------
# Process Document
# --------------------------------------------------
if uploaded_file is not None:

    progress = st.progress(0)

    # Save File
    file_path = os.path.join(
        UPLOAD_DIR,
        uploaded_file.name
    )

    if not os.path.exists(file_path):
        with open(file_path, "wb") as f:
            f.write(uploaded_file.getbuffer())

    progress.progress(15)

    st.success("✅ File uploaded successfully!")

    # -----------------------------
    # File Details
    # -----------------------------
    st.subheader("📁 File Details")

    c1, c2, c3 = st.columns(3)

    c1.metric("Filename", uploaded_file.name)
    c2.metric("Type", uploaded_file.type)
    c3.metric("Size", f"{uploaded_file.size/1024:.2f} KB")

    # -----------------------------
    # OCR
    # -----------------------------
    extension = uploaded_file.name.split(".")[-1].lower()

    if extension == "pdf":
        extracted_text = extract_text_from_pdf(file_path)

    else:
        extracted_text = extract_text_from_image(file_path)

    progress.progress(40)

    # -----------------------------
    # Clean Text
    # -----------------------------
    extracted_text = clean_text(extracted_text)

    progress.progress(55)

    # -----------------------------
    # Store Embeddings (Only Once)
    # -----------------------------
    if st.session_state.indexed_file != uploaded_file.name:

        with st.spinner("Indexing document..."):

            store_document(extracted_text)

        st.session_state.indexed_file = uploaded_file.name
        st.session_state.summary = ""
        st.session_state.messages = []

    progress.progress(75)

    # -----------------------------
    # Save Extracted Text
    # -----------------------------
    text_path = os.path.join(
        EXTRACT_DIR,
        uploaded_file.name + ".txt"
    )

    with open(text_path, "w", encoding="utf-8") as f:
        f.write(extracted_text)

    progress.progress(90)

    # --------------------------------------------------
    # Tabs
    # --------------------------------------------------
    tab1, tab2, tab3, tab4 = st.tabs([
        "📄 Extracted Text",
        "📝 AI Summary",
        "💬 Chat",
        "📌 Information"
    ])

    # ==================================================
    # TAB 1
    # ==================================================
    with tab1:

        st.text_area(
            "Extracted Text",
            extracted_text,
            height=450
        )

        st.download_button(
            "⬇ Download Extracted Text",
            extracted_text,
            file_name="document.txt",
            mime="text/plain"
        )

    # ==================================================
    # TAB 2
    # ==================================================
    with tab2:

        if st.button("📝 Generate AI Summary"):

            with st.spinner("Generating Summary..."):

                st.session_state.summary = generate_summary(extracted_text)

        if st.session_state.summary:

            st.markdown(st.session_state.summary)

            st.download_button(
                "⬇ Download Summary",
                st.session_state.summary,
                file_name="summary.txt",
                mime="text/plain"
            )

    # ==================================================
    # TAB 3
    # ==================================================
    with tab3:

        for message in st.session_state.messages:

            with st.chat_message(message["role"]):
                st.markdown(message["content"])

        question = st.text_input(
            "Ask anything about this document",
            key="question_input"
        )

        if st.button("Ask", key="ask_button"):

            with st.spinner("Searching..."):

                chunks = search_document(question)

                context = "\n\n".join(chunks)

                answer = ask_document(
                    context,
                    question
                )

            st.session_state.messages.append(
                {
                    "role": "user",
                    "content": question
                }
            )

            st.session_state.messages.append(
                {
                    "role": "assistant",
                    "content": answer
                }
            )

            st.rerun()

    # ==================================================
    # TAB 4
    # ==================================================
    with tab4:

        info = extract_information(extracted_text)

        st.json(info)

    # --------------------------------------------------
    # Statistics
    # --------------------------------------------------
    st.divider()

    st.subheader("📊 Document Statistics")

    s1, s2 = st.columns(2)

    s1.metric(
        "Words",
        len(extracted_text.split())
    )

    s2.metric(
        "Characters",
        len(extracted_text)
    )

    progress.progress(100)

# --------------------------------------------------
# Footer
# --------------------------------------------------
st.markdown("---")

st.caption(
    "🚀 DocuMind AI | Built with Streamlit • EasyOCR • OpenCV • Gemini • ChromaDB"
)
