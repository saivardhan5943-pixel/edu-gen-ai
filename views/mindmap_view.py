"""
EduGenius AI - AI Mind Map and Flowchart Generator View
Generates visual hierarchical concept maps, process flowcharts, and Mermaid diagrams.
"""

import streamlit as st
import plotly.graph_objects as go
from utils.helpers import render_page_header
from ai_engine.content_generator import ContentGenerator


def render_mindmap_view():
    """Render the Mind Map and Concept Graph studio."""
    render_page_header("AI Mind Map & Flowchart Generator", "Automatically generate visual hierarchical trees, concept maps, and algorithm flowcharts.", "🧠")

    user_id = st.session_state.get("user", {}).get("id", 1)
    generator = ContentGenerator()

    col_topic, col_type = st.columns([2, 1])

    with col_topic:
        topic = st.text_input(
            "Topic or System to Map:",
            value="Operating System Memory Architecture",
            placeholder="e.g., Binary Search Tree, Newton's Laws, Python OOP..."
        )

    with col_type:
        map_type = st.selectbox(
            "Visual Diagram Type:",
            ["Hierarchical Mind Map", "Algorithmic Flowchart", "Architecture Relationship Diagram"]
        )

    if st.button("🗺️ Generate Visual Concept Map", type="primary", use_container_width=True):
        with st.spinner("Synthesizing concept graph and hierarchical nodes..."):
            map_data = generator.generate_mind_map_data(user_id=user_id, topic=topic)
            st.session_state.latest_mindmap_data = map_data
            st.session_state.latest_mindmap_topic = topic
            st.success(f"Generated mind map for '{topic}'!")

    if "latest_mindmap_data" in st.session_state:
        map_data = st.session_state.latest_mindmap_data
        root = map_data.get("root", topic)
        branches = map_data.get("branches", [])

        st.write("")
        st.markdown(f"""
        <div class="edu-card">
            <span class="stat-badge">VISUAL HIERARCHY</span>
            <h3 style="margin: 8px 0;">Concept Map: {root}</h3>
        </div>
        """, unsafe_allow_html=True)

        # Build Interactive Plotly Tree Graph
        node_labels = [root]
        parents = [""]
        values = [20]

        for b in branches:
            b_name = b.get("name", "Branch")
            node_labels.append(b_name)
            parents.append(root)
            values.append(10)

            for child in b.get("children", []):
                node_labels.append(child)
                parents.append(b_name)
                values.append(5)

        fig = go.Figure(go.Sunburst(
            labels=node_labels,
            parents=parents,
            values=values,
            branchvalues="total",
            marker=dict(colorscale="Blues", line=dict(color="#0f172a", width=1.5)),
            hovertemplate="<b>%{label}</b><extra></extra>"
        ))

        fig.update_layout(
            margin=dict(t=10, l=10, r=10, b=10),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#f8fafc", size=13),
            height=450
        )

        st.plotly_chart(fig, use_container_width=True)

        # Mermaid Diagram Code & Render
        st.write("---")
        st.markdown("#### 📐 Flowchart & Node Architecture Diagram")

        mermaid_lines = ["graph TD", f"    Root[\"{root}\"]"]
        for idx, b in enumerate(branches, 1):
            b_id = f"B{idx}"
            b_name = b.get("name", "Branch").replace('"', '')
            mermaid_lines.append(f'    Root --> {b_id}["{b_name}"]')
            for c_idx, child in enumerate(b.get("children", []), 1):
                c_id = f"C{idx}_{c_idx}"
                clean_child = child.replace('"', '')
                mermaid_lines.append(f'    {b_id} --> {c_id}["{clean_child}"]')

        mermaid_code = "\n".join(mermaid_lines)
        st.markdown(f"```mermaid\n{mermaid_code}\n```")

        with st.expander("View Raw Mermaid Code (for exporting to Markdown / Notion / Obsidian)", expanded=False):
            st.code(mermaid_code, language="markdown")
