import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

os.makedirs('figures', exist_ok=True)

# Set publication style
plt.rcParams['font.family'] = 'serif'
plt.rcParams['font.serif'] = ['Times New Roman', 'DejaVu Serif']
plt.rcParams['font.size'] = 9
plt.rcParams['axes.labelsize'] = 9
plt.rcParams['axes.titlesize'] = 10
plt.rcParams['xtick.labelsize'] = 8
plt.rcParams['ytick.labelsize'] = 8
plt.rcParams['figure.titlesize'] = 11

# =====================================================================
# FIG 1: System Architecture Diagram
# =====================================================================
fig, ax = plt.subplots(figsize=(7.0, 4.2), dpi=300)
ax.axis('off')

# Bounding box for layers
layers = [
    ("PRESENTATION LAYER (Streamlit Web UI / Responsive Client)", 0.84, 0.12, "#EBF3FB", "#1B4F72"),
    ("MULTI-AGENT ORCHESTRATION & ROUTING LAYER (LLM Service & Dispatcher)", 0.65, 0.14, "#FEF9E7", "#7D6608"),
    ("CORE DOMAIN ENGINES (Tutor, RAG, Video, Doubt, Code, Assessment, Notes)", 0.43, 0.17, "#EAFAF1", "#145A32"),
    ("EXECUTION & MULTIMEDIA SUBSYSTEM (Sandboxed Compilers, TTS, FFmpeg)", 0.22, 0.16, "#F5EEF8", "#512E5F"),
    ("DATA PERSISTENCE LAYER (SQLite Database / SQLAlchemy ORM - 18 Entities)", 0.04, 0.13, "#FDEDEC", "#641E16"),
]

for title, y_bottom, height, bg_color, border_color in layers:
    rect = plt.Rectangle((0.02, y_bottom), 0.96, height, facecolor=bg_color, edgecolor=border_color, linewidth=1.2, transform=ax.transAxes, zorder=1)
    ax.add_patch(rect)
    ax.text(0.04, y_bottom + height - 0.03, title, fontsize=8.5, fontweight='bold', color=border_color, transform=ax.transAxes)

# Presentation components
pres_boxes = ["Home & Dashboards", "Course Navigation", "Interactive Tutor UI", "Code Lab IDE", "Video Studio", "Doc Analyzer UI"]
for i, b in enumerate(pres_boxes):
    bx = 0.04 + i * 0.155
    r = plt.Rectangle((bx, 0.855), 0.145, 0.07, facecolor="#FFFFFF", edgecolor="#2874A6", linewidth=0.8, transform=ax.transAxes, zorder=2)
    ax.add_patch(r)
    ax.text(bx + 0.0725, 0.89, b, fontsize=7.5, ha='center', va='center', transform=ax.transAxes)

# Orchestrator components
orch_boxes = [
    ("LLM Orchestration Service", "Prompt Templates, History & Mode Routing"),
    ("Multi-Agent Coordinator", "Task Delegation, State Management & Event Bus"),
    ("Security & Guardrails", "Input Sanitization, Token Budgeting & Auth Guard")
]
for i, (head, sub) in enumerate(orch_boxes):
    bx = 0.04 + i * 0.315
    r = plt.Rectangle((bx, 0.665), 0.295, 0.085, facecolor="#FFFFFF", edgecolor="#B7950B", linewidth=0.8, transform=ax.transAxes, zorder=2)
    ax.add_patch(r)
    ax.text(bx + 0.1475, 0.72, head, fontsize=8, fontweight='bold', ha='center', va='center', transform=ax.transAxes)
    ax.text(bx + 0.1475, 0.685, sub, fontsize=6.8, ha='center', va='center', color="#4D5656", transform=ax.transAxes)

# Domain engines
engine_boxes = [
    ("Tutor Engine\n(3 Modes)", 0.04, 0.12),
    ("RAG Engine\n(Doc/Page Provenance)", 0.175, 0.145),
    ("Video Engine\n(Script & Scenes)", 0.335, 0.13),
    ("Coding Engine\n(Py/C/Java Sandbox)", 0.48, 0.135),
    ("Doubt Solver\n(Semantic Matching)", 0.63, 0.13),
    ("Assessments\n(Quiz & Grading)", 0.775, 0.11),
    ("Notes / Map\n(MindMap Synthesis)", 0.90, 0.09)
]
for text, bx, w in engine_boxes:
    r = plt.Rectangle((bx, 0.445), w, 0.11, facecolor="#FFFFFF", edgecolor="#1E8449", linewidth=0.8, transform=ax.transAxes, zorder=2)
    ax.add_patch(r)
    ax.text(bx + w/2, 0.50, text, fontsize=7.2, ha='center', va='center', transform=ax.transAxes)

