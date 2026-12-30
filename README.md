# AI Resume Review Agent

An AI-powered Streamlit web application that parses resumes, runs structural and grounding checks, compares resumes against an optional job description, and generates an ATS review report with actionable improvement suggestions.

**Live Demo:** [ai-resume-review-agent-fshvwoogdvkc6syyarud.streamlit.app](https://ai-resume-review-agent-fhjhzwsogzn8w3zsryaxud.streamlit.app/)

## Features

- **Multi-Format Resume Upload:** Supports `PDF`, `DOCX`, and `TXT` files (up to 200 MB per file in the Streamlit UI).
- **Optional Job Description Matching:** Paste a target job description to compare your resume against required skills.
- **Configurable Model Settings:** Collapsible **Model configuration** panel in the UI.
- **Transparent Agent Execution Trace:** Displays step-by-step execution logs during analysis:
  - `check_basics`: Checks contact signals (`has_email`, `has_phone`, `has_url`), word count, detected sections, and available lines.
  - `read_section`: Extracts and previews core sections (`header`, `skills`, `projects`, `education`).
  - `submit_report`: Validates report acceptance and flags unsupported/ungrounded claims against the source resume text.
- **Structured Resume Review Report:**
  - Overall ATS score (e.g., `57/100`) and total suggestion count.
  - Executive summary highlighting strengths and gaps.
  - Sub-scores across dimensions such as ATS, Clarity, Impact, and Structure.
  - Prioritized **What You Should Improve** recommendations.
  - Expandable **Suggested Resume Rewrites** section.

## How It Works

1. Open the app and expand **Model configuration** if you need to adjust model settings.
2. Upload your resume (`PDF`, `DOCX`, or `TXT`).
3. *(Optional)* Paste a job description for role-specific alignment.
4. Click **Analyze Resume** to extract text and run the agent pipeline.
5. Review the **AI Agent Execution** trace and the final **Resume Review Report**.

## Local Setup

1. Clone the repository:
   ```bash
   git clone [https://github.com/pritam-singh2001/](https://github.com/pritam-singh2001/)<your-repo-name>.git
   cd <AI-Resume-Review-Agent>
