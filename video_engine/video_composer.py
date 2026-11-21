"""
EduGenius AI - Video Composition Engine
Assembles graphical scenes, audio narrations, and subtitle tracks into
standard MP4 video files using the bundled FFmpeg binary.
"""

import subprocess
import json
import uuid
from pathlib import Path
import imageio_ffmpeg

from config.settings import GENERATED_VIDEOS_DIR, VIDEO_FPS
from database.database import get_db
from database.models import GeneratedVideo
from video_engine.script_generator import ScriptGenerator
from video_engine.scene_generator import SceneGenerator
from video_engine.narration import NarrationEngine


class VideoComposer:
    """End-to-end educational video generation and rendering pipeline."""

    def __init__(self):
        self.ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
        self.script_gen = ScriptGenerator()
        self.scene_gen = SceneGenerator()

    def generate_full_video(
        self,
        user_id: int,
        topic: str,
        duration_type: str = "2min",
        difficulty: str = "Beginner",
        language: str = "en",
        style: str = "animated_explainer",
        progress_callback=None
    ) -> dict:
        """
        Execute the full 9-step video creation pipeline:
        Topic -> LLM Script -> Scene Breakdown -> Slide Visuals -> Audio TTS -> FFmpeg Assembly -> MP4.
        """
        job_id = f"video_{uuid.uuid4().hex[:8]}"
        work_dir = GENERATED_VIDEOS_DIR / job_id
        work_dir.mkdir(parents=True, exist_ok=True)

        if progress_callback:
            progress_callback(10, "Analyzing topic and designing educational pedagogy...")

        # Step 1-3: Generate Script & Breakdown into Scenes
        script_data = self.script_gen.generate_script(
            topic=topic,
            duration_type=duration_type,
            difficulty=difficulty,
            language=language,
            style=style
        )
        scenes = script_data["scenes"]

        if progress_callback:
            progress_callback(25, f"Synthesized script with {len(scenes)} visual scenes...")

        # Step 4-6: Generate Visuals & Audio Narration per scene
        scene_snippets = []
        srt_entries = []
        current_time_sec = 0.0

        for idx, sc in enumerate(scenes, 1):
            if progress_callback:
                progress_callback(30 + int(35 * (idx / len(scenes))), f"Rendering visual slide and audio for Scene {idx}...")

            # 1. Render Visual Slide
            frame_path = work_dir / f"scene_{idx:02d}.png"
            self.scene_gen.render_scene_frame(sc, topic, frame_path)

            # 2. Synthesize Narration Audio
            audio_out = work_dir / f"audio_{idx:02d}"
            audio_res = NarrationEngine.generate_narration(
                text=sc["narration"],
                language=language,
                output_path=audio_out
            )
            audio_path = audio_res["audio_path"]
            duration = audio_res["duration_seconds"]

            # 3. Add to SRT Subtitle
            start_srt = self._format_srt_timestamp(current_time_sec)
            end_srt = self._format_srt_timestamp(current_time_sec + duration)
            srt_entries.append(f"{idx}\n{start_srt} --> {end_srt}\n{sc['narration']}\n")
            current_time_sec += duration

            # 4. Render Scene Snippet MP4 using FFmpeg
            snippet_path = work_dir / f"snippet_{idx:02d}.mp4"
            cmd_snippet = [
                self.ffmpeg_exe,
                "-y",
                "-loop", "1",
                "-i", str(frame_path),
                "-i", str(audio_path),
                "-c:v", "libx264",
                "-tune", "stillimage",
                "-c:a", "aac",
                "-b:a", "192k",
                "-pix_fmt", "yuv420p",
                "-shortest",
                "-r", str(VIDEO_FPS),
                str(snippet_path)
            ]

            res = subprocess.run(cmd_snippet, capture_output=True, text=True)
            if snippet_path.exists() and snippet_path.stat().st_size > 500:
                scene_snippets.append(snippet_path)

        if progress_callback:
            progress_callback(80, "Stitching educational scenes and generating subtitle tracks...")

        # Save Subtitles (.srt)
        srt_file = work_dir / "subtitles.srt"
        with open(srt_file, "w", encoding="utf-8") as f:
            f.write("\n".join(srt_entries))

        # Step 7-8: Concatenate snippets into master MP4
        concat_txt = work_dir / "concat_list.txt"
        with open(concat_txt, "w", encoding="utf-8") as f:
            for snip in scene_snippets:
                f.write(f"file '{snip.name}'\n")

        final_mp4 = work_dir / f"{job_id}_final.mp4"
        cmd_concat = [
            self.ffmpeg_exe,
            "-y",
            "-f", "concat",
            "-safe", "0",
            "-i", str(concat_txt),
            "-c", "copy",
            str(final_mp4)
        ]
        subprocess.run(cmd_concat, capture_output=True, text=True)

        # Thumbnail poster image is scene 1
        poster_path = work_dir / "scene_01.png"

        if progress_callback:
            progress_callback(95, "Finalizing educational video package and registering metadata...")

        # Step 9: Save to Database
        total_duration = current_time_sec
        full_script_text = "\n\n".join([f"Scene {s['scene_number']}: {s['title']}\n{s['narration']}" for s in scenes])

        with get_db() as db:
            video_rec = GeneratedVideo(
                user_id=user_id,
                topic=topic,
                subject="Computer Science",
                language=language,
                duration_type=duration_type,
                difficulty=difficulty,
                style=style,
                script_text=full_script_text,
                scenes_json=json.dumps(scenes),
                video_path=str(final_mp4),
                thumbnail_path=str(poster_path),
                duration_seconds=round(total_duration, 1)
            )
            db.add(video_rec)
            db.flush()
            vid_id = video_rec.id

        if progress_callback:
            progress_callback(100, "AI Video generation complete!")

        return {
            "id": vid_id,
            "topic": topic,
            "video_path": str(final_mp4),
            "thumbnail_path": str(poster_path),
            "subtitles_path": str(srt_file),
            "duration_seconds": round(total_duration, 1),
            "scenes": scenes,
            "success": True
        }

    def _format_srt_timestamp(self, seconds: float) -> str:
        """Convert float seconds to SRT time format: HH:MM:SS,mmm"""
        hrs = int(seconds // 3600)
        mins = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        msec = int(round((seconds - int(seconds)) * 1000))
        return f"{hrs:02d}:{mins:02d}:{secs:02d},{msec:03d}"
