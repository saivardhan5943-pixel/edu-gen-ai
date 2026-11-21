"""
EduGenius AI - UI Helpers, Theme Management & Visual Styling
Injects responsive, modern styling inspired by premium learning platforms.
Provides full, flawless Light and Dark mode support with high-contrast typography.
"""

import streamlit as st


def apply_custom_theme():
    """Inject premium CSS styling matching modern AI learning management systems."""
    theme = st.session_state.get("theme_mode", "Dark")

    if theme == "Dark":
        bg_color = "#0b0f19"
        sidebar_bg = "#111827"
        sidebar_border = "#1f2937"
        sidebar_text = "#ffffff"
        sidebar_hover = "rgba(56, 189, 248, 0.12)"
        sidebar_active_bg = "rgba(56, 189, 248, 0.2)"
        sidebar_active_border = "#38bdf8"
        sidebar_active_text = "#38bdf8"

        card_bg = "#151e2e"
        card_border = "#243247"
        text_primary = "#f8fafc"
        text_secondary = "#94a3b8"
        accent_color = "#38bdf8"
        accent_gradient = "linear-gradient(135deg, #0284c7 0%, #4f46e5 100%)"

        input_bg = "#1e293b"
        input_border = "#334155"
        input_text = "#f8fafc"
        input_code_text = "#38bdf8"
        placeholder_color = "#94a3b8"
        label_color = "#e2e8f0"

        code_bg = "#0f172a"
        code_text = "#38bdf8"
    else: # Light Mode
        bg_color = "#f8fafc"
        sidebar_bg = "#ffffff"
        sidebar_border = "#e2e8f0"
        sidebar_text = "#000000"  # Pure black letters in the index on the left
        sidebar_hover = "#f1f5f9"
        sidebar_active_bg = "#e0f2fe"
        sidebar_active_border = "#0284c7"
        sidebar_active_text = "#0284c7"

        card_bg = "#ffffff"
        card_border = "#e2e8f0"
        text_primary = "#0f172a"
        text_secondary = "#475569"
        accent_color = "#0284c7"
        accent_gradient = "linear-gradient(135deg, #0284c7 0%, #3b82f6 100%)"

        input_bg = "#ffffff"
        input_border = "#cbd5e1"
        input_text = "#0f172a"
        input_code_text = "#0f172a"
        placeholder_color = "#64748b"
        label_color = "#0f172a"

        code_bg = "#f1f5f9"
        code_text = "#0f172a"

    custom_css = f"""
    <style>
        /* Base page canvas */
        .stApp {{
            background-color: {bg_color};
            color: {text_primary};
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            line-height: 1.6;
        }}

        /* Header bar */
        header[data-testid="stHeader"] {{
            background: transparent !important;
        }}

        /* Sidebar Container */
        section[data-testid="stSidebar"] {{
            background-color: {sidebar_bg} !important;
            border-right: 1.5px solid {sidebar_border} !important;
        }}
        section[data-testid="stSidebar"] * {{
            color: {sidebar_text};
        }}

        /* SIDEBAR NAVIGATION (Index on left) */
        section[data-testid="stSidebar"] div[data-testid="stRadio"] > div {{
            gap: 4px !important;
        }}

        section[data-testid="stSidebar"] div[data-testid="stRadio"] label {{
            background-color: transparent !important;
            border-radius: 8px !important;
            padding: 8px 12px !important;
            margin-bottom: 2px !important;
            cursor: pointer !important;
            border: 1px solid transparent !important;
            transition: all 0.15s ease-in-out !important;
        }}

        section[data-testid="stSidebar"] div[data-testid="stRadio"] label p,
        section[data-testid="stSidebar"] div[data-testid="stRadio"] label span,
        section[data-testid="stSidebar"] div[data-testid="stRadio"] label div {{
            color: {sidebar_text} !important;
            -webkit-text-fill-color: {sidebar_text} !important;
            font-weight: 700 !important;
            font-size: 0.94rem !important;
            letter-spacing: 0.01em !important;
        }}

        section[data-testid="stSidebar"] div[data-testid="stRadio"] label:hover {{
            background-color: {sidebar_hover} !important;
            transform: translateX(2px) !important;
        }}

        section[data-testid="stSidebar"] div[data-testid="stRadio"] label:has(input:checked) {{
            background-color: {sidebar_active_bg} !important;
            border-left: 4px solid {sidebar_active_border} !important;
        }}

        section[data-testid="stSidebar"] div[data-testid="stRadio"] label:has(input:checked) p,
        section[data-testid="stSidebar"] div[data-testid="stRadio"] label:has(input:checked) span {{
            color: {sidebar_active_text} !important;
            -webkit-text-fill-color: {sidebar_active_text} !important;
            font-weight: 800 !important;
        }}

        /* Cards and Containers */
        .edu-card {{
            background-color: {card_bg};
            border: 1px solid {card_border};
            border-radius: 14px;
            padding: 24px;
            margin-bottom: 20px;
            box-shadow: {'0 4px 12px rgba(0, 0, 0, 0.25)' if theme == 'Dark' else '0 4px 12px rgba(0, 0, 0, 0.05)'};
            transition: transform 0.2s ease, box-shadow 0.2s ease;
            overflow-wrap: break-word;
            word-wrap: break-word;
        }}
        .edu-card:hover {{
            box-shadow: {'0 8px 24px rgba(56, 189, 248, 0.15)' if theme == 'Dark' else '0 8px 24px rgba(2, 132, 199, 0.1)'};
            border-color: {accent_color};
        }}

        /* Hero Banner */
        .edu-hero {{
            background: {accent_gradient};
            border-radius: 16px;
            padding: 28px 32px;
            color: #ffffff !important;
            margin-bottom: 25px;
            box-shadow: 0 10px 25px rgba(2, 132, 199, 0.25);
        }}
        .edu-hero * {{
            color: #ffffff !important;
            -webkit-text-fill-color: #ffffff !important;
        }}

        /* Stat Badges */
        .stat-badge {{
            display: inline-block;
            background: {'rgba(56, 189, 248, 0.15)' if theme == 'Dark' else '#e0f2fe'};
            color: {accent_color};
            font-weight: 700;
            padding: 4px 12px;
            border-radius: 20px;
            font-size: 0.85rem;
            border: 1px solid {'rgba(56, 189, 248, 0.3)' if theme == 'Dark' else '#bae6fd'};
        }}

        /* Metric Box */
        .metric-box {{
            background-color: {card_bg};
            border: 1px solid {card_border};
            border-radius: 12px;
            padding: 16px;
            text-align: center;
        }}
        .metric-val {{
            font-size: 1.8rem;
            font-weight: 800;
            color: {accent_color};
        }}
        .metric-lbl {{
            font-size: 0.85rem;
            color: {text_secondary};
            text-transform: uppercase;
            letter-spacing: 0.05em;
            font-weight: 600;
            margin-top: 4px;
        }}

        /* TEXT INPUTS & TEXTAREAS (Solves white-on-white and invisible text) */
        .stTextInput input,
        .stTextArea textarea,
        div[data-testid="stTextInput"] input,
        div[data-testid="stTextArea"] textarea {{
            background-color: {input_bg} !important;
            color: {input_text} !important;
            -webkit-text-fill-color: {input_text} !important;
            border: 1.5px solid {input_border} !important;
            border-radius: 10px !important;
            font-size: 0.95rem !important;
            line-height: 1.5 !important;
            padding: 12px !important;
        }}
        .stTextInput input:focus,
        .stTextArea textarea:focus,
        div[data-testid="stTextInput"] input:focus,
        div[data-testid="stTextArea"] textarea:focus {{
            border-color: {accent_color} !important;
            box-shadow: 0 0 0 2px {'rgba(56, 189, 248, 0.25)' if theme == 'Dark' else 'rgba(2, 132, 199, 0.2)'} !important;
        }}

        /* Code Editor font in textarea */
        div[data-testid="stTextArea"] textarea {{
            font-family: 'Consolas', 'Fira Code', 'Monaco', 'Courier New', monospace !important;
            color: {input_code_text} !important;
            -webkit-text-fill-color: {input_code_text} !important;
        }}

        /* Placeholders */
        .stTextInput input::placeholder,
        .stTextArea textarea::placeholder,
        div[data-testid="stTextInput"] input::placeholder,
        div[data-testid="stTextArea"] textarea::placeholder {{
            color: {placeholder_color} !important;
            -webkit-text-fill-color: {placeholder_color} !important;
            opacity: 1 !important;
        }}

        /* WIDGET LABELS (Ensures 100% visible headings on inputs) */
        label[data-testid="stWidgetLabel"] p,
        label[data-testid="stWidgetLabel"] span {{
            color: {label_color} !important;
            -webkit-text-fill-color: {label_color} !important;
            font-weight: 700 !important;
            font-size: 0.95rem !important;
            margin-bottom: 4px !important;
        }}

        /* SELECTBOXES & DROPDOWNS */
        div[data-baseweb="select"] > div {{
            background-color: {input_bg} !important;
            color: {input_text} !important;
            border: 1.5px solid {input_border} !important;
            border-radius: 10px !important;
        }}
        div[data-baseweb="select"] * {{
            color: {input_text} !important;
            -webkit-text-fill-color: {input_text} !important;
        }}
        ul[data-baseweb="menu"] {{
            background-color: {input_bg} !important;
            border: 1px solid {input_border} !important;
        }}
        li[data-baseweb="menu-item"] {{
            color: {input_text} !important;
        }}

        /* FILE UPLOADER */
        div[data-testid="stFileUploader"] section {{
            background-color: {input_bg} !important;
            border: 2px dashed {accent_color} !important;
            border-radius: 12px !important;
            padding: 16px !important;
        }}
        div[data-testid="stFileUploader"] section * {{
            color: {text_primary} !important;
            -webkit-text-fill-color: {text_primary} !important;
        }}

        /* PRIMARY & SECONDARY BUTTONS */
        .stButton > button {{
            border-radius: 10px !important;
            font-weight: 700 !important;
            font-size: 0.95rem !important;
            padding: 8px 16px !important;
            transition: all 0.2s ease !important;
        }}
        .stButton > button[kind="primary"],
        .stButton > button[data-testid="baseButton-primary"] {{
            background: {accent_gradient} !important;
            color: #ffffff !important;
            border: none !important;
            box-shadow: 0 4px 12px rgba(2, 132, 199, 0.3) !important;
        }}
        .stButton > button[kind="primary"]:hover,
        .stButton > button[data-testid="baseButton-primary"]:hover {{
            box-shadow: 0 6px 18px rgba(2, 132, 199, 0.45) !important;
            transform: translateY(-1px) !important;
        }}
        .stButton > button[kind="secondary"],
        .stButton > button[data-testid="baseButton-secondary"] {{
            background-color: {card_bg} !important;
            color: {text_primary} !important;
            border: 1.5px solid {card_border} !important;
        }}

        /* Code Blocks */
        code, pre, .stCode {{
            background-color: {code_bg} !important;
            color: {code_text} !important;
            border-radius: 8px !important;
            font-family: 'Consolas', 'Fira Code', 'Monaco', monospace !important;
        }}

        /* Status Pills */
        .pill-mastered {{
            background-color: rgba(16, 185, 129, 0.15);
            color: #10b981;
            padding: 4px 12px;
            border-radius: 14px;
            font-size: 0.82rem;
            font-weight: 700;
        }}
        .pill-improving {{
            background-color: rgba(245, 158, 11, 0.15);
            color: #f59e0b;
            padding: 4px 12px;
            border-radius: 14px;
            font-size: 0.82rem;
            font-weight: 700;
        }}
        .pill-weak {{
            background-color: rgba(239, 68, 68, 0.15);
            color: #ef4444;
            padding: 4px 12px;
            border-radius: 14px;
            font-size: 0.82rem;
            font-weight: 700;
        }}

        /* General Typography Cleanliness */
        h1, h2, h3, h4 {{
            color: {text_primary} !important;
            letter-spacing: -0.02em !important;
            font-weight: 800 !important;
        }}
        p, span, li {{
            color: {text_primary};
        }}
    </style>
    """
    st.markdown(custom_css, unsafe_allow_html=True)


def render_page_header(title: str, subtitle: str, icon: str = "🎓"):
    """Render a consistent, attractive page header across all sections."""
    theme = st.session_state.get("theme_mode", "Dark")
    text_color = "#f8fafc" if theme == "Dark" else "#0f172a"
    sub_color = "#94a3b8" if theme == "Dark" else "#475569"
    border_color = "#243247" if theme == "Dark" else "#e2e8f0"

    st.markdown(
        f"""
        <div style="margin-bottom: 24px;">
            <div style="display: flex; align-items: center; gap: 14px;">
                <span style="font-size: 2.3rem;">{icon}</span>
                <div>
                    <h1 style="margin: 0; font-size: 1.85rem; font-weight: 800; letter-spacing: -0.02em; color: {text_color};">{title}</h1>
                    <p style="margin: 4px 0 0 0; color: {sub_color}; font-size: 0.98rem; font-weight: 500;">{subtitle}</p>
                </div>
            </div>
            <hr style="border: 0; height: 1.5px; background: {border_color}; margin: 16px 0 0 0;" />
        </div>
        """,
        unsafe_allow_html=True
    )
