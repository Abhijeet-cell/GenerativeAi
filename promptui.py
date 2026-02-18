"""
Research Paper Summarizer Tool
An AI-powered research paper analysis tool built with Streamlit.
"""

from datetime import datetime
import html
import time

from dotenv import load_dotenv
from langchain_core.prompts import load_prompt
from langchain_groq import ChatGroq
import streamlit as st

# Load environment variables
load_dotenv()

# ============================================================================
# PAGE CONFIGURATION
# ============================================================================
st.set_page_config(
    page_title="Research Paper Summarizer",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        "About": "AI-Powered Research Paper Summarization Tool",
        "Report a bug": "https://github.com/issues",
    },
)


# ============================================================================
# CUSTOM CSS STYLES
# ============================================================================
def load_custom_css() -> None:
    """Load custom CSS styles using a fixed dark token theme."""
    st.markdown(
        """
    <style>
      :root {
        --background: #0F172A;
        --foreground: #F8FAFC;
        --card: #1E293B;
        --card-foreground: #F8FAFC;
        --popover: #1E293B;
        --popover-foreground: #F8FAFC;
        --primary: #6366F1;
        --primary-foreground: #F8FAFC;
        --secondary: #1E293B;
        --secondary-foreground: #CBD5E1;
        --muted: #1E293B;
        --muted-foreground: #CBD5E1;
        --accent: #8B5CF6;
        --accent-foreground: #F8FAFC;
        --destructive: #EF4444;
        --destructive-foreground: #F8FAFC;
        --border: #334155;
        --input: #334155;
        --ring: #6366F1;
        --chart-1: #6366F1;
        --chart-2: #8B5CF6;
        --chart-3: #6366F1;
        --chart-4: #8B5CF6;
        --chart-5: #6366F1;
        --sidebar: #0F172A;
        --sidebar-foreground: #F8FAFC;
        --sidebar-primary: #6366F1;
        --sidebar-primary-foreground: #F8FAFC;
        --sidebar-accent: #8B5CF6;
        --sidebar-accent-foreground: #F8FAFC;
        --sidebar-border: #334155;
        --sidebar-ring: #6366F1;
        --radius: 0.625rem;

        --shadow-2xs: 2px 2px 4px 0px hsl(255 86% 66% / 0.10);
        --shadow-xs: 2px 2px 4px 0px hsl(255 86% 66% / 0.10);
        --shadow-sm: 2px 2px 4px 0px hsl(255 86% 66% / 0.20), 2px 1px 2px -1px hsl(255 86% 66% / 0.20);
        --shadow: 2px 2px 4px 0px hsl(255 86% 66% / 0.20), 2px 1px 2px -1px hsl(255 86% 66% / 0.20);
        --shadow-md: 2px 2px 4px 0px hsl(255 86% 66% / 0.20), 2px 2px 4px -1px hsl(255 86% 66% / 0.20);
        --shadow-lg: 2px 2px 4px 0px hsl(255 86% 66% / 0.20), 2px 4px 6px -1px hsl(255 86% 66% / 0.20);
        --shadow-xl: 2px 2px 4px 0px hsl(255 86% 66% / 0.20), 2px 8px 10px -1px hsl(255 86% 66% / 0.20);
        --shadow-2xl: 2px 2px 4px 0px hsl(255 86% 66% / 0.50);
      }

      html, body, [class*="stApp"] {
        color: var(--foreground);
        background:
          radial-gradient(circle at 8% 10%, color-mix(in srgb, var(--primary) 18%, transparent), transparent 34%),
          radial-gradient(circle at 85% 20%, color-mix(in srgb, var(--accent) 28%, transparent), transparent 36%),
          linear-gradient(180deg, color-mix(in srgb, var(--background) 92%, black), var(--background));
      }

      .main .block-container {
        padding-top: 1.2rem;
        padding-bottom: 2.2rem;
      }

      .hero-header {
        background:
          radial-gradient(circle at 10% 0%, color-mix(in srgb, var(--primary) 30%, transparent), transparent 35%),
          linear-gradient(135deg, color-mix(in srgb, var(--card) 58%, var(--primary)), color-mix(in srgb, var(--card) 90%, var(--secondary)) 60%);
        border: 1px solid color-mix(in srgb, var(--primary) 34%, var(--border));
        border-radius: var(--radius);
        padding: 1.8rem 1.5rem;
        margin-bottom: 1.1rem;
        box-shadow: var(--shadow-lg);
      }

      .hero-title {
        margin: 0;
        font-size: clamp(1.35rem, 2.8vw, 2rem);
        color: var(--card-foreground);
        letter-spacing: 0.01em;
      }

      .hero-subtitle {
        margin-top: 0.35rem;
        margin-bottom: 0;
        color: var(--muted-foreground);
        font-size: 0.97rem;
      }

      .quick-badges {
        margin-top: 0.8rem;
        display: flex;
        gap: 0.45rem;
        flex-wrap: wrap;
      }

      .badge {
        font-size: 0.78rem;
        border-radius: 999px;
        padding: 0.25rem 0.6rem;
        border: 1px solid color-mix(in srgb, var(--border) 85%, transparent);
        background: color-mix(in srgb, var(--card) 88%, transparent);
        color: var(--foreground);
      }

      .glass-card {
        background: color-mix(in srgb, var(--card) 92%, transparent);
        border: 1px solid var(--border);
        border-radius: var(--radius);
        box-shadow: var(--shadow-md);
        padding: 1rem;
      }

      .workspace-card {
        margin: 1.1rem 0 1.5rem;
      }

      .workspace-grid {
        display: grid;
        gap: 0.7rem;
        grid-template-columns: repeat(3, minmax(0, 1fr));
        margin: 0.9rem 0 1rem;
      }

      .workspace-tile {
        background: color-mix(in srgb, var(--card) 96%, transparent);
        border: 1px solid var(--border);
        border-radius: var(--radius);
        padding: 0.8rem;
      }

      .workspace-label {
        color: var(--muted-foreground);
        font-size: 0.73rem;
        text-transform: uppercase;
        letter-spacing: 0.05em;
      }

      .workspace-value {
        margin-top: 0.25rem;
        color: var(--foreground);
        font-weight: 700;
        font-size: 0.96rem;
      }

      .result-title {
        margin: 0;
        color: var(--card-foreground);
        font-size: 1.05rem;
        font-weight: 700;
      }

      .result-body {
        margin-top: 0.85rem;
        border-radius: var(--radius);
        border: 1px solid var(--border);
        background: color-mix(in srgb, var(--card) 96%, transparent);
        padding: 1.1rem;
        line-height: 1.68;
        color: var(--card-foreground);
      }

      .stat-chip {
        background: color-mix(in srgb, var(--secondary) 90%, transparent);
        border: 1px solid var(--border);
        border-radius: var(--radius);
        padding: 0.85rem 0.65rem;
        text-align: center;
        box-shadow: var(--shadow-sm);
      }

      .stat-label {
        font-size: 0.74rem;
        color: var(--muted-foreground);
        text-transform: uppercase;
        letter-spacing: 0.05em;
      }

      .stat-value {
        margin-top: 0.2rem;
        color: var(--foreground);
        font-size: 1rem;
        font-weight: 700;
      }

      .history-item {
        background: color-mix(in srgb, var(--card) 96%, transparent);
        border: 1px solid var(--border);
        border-left: 4px solid var(--primary);
        border-radius: 0.55rem;
        margin: 0.45rem 0;
        padding: 0.7rem;
      }

      .history-item strong { color: var(--foreground); }
      .history-item small { color: var(--muted-foreground); }

      section[data-testid="stSidebar"] {
        background: var(--sidebar);
        border-right: 1px solid var(--sidebar-border);
      }

      section[data-testid="stSidebar"] * { color: var(--sidebar-foreground); }

      [data-testid="stSidebar"] [data-testid="stExpander"] {
        background: var(--card);
        border: 1px solid var(--border);
        border-radius: var(--radius);
        margin: 0.6rem 0 0.9rem;
      }

      [data-testid="stSidebar"] [data-testid="stExpander"] details,
      [data-testid="stSidebar"] .streamlit-expanderHeader {
        background: var(--card);
        color: var(--foreground);
      }

      [data-testid="stSidebar"] button[kind="header"],
      [data-testid="stSidebarCollapseButton"] button {
        background: var(--card);
        color: var(--foreground);
        border: 1px solid var(--border);
        border-radius: 8px;
      }

      .stButton > button,
      .stDownloadButton > button {
        border-radius: calc(var(--radius) - 1px);
        border: 1px solid color-mix(in srgb, var(--primary) 45%, var(--border));
        background: linear-gradient(135deg, #6366F1, #8B5CF6);
        color: var(--primary-foreground);
        box-shadow: var(--shadow-md);
        font-weight: 700;
        transition: 0.18s ease all;
      }

      .stButton > button:hover,
      .stDownloadButton > button:hover {
        transform: translateY(-1px);
        filter: brightness(1.07);
      }

      .stTextInput > div > div > input,
      .stSelectbox > div > div,
      .stTextArea textarea {
        border-radius: calc(var(--radius) - 1px);
        border-color: var(--input);
        background: var(--card);
        color: var(--foreground);
      }

      .action-section {
        margin: 0.8rem 0 1.8rem;
      }

      .download-section {
        margin-top: 1rem;
        margin-bottom: 60px;
      }

      .stProgress > div > div > div > div {
        background: linear-gradient(90deg, var(--chart-2), var(--primary), var(--chart-3));
      }

      .footer {
        margin-top: 40px;
        text-align: center;
        color: var(--muted-foreground);
        font-size: 0.86rem;
      }

      @media (max-width: 900px) {
        .hero-header { padding: 1.2rem 1rem; }
        .workspace-grid { grid-template-columns: 1fr; }
      }
    </style>
    """,
        unsafe_allow_html=True,
    )


