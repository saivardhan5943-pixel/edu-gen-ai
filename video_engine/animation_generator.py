"""
EduGenius AI - Step-by-Step Animation Sequence Generator
Generates animated micro-sequences for algorithms and mathematical derivations.
"""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


class AnimationGenerator:
    """Creates step-by-step frame sequences for algorithm visualizations."""

    @staticmethod
    def generate_step_frames(steps: list[str], base_image: Image.Image, output_dir: Path) -> list[Path]:
        """
        Generate progressive frames highlighting successive steps of an algorithm.
        """
        output_dir.mkdir(parents=True, exist_ok=True)
        frame_paths = []

        try:
            font = ImageFont.truetype("arial.ttf", 22)
        except Exception:
            font = ImageFont.load_default()

        for idx, step in enumerate(steps, 1):
            frame = base_image.copy()
            draw = ImageDraw.Draw(frame)

            # Draw animated progress overlay badge in bottom-right
            badge_box = [frame.width - 320, frame.height - 180, frame.width - 60, frame.height - 130]
            draw.rounded_rectangle(badge_box, radius=10, fill=(99, 102, 241), outline=(129, 140, 248), width=2)
            draw.text((badge_box[0] + 15, badge_box[1] + 12), f"▶ STEP {idx}/{len(steps)}: {step[:20]}", fill=(255, 255, 255), font=font)

            frame_path = output_dir / f"step_frame_{idx:02d}.png"
            frame.save(str(frame_path))
            frame_paths.append(frame_path)

        return frame_paths
