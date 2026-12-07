import os
import glob
import shutil

CONCEPT_DIR = "assets/concepts"
RAW_DIR = "assets/models/raw"
os.makedirs(RAW_DIR, exist_ok=True)

images = glob.glob(os.path.join(CONCEPT_DIR, "*.png")) + glob.glob(os.path.join(CONCEPT_DIR, "*.jpg"))

pending = [
    img for img in images
    if not os.path.exists(os.path.join(RAW_DIR, os.path.splitext(os.path.basename(img))[0] + ".glb"))
]

if not pending:
    print("No new concept images to convert in assets/concepts/. Skipping.")
    exit(0)

hf_token = os.environ.get("HF_TOKEN")
if not hf_token:
    print("WARNING: HF_TOKEN secret is not set in GitHub Repo Settings. Skipping Image-to-3D conversion.")
    exit(0)

from gradio_client import Client, handle_file

print(f"Found {len(pending)} new concept image(s). Connecting to TRELLIS.2...")
client = Client("microsoft/TRELLIS.2", hf_token=hf_token)

for img_path in pending:
    name = os.path.splitext(os.path.basename(img_path))[0]
    out_path = os.path.join(RAW_DIR, f"{name}.glb")
    print(f"Converting {name} -> {out_path}...")
    try:
        result = client.predict(image=handle_file(img_path), api_name="/image_to_3d")
        glb_file = result if isinstance(result, str) else result[0]
        shutil.copy(glb_file, out_path)
        print(f"Successfully generated {out_path}")
    except Exception as e:
        print(f"Failed to convert {name}: {e}")