# ============================================================================
# SESSION STATE INITIALIZATION
# ============================================================================
def init_session_state() -> None:
    """Initialize session state variables."""
    if "history" not in st.session_state:
        st.session_state.history = []
    if "current_result" not in st.session_state:
        st.session_state.current_result = None
    if "total_summaries" not in st.session_state:
        st.session_state.total_summaries = 0
    if "model_config" not in st.session_state:
        st.session_state.model_config = {
            "model": "llama-3.1-8b-instant",
            "temperature": 0.7,
        }


# ============================================================================
# MODEL CONFIGURATION
# ============================================================================
def get_available_models() -> list[str]:
    """Return available Groq models."""
    return [
        "llama-3.1-8b-instant",
        "llama-3.3-70b-versatile",
        "llama-3.1-70b-versatile",
        "mixtral-8x7b-32768",
        "gemma2-9b-it",
    ]


def create_model(model_name: str, temperature: float) -> ChatGroq:
    """Create and return a ChatGroq model instance."""
    return ChatGroq(model=model_name, temperature=temperature)


# ============================================================================
# UI COMPONENTS
# ============================================================================
def render_hero_section() -> None:
    """Render the hero/header section."""
    st.markdown(
        """
    <div class="hero-header">
      <h1 class="hero-title">📚 Research Paper Summarizer</h1>
      <p class="hero-subtitle">AI-powered analysis with structured controls, fast model tuning, and export-ready results.</p>
      <div class="quick-badges">
        <span class="badge">⚡ Fast Inference</span>
        <span class="badge">🧠 Deep Explanations</span>
        <span class="badge">📝 Markdown Export</span>
      </div>
    </div>
    """,
        unsafe_allow_html=True,
    )


