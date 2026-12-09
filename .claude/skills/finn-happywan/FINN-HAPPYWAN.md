# /finn-happywan — Full Automated Workflow (Nano Banana 3 + HappyWan)

## Overview
This skill wires Claude directly to **Higgsfield MCP** to automate viral 20 to 45 second animated Shorts from scratch without AI slop or face drift.

Always follow the **3-Step Anti-Slop Loop** in order:

### Step 1: Lock Visuals & Editable Layers in Nano Banana 3
Never prompt HappyWan raw from text when consistent characters, props, or channel colors matter.
1. Generate the master hero keyframe in **Nano Banana 3** at 4K clarity using exact `#HEX` color anchors (see `prompts/07-nano-banana-3-asset-recipes.md`).
2. Split the scene into clean **editable layers / transparent cutouts** (character, weapon/prop, background) so subjects never fuse into walls during motion.
3. Generate front / side / back turnaround angles on neutral gray for recurring characters (`@Image 1`, `@Image 2`, `@Image 3`, etc.) — up to 14 reference assets.
4. Wait for the user to approve the Nano Banana 3 reference sheet before spending video credits.

### Step 2: Draft Motion Cheap at 480p in HappyWan
1. Upload the approved Nano Banana 3 assets into HappyWan's multi-reference tray (supports up to 70 inputs: 50 images, 10 videos, 10 audio clips).
2. **Never mix Start/End Frame mode with Multi-Reference mode** in the same generation.
3. Structure the HappyWan prompt using the proven **7-Part Formula**:
   - **Reference binding:** state exactly what `@Image 1`, `@Image 2`, `@Video 1`, `@Audio 1` control.
   - **Observable action in time order:** explicit timestamps (`0-4s`, `4-10s`, `10-18s`, etc.) using literal physical verbs — drop poetic buzzwords.
   - **Spatial relationships:** where each subject, prop, and camera sits relative to the others.
   - **Camera & cuts:** one clean camera move per shot (`fixed tripod`, `slow push-in`, `orbit`, `tracking shot`).
   - **Visual style:** lighting, palette, surface material, and medium.
   - **Audio:** exact foley, ambience, or spoken dialogue in quotes (append `no music` when crisp SFX like metallic impacts or footsteps should carry the scene).
   - **Hard constraints last:** explicitly ban failure modes (`no subtitles, no logos, no watermarks`; for 2D painted styles add `lock 2D hand-drawn brushstrokes, retain paper texture and outlines, prohibit shifting to 3D or realism`).
4. **Prompt length compression rule:** If a dense 45-second beat-by-beat shot list exceeds HappyWan's character cap in English, translate the finished script into Chinese before submitting to pack ~2.5x more choreography and physics detail into the exact same character limit.
5. Run a quick **480p test** first to verify pacing and physics before queuing the final render.

### Step 3: Render Final 1080p Single-Shot (Up to 45s) + Synced Audio
Once the 480p blocking matches the user's vision, render the full 30 to 45 second **1080p** pass with native synced audio.

---

## Style Router (Load the Matching File in `prompts/`)
- **2D Painted Stories (Zelva / Watercolor / Ink / Anime):** `prompts/01-2d-painted-stories-zelva.md`
- **3D Character Shorts & Minecraft Armor Physics (SFR_Studio / Pixar):** `prompts/02-3d-character-shorts-pixar.md`
- **3D Cutaways, Structural Explainers & Blender -> HappyWan (Zack D. Films):** `prompts/03-3d-cutaways-explainers-zackd.md`
- **3D One-Take Motion Graphics & Visual Hooks:** `prompts/04-one-takes-motion-graphics.md`
- **Multi-Ref 45s Physics, Action & Monster VFX:** `prompts/05-multi-ref-physics-action-vfx.md`
- **Commercials, Comedy Ads & Cinematic Storytelling:** `prompts/06-commercials-ads-storytelling.md`
- **Nano Banana 3 Layer / Cutout / SVG / HEX Recipes:** `prompts/07-nano-banana-3-asset-recipes.md`
