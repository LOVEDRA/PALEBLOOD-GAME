import json
import glob
import sys

errors = 0

for path in glob.glob("data/**/*.json", recursive=True):
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        if "id" not in data or "name" not in data:
            print(f"ERROR: {path} is missing required 'id' or 'name' fields.")
            errors += 1
        else:
            print(f"OK: {path} ({data['name']})")
    except Exception as e:
        print(f"ERROR: Failed to parse {path}: {e}")
        errors += 1

if errors > 0:
    print(f"Validation failed with {errors} error(s).")
    sys.exit(1)

print("All boss & weapon registries validated cleanly.")
