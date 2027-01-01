"""Reject silent/static draft videos so generation can fail over to another account."""
from __future__ import annotations
import os, re, shutil, subprocess

class StaticVideoError(RuntimeError):
    pass

_SILENT_RE = re.compile(r"\b(silent|no audio|without audio|mute|muted)\b|senyap|tiada audio|tanpa audio", re.I)

def _probe(path):
    ffprobe = shutil.which("ffprobe")
    if not ffprobe:
        return None
    try:
        out = subprocess.run([ffprobe,"-v","error","-show_entries","stream=codec_type","-of","csv=p=0",path],
                             capture_output=True, text=True, timeout=20)
        return out.stdout.split()
    except Exception:
        return None

def _frame_diffs(path):
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        return None
    try:
        out = subprocess.run([ffmpeg,"-v","error","-i",path,"-vf","fps=1,scale=64:114,format=gray",
                              "-f","rawvideo","-"], capture_output=True, timeout=60)
        data = out.stdout; size = 64*114
        frames = [data[i:i+size] for i in range(0, len(data)-size+1, size)]
        if len(frames) < 2:
            return None
        return [sum(abs(a-b) for a,b in zip(frames[i],frames[i+1]))/size
                for i in range(len(frames)-1)]
    except Exception:
        return None

def validate_video(path, prompt=""):
    """Raise StaticVideoError for no-audio (unless silent requested) or static subject."""
    if not path or not os.path.isfile(path):
        return
    streams = _probe(path)
    if streams is not None and "audio" not in streams and not _SILENT_RE.search(prompt or ""):
        raise StaticVideoError("Static/silent draft rejected: video has no audio track")
    diffs = _frame_diffs(path)
    if diffs:
        avg = sum(diffs)/len(diffs); mx = max(diffs)
        if avg < 1.5 and mx < 3:
            raise StaticVideoError(f"Static draft rejected: frame movement too low (avg {avg:.2f}, max {mx:.2f})")
