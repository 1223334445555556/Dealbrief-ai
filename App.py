import os
import requests
import streamlit as st
from bs4 import BeautifulSoup
from google import genai

# Page Configuration
st.set_page_config(
    page_title="DealBrief AI | Investor Intelligence",
    page_icon="⚡",
    layout="wide",
)

st.title("⚡ DealBrief AI")
st.subheader("Pre-Meeting Intelligence Agent for VCs & Angel Investors")
st.caption("100% Public-Data Research • Human-in-the-Loop Decision Support")


def get_default_api_key() -> str:
    """Safely load API key from Streamlit Secrets or environment variables."""
    try:
        if "GEMINI_API_KEY" in st.secrets:
            return str(st.secrets["GEMINI_API_KEY"]).strip()
    except Exception:
        pass
    return os.getenv("GEMINI_API_KEY", "").strip()


def fetch_website_text(url: str) -> str:
    """Fetch and clean public text from a startup's website."""
    cleaned_url = url.strip()
    if not cleaned_url.startswith(("http://", "https://")):
        cleaned_url = "https://" + cleaned_url

    try:
        headers = {"User-Agent": "Mozilla/5.0 (compatible; DealBriefBot/1.0)"}
        res = requests.get(cleaned_url, headers=headers, timeout=10)
        res.raise_for_status()
        soup = BeautifulSoup(res.text, "html.parser")
        for tag in soup(["script", "style", "noscript", "svg"]):
            tag.decompose()
        text = " ".join(soup.get_text(separator=" ").split())
        return text[:8000] if text else "Website loaded, but no readable text was found."
    except Exception as e:
        return f"Could not fetch website ({e})."


def fetch_github_stats(github_input: str) -> str:
    """Fetch public repository stats using GitHub's free public API."""
    if not github_input or not github_input.strip():
        return "No GitHub profile provided."

    clean_name = github_input.strip().rstrip("/").split("/")[-1]
    if not clean_name:
        return "No valid GitHub username provided."

    try:
        url = f"https://api.github.com/users/{clean_name}/repos?sort=updated&per_page=5"
        headers = {"User-Agent": "DealBriefBot/1.0"}
        res = requests.get(url, headers=headers, timeout=10)
        if res.status_code != 200:
            return f"GitHub profile '{clean_name}' not found or temporarily rate-limited."

        repos = res.json()
        if not isinstance(repos, list) or len(repos) == 0:
            return "No public repositories found."

        summary = []
        for r in repos:
            name = r.get("name", "Unnamed")
            stars = r.get("stargazers_count", 0)
            lang = r.get("language") or "N/A"
            desc = r.get("description") or "No description"
            summary.append(f"- {name}: ⭐ {stars} stars | Language: {lang} | Desc: {desc}")
        return "\n".join(summary)
    except Exception as e:
        return f"Could not fetch GitHub data ({e})."


# Sidebar
with st.sidebar:
    st.header("Configuration")
    default_key = get_default_api_key()
    api_key = st.text_input(
        "Gemini API Key",
        type="password",
        value=default_key,
        help="Loaded automatically if set in Streamlit Secrets.",
    )
    st.markdown("[Get a free API key from Google AI Studio](https://aistudio.google.com/)")
    st.divider()
    st.info(
        "**Safety & Compliance Notice:** This tool analyzes publicly available web "
        "and GitHub data to draft research memos. It does not provide regulated "
        "financial or investment advice. Investors must verify all facts independently."
    )

# Main Input Form
with st.form("deal_form"):
    col1, col2 = st.columns(2)
    with col1:
        startup_name = st.text_input("Startup Name *", placeholder="e.g., Stripe")
        website_url = st.text_input("Public Website URL *", placeholder="e.g., https://stripe.com")
    with col2:
        github_org = st.text_input(
            "Public GitHub Username/Org (Optional)",
            placeholder="e.g., stripe",
        )
        stage = st.selectbox("Funding Stage", ["Pre-Seed", "Seed", "Series A", "Growth"])

    extra_notes = st.text_area(
        "Optional: Paste Public Press Snippet or Pitch Summary",
        placeholder="Paste any public news or pitch deck text you want included...",
    )
    submitted = st.form_submit_button("Generate 1-Page Investor Memo 🚀")

# Execution
if submitted:
    if not api_key.strip():
        st.error("Please enter your Gemini API Key in the sidebar (or add GEMINI_API_KEY in Streamlit Secrets).")
    elif not startup_name.strip() or not website_url.strip():
        st.error("Please enter both the Startup Name and Website URL.")
    else:
        with st.spinner("Scanning public website, GitHub signals, and compiling memo..."):
            web_text = fetch_website_text(website_url)
            gh_text = fetch_github_stats(github_org)

            prompt = f"""
You are an elite Venture Capital Associate preparing a 1-page pre-meeting briefing memo for a General Partner.
Analyze ONLY the public data provided below. Do not invent facts; if something is missing, state "Not publicly disclosed."

Startup Name: {startup_name.strip()}
Stage: {stage}
Website Content: {web_text}
GitHub Public Activity: {gh_text}
Additional Notes: {extra_notes.strip() if extra_notes else "None"}

Output a crisp, executive 1-page memo in Markdown with these exact sections:
1. **Executive Summary** (2-3 sentences: what they build and who pays for it)
2. **Product & Technical Signals** (insights from website + GitHub activity)
3. **Key Strengths & Bull Case** (3 bullet points)
4. **Risks & Blind Spots** (3 bullet points)
5. **5 Sharp Questions to Ask the Founder in the Meeting**
"""

            try:
                client = genai.Client(api_key=api_key.strip())
                                models_to_try = [
                    "gemini-3.5-flash-lite",
                    "gemini-3.1-flash-lite",
                    "gemini-3.6-flash",
                    "gemini-4-hydrogen",
                    "gemini-3.8-flash",
                                ]
                
                response = None
                last_error = None

                for model_name in models_to_try:
                    try:
                        response = client.models.generate_content(
                            model=model_name,
                            contents=prompt,
                        )
                        if response and response.text:
                            break
                    except Exception as model_err:
                        last_error = model_err
                        continue

                if not response or not response.text:
                    raise Exception(f"All models are currently busy. Last error: {last_error}")

                memo = response.text

                st.success("Briefing Memo Ready!")
                st.markdown("---")
                st.markdown(memo)

                safe_name = "".join(
                    c if c.isalnum() else "_" for c in startup_name.lower()
                ).strip("_") or "startup"

                st.download_button(
                    label="⬇️ Download Memo (.md)",
                    data=memo,
                    file_name=f"{safe_name}_memo.md",
                    mime="text/markdown",
                )
            except Exception as e:
                st.error(f"Error generating memo: {e}")
