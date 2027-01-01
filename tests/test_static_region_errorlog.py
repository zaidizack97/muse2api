import os, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from video_quality import StaticVideoError, validate_video
from store import Store

# Malay region phrase detected
assert Store.is_region_video_reason("penjanaan video tak tersedia untuk akaun di negara/region anda, sekatan kekal")
assert Store.is_region_video_reason("video generation is not available in your country")

with tempfile.TemporaryDirectory() as d:
    # static silent video rejected
    static = os.path.join(d, "static.mp4")
    subprocess.run(["ffmpeg","-v","error","-f","lavfi","-i","color=red:s=720x1280:d=3:r=10",
                    "-c:v","libx264","-pix_fmt","yuv420p",static], check=True)
    try:
        validate_video(static, "product video"); raise AssertionError("static not rejected")
    except StaticVideoError:
        pass
    # moving video with audio passes
    moving = os.path.join(d, "moving.mp4")
    subprocess.run(["ffmpeg","-v","error","-f","lavfi","-i","testsrc=s=720x1280:d=3:r=10",
                    "-f","lavfi","-i","sine=frequency=440:d=3",
                    "-c:v","libx264","-pix_fmt","yuv420p","-c:a","aac","-shortest",moving], check=True)
    validate_video(moving, "product video")
    # silent requested: static still rejected, audio check skipped only
    try:
        validate_video(static, "silent video, no audio"); raise AssertionError("static silent not rejected")
    except StaticVideoError as e:
        assert "movement" in str(e)
print("PASS static/region/errorlog helpers")
