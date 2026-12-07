# Paleblood: Hunt & Chalice (100% Cloud Godot 4.7.2 Starter)

## 3-Step Setup (Zero Installs Required)
1. **Upload:** Unzip this folder and drag-and-drop all files into your new GitHub repository (`paleblood-roguelike`).
2. **Add Hugging Face Token (for Auto Image-to-3D):**
   - Create a free Read token at huggingface.co/settings/tokens.
   - In your GitHub repo: **Settings -> Secrets and variables -> Actions -> New repository secret** -> Name: `HF_TOKEN`.
3. **Play Your Auto-Built .exe:**
   - Go to the **Actions** tab in GitHub -> wait ~2 minutes for the green checkmark -> click the run -> download **Paleblood-Win64** at the bottom.
   - Drop any A-pose `.png` into `assets/concepts/` (e.g., `father_gascoigne.png`) to automatically convert it to a 3D `.glb` and rebuild your game!