def render_sidebar() -> tuple[str, str, str, str]:
    """Render the sidebar configuration panel."""
    with st.sidebar:
        st.markdown("## ⚙️ Configuration")

        st.markdown("### 📄 Paper")
        paper_options = [
            "Attention Is All You Need",
            "BERT: Pre-training of Deep Bidirectional Transformers",
            "GPT-3: Language Models are Few-Shot Learners",
            "Diffusion Models Beat GANs on Image Synthesis",
        ]

        paper_type = st.radio(
            "Source",
            ["Predefined List", "Custom Paper"],
            horizontal=True,
            label_visibility="collapsed",
        )

        if paper_type == "Predefined List":
            paper_input = st.selectbox(
                "Select Research Paper",
                paper_options,
                label_visibility="collapsed",
            )
        else:
            paper_input = st.text_input(
                "Enter Paper Title",
                placeholder="Enter the research paper title...",
                label_visibility="collapsed",
            )

        st.markdown("### 🎨 Explanation Style")
        style_options = {
            "🎓 Beginner-Friendly": "Beginner-Friendly",
            "🔬 Technical": "Technical",
            "💻 Code-Oriented": "Code-Oriented",
            "📐 Mathematical": "Mathematical",
        }

        style_display = st.selectbox(
            "Style",
            list(style_options.keys()),
            label_visibility="collapsed",
        )
        style_input = style_options[style_display]

        st.markdown("### 📏 Explanation Length")
        length_options = {
            "🩳 Short (1-2 paragraphs)": "Short (1-2 paragraphs)",
            "📚 Medium (3-5 paragraphs)": "Medium (3-5 paragraphs)",
            "🧾 Long (detailed explanation)": "Long (detailed explanation)",
        }

        length_display = st.selectbox(
            "Length",
            list(length_options.keys()),
            index=1,
            label_visibility="collapsed",
        )
        length_input = length_options[length_display]

        with st.expander("🤖 Model Settings", expanded=False):
            model_name = st.selectbox("Select Model", get_available_models(), index=0)
            temperature = st.slider(
                "Temperature",
                min_value=0.0,
                max_value=2.0,
                value=0.7,
                step=0.1,
                help="Higher values make output more creative, lower values more deterministic.",
            )

            st.session_state.model_config = {
                "model": model_name,
                "temperature": temperature,
            }

        if st.session_state.history:
            with st.expander("🕘 History", expanded=False):
                for item in reversed(st.session_state.history[-5:]):
                    title = html.escape(item["paper"])
                    title = f"{title[:36]}..." if len(title) > 36 else title
                    style = html.escape(item["style"])
                    ts = html.escape(item["timestamp"])
                    st.markdown(
                        f"""
                        <div class="history-item">
                          <strong>{title}</strong><br>
                          <small>{style} · {ts}</small>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

                if st.button("🗑️ Clear History", key="clear_history"):
                    st.session_state.history = []
                    st.rerun()

        st.markdown("### 📊 Session Stats")
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Summaries", st.session_state.total_summaries)
        with col2:
            st.metric("History", len(st.session_state.history))

        return paper_input, style_input, length_input, paper_type


def render_action_button() -> bool:
    """Render the main action button."""
    st.markdown('<div class="action-section">', unsafe_allow_html=True)
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        clicked = st.button("🚀 Generate Summary", use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)
    return clicked


def render_workspace_snapshot(paper: str, style: str, length: str, paper_type: str) -> None:
    """Render a compact snapshot of current generation settings."""
    source_label = "📚 Predefined" if paper_type == "Predefined List" else "✍️ Custom"
    safe_paper = html.escape(paper if paper else "No paper selected")
    safe_style = html.escape(style)
    safe_length = html.escape(length)
    st.markdown(
        f"""
      <div class="glass-card workspace-card">
        <h3 class="result-title">🧭 Current Workspace</h3>
        <div class="workspace-grid">
          <div class="workspace-tile">
            <div class="workspace-label">Source</div>
            <div class="workspace-value">{source_label}</div>
          </div>
          <div class="workspace-tile">
            <div class="workspace-label">Style</div>
            <div class="workspace-value">{safe_style}</div>
          </div>
          <div class="workspace-tile">
            <div class="workspace-label">Length</div>
            <div class="workspace-value">{safe_length}</div>
          </div>
        </div>
        <div class="workspace-label">Paper</div>
        <div class="workspace-value">{safe_paper}</div>
      </div>
      """,
        unsafe_allow_html=True,
    )


def render_loading_animation() -> tuple[st.delta_generator.DeltaGenerator, st.delta_generator.DeltaGenerator]:
    """Render loading animation with progress."""
    progress_bar = st.progress(0)
    status_text = st.empty()

    steps = [
        (25, "📄 Loading paper context..."),
        (50, "🧠 Analyzing content..."),
        (75, "✍️ Generating summary..."),
        (100, "✨ Finalizing results..."),
    ]

    for progress, text in steps:
        progress_bar.progress(progress)
        status_text.markdown(f"<div class='glass-card'><strong>{text}</strong></div>", unsafe_allow_html=True)
        time.sleep(0.25)

    return progress_bar, status_text


def render_stat_chip(label: str, value: str) -> None:
    """Render a compact stat block."""
    st.markdown(
        f"""
        <div class="stat-chip">
          <div class="stat-label">{html.escape(label)}</div>
          <div class="stat-value">{html.escape(value)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_results(result: str, processing_time: float) -> None:
    """Render the results section."""
    st.markdown("---")
    st.toast("Summary generated successfully", icon="✅")

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        render_stat_chip("⏱️ Latency", f"{processing_time:.2f}s")
    with col2:
        render_stat_chip("📝 Word Count", f"{len(result.split())}")
    with col3:
        model_label = st.session_state.model_config["model"].split("-")[0].upper()
        render_stat_chip("🤖 Model Family", model_label)
    with col4:
        render_stat_chip("🌡️ Temperature", str(st.session_state.model_config["temperature"]))

    tab1, tab2, tab3 = st.tabs(["📋 Styled Summary", "🧾 Raw Text", "🧠 Metadata"])
    with tab1:
        safe_result = html.escape(result).replace("\n", "<br>")
        st.markdown(
            f"""
          <div class="glass-card" style="margin-top: 0.6rem;">
            <h3 class="result-title">📋 Summary Output</h3>
            <div class="result-body">{safe_result}</div>
          </div>
          """,
            unsafe_allow_html=True,
        )
    with tab2:
        st.code(result, language="markdown")
    with tab3:
        st.json(
            {
                "timestamp": datetime.now().isoformat(timespec="seconds"),
                "model": st.session_state.model_config["model"],
                "temperature": st.session_state.model_config["temperature"],
                "word_count": len(result.split()),
                "history_items": len(st.session_state.history),
            }
        )

    st.markdown('<div class="download-section">', unsafe_allow_html=True)
    col1, col2 = st.columns(2)
    with col1:
        st.download_button(
            label="📥 Download Markdown",
            data=result,
            file_name=f"summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md",
            mime="text/markdown",
            use_container_width=True,
        )
    with col2:
        st.download_button(
            label="📄 Download Text",
            data=result,
            file_name=f"summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
            mime="text/plain",
            use_container_width=True,
        )
    st.markdown("</div>", unsafe_allow_html=True)


def render_error_message(error: Exception) -> None:
    """Render error message with retry tips."""
    st.markdown("---")
    st.error(f"❌ An error occurred: {error}")
    st.markdown(
        """
    **Troubleshooting Tips:**
    - Check your internet connection.
    - Verify your API key is valid.
    - Try a different model.
    - Reduce the temperature setting.
    """
    )


def render_footer() -> None:
    """Render the footer."""
    st.markdown(
        """
    <div class="footer">
      ✨ Powered by <strong>LangChain</strong> + <strong>Groq</strong> · Built with Streamlit
    </div>
    """,
        unsafe_allow_html=True,
    )


# ============================================================================
# MAIN APPLICATION
# ============================================================================
def main() -> None:
    """Main application function."""
    init_session_state()
    load_custom_css()

    render_hero_section()

    paper_input, style_input, length_input, paper_type = render_sidebar()

    if paper_type == "Custom Paper" and not paper_input.strip():
        st.warning("⚠️ Please enter a paper title to continue.")
        st.stop()

    render_workspace_snapshot(paper_input, style_input, length_input, paper_type)
    generate_clicked = render_action_button()

    if generate_clicked:
        progress_bar = None
        status_text = None
        try:
            progress_bar, status_text = render_loading_animation()

            model = create_model(
                st.session_state.model_config["model"],
                st.session_state.model_config["temperature"],
            )

            template = load_prompt("template.json")
            prompt = template.invoke(
                {
                    "paper_input": paper_input,
                    "style_input": style_input,
                    "length_input": length_input,
                }
            )

            start_time = time.time()
            result = model.invoke(prompt)
            processing_time = time.time() - start_time

            progress_bar.empty()
            status_text.empty()

            st.session_state.current_result = result.content
            st.session_state.total_summaries += 1
            st.session_state.history.append(
                {
                    "paper": paper_input,
                    "style": style_input,
                    "length": length_input,
                    "result": result.content,
                    "timestamp": datetime.now().strftime("%H:%M:%S"),
                    "model": st.session_state.model_config["model"],
                }
            )

            render_results(result.content, processing_time)

        except Exception as err:  # pragma: no cover - runtime UI behavior
            if progress_bar is not None:
                progress_bar.empty()
            if status_text is not None:
                status_text.empty()
            render_error_message(err)

    elif st.session_state.current_result:
        render_results(st.session_state.current_result, 0.0)

    render_footer()


# ============================================================================
# ENTRY POINT
# ============================================================================
if __name__ == "__main__":
    main()