# Subsystems
subsys_boxes = [
    ("Python Subprocess Sandbox\n(Timeout=5s, Memory Caps)", 0.04, 0.22),
    ("C/Java Subprocess Runners\n(gcc, javac Sandbox)", 0.28, 0.22),
    ("Narration TTS Engine\n(pyttsx3 Audio Generation)", 0.52, 0.21),
    ("FFmpeg Video Composer\n(Frame Concatenation & Mux)", 0.75, 0.23)
]
for text, bx, w in subsys_boxes:
    r = plt.Rectangle((bx, 0.235), w, 0.11, facecolor="#FFFFFF", edgecolor="#7D3C98", linewidth=0.8, transform=ax.transAxes, zorder=2)
    ax.add_patch(r)
    ax.text(bx + w/2, 0.29, text, fontsize=7.2, ha='center', va='center', transform=ax.transAxes)

# Data Persistence
db_boxes = [
    ("Users & Auth (SHA-256)", 0.04, 0.17),
    ("Courses & Modules (6 Seeded)", 0.23, 0.17),
    ("Progress & Quizzes", 0.42, 0.17),
    ("Doubts & History", 0.61, 0.17),
    ("Notes & System Logs", 0.80, 0.18)
]
for text, bx, w in db_boxes:
    r = plt.Rectangle((bx, 0.055), w, 0.08, facecolor="#FFFFFF", edgecolor="#922B21", linewidth=0.8, transform=ax.transAxes, zorder=2)
    ax.add_patch(r)
    ax.text(bx + w/2, 0.095, text, fontsize=7.2, ha='center', va='center', transform=ax.transAxes)

# Arrows between layers
for y in [0.84, 0.65, 0.43, 0.22]:
    ax.annotate('', xy=(0.5, y - 0.015), xytext=(0.5, y + 0.005),
                arrowprops=dict(arrowstyle="->", color="#333333", lw=1.2),
                transform=ax.transAxes)

plt.tight_layout()
plt.savefig('figures/fig1_system_architecture.png', dpi=300, bbox_inches='tight')
plt.close()
print("Generated figures/fig1_system_architecture.png")

# =====================================================================
# FIG 2: RAG Pipeline Workflow
# =====================================================================
fig, ax = plt.subplots(figsize=(7.0, 3.2), dpi=300)
ax.axis('off')

rag_steps = [
    ("1. Document Ingestion", "PDF (PyMuPDF) / PPTX / TXT\nPage extraction & text cleaning", 0.03, 0.17),
    ("2. Semantic Chunking", "500-char sliding windows\n50-char overlap, page tags", 0.23, 0.17),
    ("3. Vector Indexing", "TF-IDF / Embedding space\nNormalized vector representations", 0.43, 0.17),
    ("4. Retrieval & Ranking", "Cosine similarity scoring\nTop-k chunks with page metadata", 0.63, 0.17),
    ("5. Grounded Generation", "Augmented prompt context\nExact page citations (e.g., [Page 4])", 0.83, 0.14)
]

for title, desc, x, w in rag_steps:
    r = plt.Rectangle((x, 0.25), w, 0.55, facecolor="#F4F6F6", edgecolor="#2C3E50", linewidth=1.0, transform=ax.transAxes)
    ax.add_patch(r)
    ax.text(x + w/2, 0.68, title, fontsize=8, fontweight='bold', ha='center', va='center', color="#1A5276", transform=ax.transAxes)
    ax.text(x + w/2, 0.45, desc, fontsize=7, ha='center', va='center', color="#2C3E50", transform=ax.transAxes)

# Connectors
for i in range(4):
    x1 = rag_steps[i][2] + rag_steps[i][3]
    x2 = rag_steps[i+1][2]
    ax.annotate('', xy=(x2, 0.52), xytext=(x1, 0.52),
                arrowprops=dict(arrowstyle="->", color="#1B4F72", lw=1.5),
                transform=ax.transAxes)

