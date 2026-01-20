from pathlib import Path

try:
    from PIL import Image
except Exception:
    Image = None

from src.vision.ui_vision import persona_vision_feedback


def test_persona_vision_feedback(tmp_path):
    if Image is None:
        # if pillow isn't installed, skip
        return

    img_path = tmp_path / "ui.png"
    img = Image.new("RGB", (800, 1200), color=(255, 255, 255))
    img.save(img_path)

    persona = {"region": "delhi", "local_slang_weight": 0.8}
    out = persona_vision_feedback(str(img_path), persona)

    assert "vision_stats" in out
    assert "friction" in out
    assert "persona_response" in out
