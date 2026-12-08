import os
import zipfile
import shutil

source_dir = r"C:\Users\jimab\.gemini\antigravity\scratch\online_mobile_store"
output_zip = r"C:\Users\jimab\.gemini\antigravity\scratch\online_mobile_store.zip"
artifact_zip = r"C:\Users\jimab\.gemini\antigravity\brain\7eb2e43f-f6c5-4d67-a411-a810512a7770\online_mobile_store.zip"

exclude_dirs = {'__pycache__', '.pytest_cache', '.git'}
exclude_extensions = {'.pyc'}

print(f"Creating zip archive from {source_dir}...")

with zipfile.ZipFile(output_zip, 'w', zipfile.ZIP_DEFLATED) as zipf:
    for root, dirs, files in os.walk(source_dir):
        dirs[:] = [d for d in dirs if d not in exclude_dirs]
        for file in files:
            if any(file.endswith(ext) for ext in exclude_extensions):
                continue
            # Also don't include zip files themselves
            if file.endswith('.zip'):
                continue
            full_path = os.path.join(root, file)
            rel_path = os.path.relpath(full_path, os.path.dirname(source_dir))
            zipf.write(full_path, rel_path)

file_size_mb = os.path.getsize(output_zip) / (1024 * 1024)
print(f"Zip created successfully at: {output_zip} ({file_size_mb:.2f} MB)")

# Also copy to artifact directory for easy download link
os.makedirs(os.path.dirname(artifact_zip), exist_ok=True)
shutil.copy2(output_zip, artifact_zip)
print(f"Copied to artifact path: {artifact_zip}")
