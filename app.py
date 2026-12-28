
import importlib
import os
import traceback

# -------------------------------
# Import required libraries
# -------------------------------

try:
    st = importlib.import_module("streamlit")
except ModuleNotFoundError as error:
    raise ModuleNotFoundError(
        "Streamlit is required. Install using: "
        "pip install -r requirements.txt"
    ) from error

try:
    load_dotenv = importlib.import_module("dotenv").load_dotenv
except ModuleNotFoundError as error:
    raise ModuleNotFoundError(
        "python-dotenv is required. Install project dependencies."
    ) from error

try:
    OpenAI = importlib.import_module("openai").OpenAI
except ModuleNotFoundError as error:
    raise ModuleNotFoundError(
        "openai is required. Install project dependencies."
    ) from error

from agent import run_agent
from parser import extract_text


# -------------------------------
# Load environment variables
# -------------------------------

load_dotenv()

API_KEY = os.getenv("GROQ_API_KEY")
MODEL = os.getenv("MODEL", "openai/gpt-oss-120b")


# -------------------------------
# Streamlit page configuration
# -------------------------------

st.set_page_config(
    page_title="Resume Review Agent",
    page_icon="📄",
    layout="wide"
)

st.title("📄 AI Resume Review Agent")

st.markdown(
    "Upload your resume and get AI-powered feedback, "
    "ATS scoring, keyword analysis and improvement suggestions."
)

st.divider()


# -------------------------------
# API Key validation
# -------------------------------

if not API_KEY:
    st.error(
        "GROQ_API_KEY is missing. Please configure it in your .env file."
    )
    st.stop()

# -------------------------------
# Model information
# -------------------------------

with st.expander("Model configuration"):
    st.write(f"Provider: Groq")
    st.write(f"Model: {MODEL}")


# -------------------------------
# Resume upload
# -------------------------------

upload = st.file_uploader(
    "Upload your resume",
    type=["pdf", "docx", "txt"],
    help="Supported formats: PDF, DOCX and TXT"
)

job = st.text_area(
    "Job description (optional)",
    placeholder="Paste the job description here to compare your resume with the required skills...",
    height=180
)


# -------------------------------
# Analysis function
# -------------------------------

if st.button(
    "🚀 Analyze Resume",
    disabled=upload is None,
    use_container_width=True
):

    logs = []

    try:
        # Extract resume text
        with st.spinner("Extracting resume text..."):
            resume = extract_text(
                upload.name,
                upload.getvalue()
            )

            resume = resume[:12000]

        if len(resume.strip()) < 100:
            st.error(
                "Very little text was found in your resume. "
                "If this is a scanned PDF, OCR may be required."
            )
            st.stop()

        st.success("Resume text extracted successfully.")

        # Initialize Groq client
        client = OpenAI(
            api_key=API_KEY,
            base_url="https://api.groq.com/openai/v1",
            max_retries=2,
            timeout=60.0
        )

        st.divider()
        st.subheader("🤖 AI Agent Execution")

        # Capture execution logs
        with st.status(
            "Resume agent is analyzing...",
            expanded=True
        ) as status:

            def log_step(message):
                logs.append(str(message))
                st.write(str(message))

            # Run the AI agent
            report = run_agent(
                client=client,
                model=MODEL,
                resume=resume,
                job=job,
                max_steps=12,
                on_step=log_step
            )

            status.update(
                label="Resume analysis completed!",
                state="complete",
                expanded=False
            )

        # Validate final report
        if not isinstance(report, dict):
            raise ValueError("Agent returned an invalid report.")

        required_fields = [
            "overall",
            "summary",
            "scores",
            "fixes",
            "rewrites",
            "keywords"
        ]

        missing_fields = [
            field for field in required_fields
            if field not in report
        ]

        if missing_fields:
            raise ValueError(
                f"Report is missing fields: {missing_fields}"
            )

        # -------------------------------
        # Display final report
        # -------------------------------

        st.divider()
        st.header("📊 Resume Review Report")

        col1, col2 = st.columns(2)

        with col1:
            st.metric(
                "Overall ATS Review Score",
                f"{report['overall']}/100"
            )

        with col2:
            st.metric(
                "Total Improvement Suggestions",
                len(report["fixes"])
            )

        st.subheader("📝 Executive Summary")
        st.write(report["summary"])

        # Scores
        st.subheader("📈 Resume Scores")

        for name, value in report["scores"].items():
            st.progress(
                int(value) / 100,
                text=f"{name.title()}: {value}/100"
            )

        # Fixes
        st.subheader("🔧 What You Should Improve")

        for index, fix in enumerate(report["fixes"], start=1):
            st.write(f"**{index}.** {fix}")

        # Keyword analysis
        if job:
            st.subheader("🔍 Job Description Keyword Analysis")

            found = report["keywords"].get("present", [])
            missing = report["keywords"].get("missing", [])

            col1, col2 = st.columns(2)

            with col1:
                st.success("Found Keywords")
                st.write(", ".join(found) if found else "None found")

            with col2:
                st.warning("Missing Keywords")
                st.write(", ".join(missing) if missing else "None missing")

        # Rewrites
        st.subheader("✍️ Suggested Resume Rewrites")

        for index, item in enumerate(
            report["rewrites"],
            start=1
        ):
            with st.expander(f"Suggested Rewrite {index}"):

                st.markdown("**Original:**")
                st.write(item["before"])

                st.markdown("**Improved:**")
                st.write(item["after"])

        st.success("Your resume review is ready!")

    except Exception as error:

        st.error(f"Analysis failed: {error}")

        # Show captured logs
        if logs:
            st.subheader("🔎 Agent Execution Logs")

            for log in logs:
                st.code(log)

        # Show detailed traceback for debugging
        with st.expander("Technical error details"):
            st.code(traceback.format_exc())

        st.info(
            "Please share the execution logs and technical error "
            "details so the problem can be diagnosed."
        )

