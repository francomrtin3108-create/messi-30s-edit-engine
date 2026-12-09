import json
from moviepy.editor import (
    AudioFileClip,
    CompositeVideoClip,
    TextClip,
    VideoFileClip,
    concatenate_videoclips,
    vfx,
)

with open("edit_config.json", "r", encoding="utf-8") as f:
    config = json.load(f)

W = config["resolucion"]["ancho"]
H = config["resolucion"]["alto"]
FPS = config["resolucion"]["fps"]

clips_finales = []

for item in config["escenas"]:
    clip = VideoFileClip(item["archivo"]).subclip(item["inicio_clip"], item["fin_clip"])

    # Ajustar a formato vertical 9:16
    clip = clip.resize(height=H)
    if clip.w > W:
        clip = clip.crop(x_center=clip.w / 2, width=W, height=H)
    else:
        clip = clip.resize(width=W).crop(y_center=clip.h / 2, width=W, height=H)

    if item.get("velocidad", 1.0) != 1.0:
        clip = clip.fx(vfx.speedx, item["velocidad"])

    if item.get("flash", False):
        clip = clip.fx(vfx.fadein, 0.15, initial_color=[255, 255, 255])

    if item.get("texto"):
        txt = (
            TextClip(
                item["texto"].upper(),
                fontsize=72,
                color="white",
                font="Arial-Bold",
                stroke_color="black",
                stroke_width=3,
                method="caption",
                size=(W - 120, None),
            )
            .set_position(("center", H * 0.72))
            .set_duration(clip.duration)
        )
        clip = CompositeVideoClip([clip, txt])

    clips_finales.append(clip)

video = concatenate_videoclips(clips_finales, method="compose").subclip(0, config["duracion_total"])

audio = AudioFileClip(config["audio"]).subclip(0, config["duracion_total"]).audio_fadeout(1.5)
video = video.set_audio(audio)

video.write_videofile(
    "output_messi_30s.mp4",
    fps=FPS,
    codec="libx264",
    audio_codec="aac",
)
