# Notes for running this skill in a Claude Code cloud session

- There is no Blender MCP add-on here. Blender runs headless: write the build as a Python
  script and run `blender -b -P script.py` (the "Without Blender" route in § R, run directly).
- Install if missing: `apt-get update && apt-get install -y blender` (Ubuntu package, Blender 4.0.2).
- No GPU. Cycles runs on CPU; set `scene.cycles.use_denoising = False` (this build has no
  OpenImageDenoise). EEVEE works through software OpenGL (EGL warnings are harmless).
  Rough cost at 1080x1920: Cycles 32 samples ~17 s/frame, EEVEE ~10 s/frame, Workbench ~1 s/frame.
- Deliver into `video/` in this repo (not ~/Downloads) and push, then share the GitHub raw link.
- Higgsfield image generation spends the user's credits: ask before generating reference frames.
