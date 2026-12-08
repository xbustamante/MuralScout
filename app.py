
import re
import streamlit as st
from agent import search_murals, analyze_bid, generate_letter

st.set_page_config(
    page_title="MuralScout AI",
    page_icon="🎨",
    layout="wide"
)

st.title("🎨 MuralScout AI")

st.subheader("More time creating. Less time searching.")

st.write(
    "Discover mural commissions, public art projects "
    "and calls for artists."
)

st.divider()

# Search preferences
with st.form("search_form"):

    col1, col2 = st.columns(2)

    with col1:
        location = st.text_input(
            "Location",
            value="Arizona"
        )

    with col2:
        min_budget = st.number_input(
            "Preferred project budget ($)",
            min_value=0,
            value=2500,
            step=500
        )

    search = st.form_submit_button(
        "🔍 Find mural opportunities",
        type="primary"
    )

# Store results in the current browser session
if "results" not in st.session_state:
    st.session_state.results = ""

# Run the agent when the button is clicked
if search:

    if not location.strip():
        st.warning("Please enter a location.")

    else:
        st.session_state.results = ""

        with st.spinner("Searching for mural opportunities..."):

            try:
                st.session_state.results = search_murals(
                    location,
                    min_budget
                )

            except Exception as e:
                st.error(
                    f"Search failed: {type(e).__name__}"
                )

# Display results
if st.session_state.results:

    st.divider()
    st.header("Search Results")

    st.success("Search completed!")

    # Separate opportunities into individual cards
    sections = re.split(
        r"(?m)(?=^### )",
        st.session_state.results
    )

    for section in sections:

        if section.strip():

            with st.container(border=True):
                st.markdown(section)

    st.download_button(
        label="Download search results",
        data=st.session_state.results,
        file_name="mural_opportunities.md",
        mime="text/markdown"
    )

st.divider()

st.caption(
    "Always verify deadlines, budgets and eligibility "
    "against the original solicitation."
)

# BID ANALYSIS SECTION

st.divider()

st.header("📋 Analyze a Mural Bid")

st.write(
    "Paste a solicitation URL or upload a PDF "
    "to understand the application requirements."
)

bid_url = st.text_input(
    "Official solicitation URL",
    placeholder="https://..."
)

bid_pdf = st.file_uploader(
    "Or upload a bid document",
    type=["pdf"]
)

if "analysis" not in st.session_state:
    st.session_state.analysis = ""

if st.button("Analyze Bid", type="primary"):

    if not bid_url.strip() and bid_pdf is None:

        st.warning("Please enter a URL or upload a PDF.")

    elif bid_pdf is not None and bid_pdf.size > 10_000_000:

        st.warning("Please upload a PDF smaller than 10 MB.")

    else:

        st.session_state.analysis = ""

        with st.spinner("Analyzing bid requirements..."):

            try:

                pdf_bytes = (
                    bid_pdf.getvalue()
                    if bid_pdf is not None
                    else None
                )

                st.session_state.analysis = analyze_bid(
                    url=bid_url,
                    pdf_bytes=pdf_bytes
                )

            except Exception as e:

                st.error(
                    f"Analysis failed: {type(e).__name__}"
                )

if st.session_state.analysis:

    st.success("Bid analysis completed!")

    with st.container(border=True):

        st.markdown(st.session_state.analysis)

    st.download_button(
        "Download Bid Analysis",
        data=st.session_state.analysis,
        file_name="bid_analysis.md",
        mime="text/markdown"
    )


# ==========================================
# LETTER OF INTEREST GENERATOR
# ==========================================

import hashlib

st.divider()

st.header("✍️ Letter of Interest Generator")

st.write(
    "Upload your artist resume and let MuralScout "
    "create a customized letter of interest based "
    "on the mural opportunity you have analyzed."
)

resume = st.file_uploader(
    "Upload Artist Resume",
    type=["pdf", "docx"],
    key="artist_resume"
)

st.caption(
    "Accepted formats: PDF and Word. Maximum size: 10 MB."
)

bid_analysis = st.session_state.get("analysis", "")

resume_bytes = resume.getvalue() if resume else b""

letter_source = (
    hashlib.sha256(resume_bytes).hexdigest(),
    bid_analysis
)

if st.session_state.get("resume_letter_source") != letter_source:
    st.session_state["resume_letter"] = ""
    st.session_state["resume_letter_source"] = letter_source

if "resume_letter" not in st.session_state:
    st.session_state["resume_letter"] = ""

if resume:
    st.success(f"Resume uploaded: {resume.name}")

if bid_analysis:
    st.success("Mural bid analysis available.")
else:
    st.info("Please analyze a mural bid first.")

if st.button(
    "✨ Generate Letter of Interest",
    type="primary",
    key="generate_resume_letter"
):

    if resume is None:
        st.warning("Please upload your artist resume.")

    elif not bid_analysis:
        st.warning("Please analyze a mural bid first.")

    else:
        with st.spinner(
            "Reviewing your resume and writing your letter..."
        ):
            try:
                st.session_state["resume_letter"] = generate_letter(
                    resume_bytes,
                    resume.name,
                    bid_analysis
                )

                st.success("Your customized letter is ready!")

            except Exception as e:
                st.error(f"Unable to generate letter: {e}")

if st.session_state["resume_letter"]:

    st.subheader("Your Customized Letter of Interest")

    st.text_area(
        "Review and edit your letter:",
        key="resume_letter",
        height=500
    )

    st.download_button(
        label="📥 Download Letter of Interest",
        data=st.session_state["resume_letter"],
        file_name="Letter_of_Interest.txt",
        mime="text/plain",
        key="download_resume_letter"
    )
