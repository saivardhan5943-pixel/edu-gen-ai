"""
EduGenius AI - Scene Visual Generation Engine
Renders high-definition educational slide frames and diagrams using Pillow and Matplotlib.
"""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import io

from config.settings import VIDEO_WIDTH, VIDEO_HEIGHT


class SceneGenerator:
    """Renders visual frames for educational video scenes."""

    def __init__(self, width: int = VIDEO_WIDTH, height: int = VIDEO_HEIGHT):
        self.width = width
        self.height = height

    def render_scene_frame(self, scene_data: dict, topic: str, output_path: Path) -> Path:
        """
        Create a 1280x720 educational slide frame combining branding,
        structured cards, typography, and dynamic Matplotlib educational diagrams.
        """
        # 1. Base Canvas with Deep Slate/Navy Background
        img = Image.new("RGB", (self.width, self.height), color=(15, 23, 42)) # #0f172a
        draw = ImageDraw.Draw(img)

        # 2. Subtle Gradient/Header Bar
        header_color = (30, 41, 59)
        draw.rectangle([0, 0, self.width, 90], fill=header_color)

        # Draw Accent Line (Cyan / Indigo gradient effect)
        accent_color = (56, 189, 248) # Sky blue
        draw.rectangle([0, 86, self.width, 90], fill=accent_color)

        # Header Branding
        try:
            font_brand = ImageFont.truetype("arial.ttf", 26)
            font_title = ImageFont.truetype("arial.ttf", 36)
            font_card_title = ImageFont.truetype("arial.ttf", 28)
            font_bullet = ImageFont.truetype("arial.ttf", 22)
            font_subtitle = ImageFont.truetype("arial.ttf", 20)
        except Exception:
            font_brand = ImageFont.load_default()
            font_title = ImageFont.load_default()
            font_card_title = ImageFont.load_default()
            font_bullet = ImageFont.load_default()
            font_subtitle = ImageFont.load_default()

        # Branding text
        draw.text((40, 28), "✨ EduGenius AI Video Lab", fill=(148, 163, 184), font=font_brand)
        scene_num = scene_data.get("scene_number", 1)
        draw.text((self.width - 240, 28), f"SCENE 0{scene_num} / 04", fill=(56, 189, 248), font=font_brand)

        # Scene Title
        title_text = scene_data.get("title", topic)
        draw.text((50, 115), title_text, fill=(248, 250, 252), font=font_title)

        # 3. Left Card: Key Concepts & Bullet Points
        card_x1, card_y1, card_x2, card_y2 = 50, 180, 680, 580
        draw.rounded_rectangle([card_x1, card_y1, card_x2, card_y2], radius=16, fill=(30, 41, 59), outline=(71, 85, 105), width=2)

        draw.text((card_x1 + 30, card_y1 + 25), "Core Architectural Principles", fill=(56, 189, 248), font=font_card_title)

        bullets = scene_data.get("bullet_points", [
            f"Key foundations of {topic}",
            "Step-by-step systemic interaction",
            "Guaranteed invariants and outcomes"
        ])

        y_offset = card_y1 + 80
        for b in bullets[:4]:
            draw.ellipse([card_x1 + 30, y_offset + 6, card_x1 + 42, y_offset + 18], fill=(99, 102, 241)) # Indigo dot
            # Simple text wrap
            words = b.split()
            line = ""
            for w in words:
                if len(line + " " + w) < 42:
                    line += " " + w if line else w
                else:
                    draw.text((card_x1 + 55, y_offset), line, fill=(226, 232, 240), font=font_bullet)
                    y_offset += 32
                    line = w
            if line:
                draw.text((card_x1 + 55, y_offset), line, fill=(226, 232, 240), font=font_bullet)
                y_offset += 48

        # 4. Right Side: Dynamic Educational Matplotlib Diagram
        diag_x1, diag_y1, diag_x2, diag_y2 = 720, 180, self.width - 50, 580
        draw.rounded_rectangle([diag_x1, diag_y1, diag_x2, diag_y2], radius=16, fill=(15, 23, 42), outline=(71, 85, 105), width=2)

        diagram_img = self._generate_topic_diagram(topic, scene_data.get("visual_type", "diagram"), 500, 390)
        img.paste(diagram_img, (diag_x1 + 5, diag_y1 + 5))

        # 5. Bottom Subtitle Ribbon
        sub_y1 = self.height - 110
        draw.rectangle([0, sub_y1, self.width, self.height], fill=(15, 23, 42, 220))
        draw.rectangle([0, sub_y1, self.width, sub_y1 + 2], fill=(51, 65, 85))

        narration = scene_data.get("narration", "")
        # Center wrap narration text for subtitle
        sub_line = narration[:110] + ("..." if len(narration) > 110 else "")
        draw.text((70, sub_y1 + 25), f"🎙️ {sub_line}", fill=(241, 245, 249), font=font_subtitle)

        # Save image
        output_path.parent.mkdir(parents=True, exist_ok=True)
        img.save(str(output_path), quality=95)
        return output_path

    def _generate_topic_diagram(self, topic: str, visual_type: str, width_px: int, height_px: int) -> Image.Image:
        """Dynamically render an educational visualization chart tailored to the topic."""
        dpi = 100
        fig, ax = plt.subplots(figsize=(width_px / dpi, height_px / dpi), dpi=dpi)
        fig.patch.set_facecolor("#0f172a")
        ax.set_facecolor("#1e293b")

        t_lower = topic.lower()

        if "tree" in t_lower or "search" in t_lower or "bst" in t_lower:
            # Render a Binary Tree diagram
            nodes = [(0, 0, "50 (Root)"), (-1.5, -1, "30 (L)"), (1.5, -1, "70 (R)"),
                     (-2.2, -2, "20"), (-0.8, -2, "40"), (0.8, -2, "60"), (2.2, -2, "80")]
            edges = [(0, 1), (0, 2), (1, 3), (1, 4), (2, 5), (2, 6)]

            for u, v in edges:
                x1, y1, _ = nodes[u]
                x2, y2, _ = nodes[v]
                ax.plot([x1, x2], [y1, y2], color="#38bdf8", lw=2.5, zorder=1)

            for x, y, label in nodes:
                circle = plt.Circle((x, y), 0.35, color="#6366f1", zorder=2)
                ax.add_patch(circle)
                ax.text(x, y, label, color="white", ha="center", va="center", fontsize=8, weight="bold", zorder=3)

            ax.set_xlim(-3, 3)
            ax.set_ylim(-2.6, 0.6)
            ax.axis("off")
            ax.set_title("Binary Search Tree Structure", color="#f8fafc", fontsize=11, pad=10)

        elif "memory" in t_lower or "scheduling" in t_lower or "os" in t_lower:
            # Memory allocation block map
            blocks = ["OS Kernel (1GB)", "Code Segment", "Stack (Frames)", "Unallocated", "Heap (Dynamic)"]
            sizes = [20, 15, 25, 15, 25]
            colors = ["#ef4444", "#3b82f6", "#10b981", "#64748b", "#8b5cf6"]
            ax.barh(blocks, sizes, color=colors, edgecolor="#f8fafc", height=0.6)
            ax.set_xlabel("Virtual Address Space %", color="#94a3b8", fontsize=9)
            ax.tick_params(colors="#e2e8f0", labelsize=8)
            ax.set_title("Memory Paging & Segment Layout", color="#f8fafc", fontsize=11)
            for spine in ax.spines.values():
                spine.set_color("#475569")

        elif "newton" in t_lower or "physics" in t_lower or "motion" in t_lower:
            # Force vectors diagram
            import numpy as np
            x = np.linspace(0, 10, 100)
            y = 0.5 * 9.8 * (x / 10)**2
            ax.plot(x, y, color="#f59e0b", lw=3, label="Trajectory y = 1/2 gt²")
            ax.arrow(5, 2.5, 2, 0, head_width=0.4, head_length=0.4, fc="#38bdf8", ec="#38bdf8")
            ax.text(6.5, 3.2, "F_net = m·a", color="#38bdf8", fontsize=10, weight="bold")
            ax.tick_params(colors="#94a3b8", labelsize=8)
            ax.set_title("Classical Force & Kinematics", color="#f8fafc", fontsize=11)
            ax.legend(facecolor="#1e293b", edgecolor="#475569", labelcolor="#e2e8f0", fontsize=8)
            for spine in ax.spines.values():
                spine.set_color("#475569")

        else:
            # Algorithmic Complexity / Scaling Curve
            import numpy as np
            n = np.linspace(1, 10, 80)
            ax.plot(n, np.log2(n), color="#10b981", lw=2.5, label="O(log n) - Binary Search")
            ax.plot(n, n, color="#38bdf8", lw=2.5, label="O(n) - Linear Scan")
            ax.plot(n, n * np.log2(n), color="#f59e0b", lw=2.5, label="O(n log n) - Merge Sort")
            ax.set_title("Computational Growth Bounds", color="#f8fafc", fontsize=11)
            ax.tick_params(colors="#94a3b8", labelsize=8)
            ax.legend(facecolor="#1e293b", edgecolor="#475569", labelcolor="#e2e8f0", fontsize=8)
            for spine in ax.spines.values():
                spine.set_color("#475569")

        plt.tight_layout()
        buf = io.BytesIO()
        plt.savefig(buf, format="png", bbox_inches="tight", facecolor=fig.get_facecolor(), dpi=dpi)
        plt.close(fig)
        buf.seek(0)
        return Image.open(buf).convert("RGB")