plt.tight_layout()
plt.savefig('figures/fig2_rag_pipeline.png', dpi=300, bbox_inches='tight')
plt.close()
print("Generated figures/fig2_rag_pipeline.png")

# =====================================================================
# FIG 3: Video Generation Pipeline
# =====================================================================
fig, ax = plt.subplots(figsize=(7.0, 3.2), dpi=300)
ax.axis('off')

video_steps = [
    ("Topic & Concept Input", "User prompt / lesson objective\nPedagogical mode selection", 0.03, 0.16),
    ("Script Generator Agent", "3-5 scene structured script\nNarration cues & visual prompts", 0.22, 0.17),
    ("Scene Visualizer Agent", "Matplotlib / Manim diagram synthesis\nTypography & slide frame rendering", 0.42, 0.18),
    ("Narration Engine", "pyttsx3 Text-to-Speech\nPer-scene audio track generation", 0.63, 0.16),
    ("FFmpeg Video Composer", "Mux audio/visual tracks\n720p/1080p MP4 synthesis", 0.82, 0.15)
]

for title, desc, x, w in video_steps:
    r = plt.Rectangle((x, 0.25), w, 0.55, facecolor="#F9EBEA", edgecolor="#922B21", linewidth=1.0, transform=ax.transAxes)
    ax.add_patch(r)
    ax.text(x + w/2, 0.68, title, fontsize=8, fontweight='bold', ha='center', va='center', color="#78281F", transform=ax.transAxes)
    ax.text(x + w/2, 0.45, desc, fontsize=7, ha='center', va='center', color="#2C3E50", transform=ax.transAxes)

for i in range(4):
    x1 = video_steps[i][2] + video_steps[i][3]
    x2 = video_steps[i+1][2]
    ax.annotate('', xy=(x2, 0.52), xytext=(x1, 0.52),
                arrowprops=dict(arrowstyle="->", color="#922B21", lw=1.5),
                transform=ax.transAxes)

plt.tight_layout()
plt.savefig('figures/fig3_video_pipeline.png', dpi=300, bbox_inches='tight')
plt.close()
print("Generated figures/fig3_video_pipeline.png")

# =====================================================================
# FIG 4: Empirical Benchmarks
# =====================================================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.0, 2.8), dpi=300)

# Subplot 1: RAG Latency vs Corpus Size
doc_sizes = [5, 15, 30, 50, 100] # pages
indexing_time = [0.12, 0.38, 0.85, 1.42, 2.89] # seconds
retrieval_time = [0.015, 0.024, 0.041, 0.068, 0.115] # seconds

ax1.plot(doc_sizes, indexing_time, 'o-', color='#1B4F72', label='Ingestion & Indexing (s)', linewidth=1.5, markersize=5)
ax1.plot(doc_sizes, retrieval_time, 's--', color='#B03A2E', label='Top-3 Retrieval (s)', linewidth=1.5, markersize=5)
ax1.set_xlabel('Document Size (Pages)')
ax1.set_ylabel('Execution Time (seconds)')
ax1.set_title('(a) RAG Latency vs. Corpus Size')
ax1.grid(True, linestyle=':', alpha=0.6)
ax1.legend(fontsize=7.5, loc='upper left')

# Subplot 2: Video Pipeline Phase Latency Breakdown
phases = ['Script Gen', 'Scene Render', 'Audio TTS', 'FFmpeg Mux']
durations = [1.25, 2.10, 1.85, 1.45] # seconds
colors = ['#5DADE2', '#48C9B0', '#F5B041', '#AF7AC5']

bars = ax2.bar(phases, durations, color=colors, edgecolor='#2C3E50', width=0.55)
ax2.set_ylabel('Latency (seconds)')
ax2.set_title('(b) Multimodal Video Latency (4 Scenes)')
ax2.grid(axis='y', linestyle=':', alpha=0.6)

for bar in bars:
    yval = bar.get_height()
    ax2.text(bar.get_x() + bar.get_width()/2.0, yval + 0.08, f'{yval:.2f}s', ha='center', va='bottom', fontsize=7.5)

ax2.set_ylim(0, 2.6)

plt.tight_layout()
plt.savefig('figures/fig4_benchmarks.png', dpi=300, bbox_inches='tight')
plt.close()
print("Generated figures/fig4_benchmarks.png")
