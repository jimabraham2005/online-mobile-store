import time
import urllib.request
from pathlib import Path

out_dir = Path(r"C:\Users\jimab\.gemini\antigravity-ide\brain\385abcbd-f858-4d4b-b899-223f3dd1adcd\scratch\test_downloads")
out_dir.mkdir(parents=True, exist_ok=True)

targets = {
    'galaxy_a55_full.jpg': 'https://thumb.wikimedia.org/wikipedia/commons/thumb/8/8b/Samsung_Galaxy_A55_5G_2024.jpg/1280px-Samsung_Galaxy_A55_5G_2024.jpg',
    'pixel_8a.jpg': 'https://thumb.wikimedia.org/wikipedia/commons/thumb/5/52/Google_pixel_8a.jpg/1280px-Google_pixel_8a.jpg',
    'iphone_15_pro_both.jpg': 'https://thumb.wikimedia.org/wikipedia/commons/thumb/c/ca/IPhone_15_Pro_%26_iPhone_15_Pro_Max.jpg/1280px-IPhone_15_Pro_%26_iPhone_15_Pro_Max.jpg',
    'iphone_15_pro_single.jpg': 'https://thumb.wikimedia.org/wikipedia/commons/thumb/1/19/Apple_iPhone_15_Pro.jpg/1280px-Apple_iPhone_15_Pro.jpg',
    'nothing_phone_2_13.png': 'https://thumb.wikimedia.org/wikipedia/commons/thumb/c/c8/Nothing_phone_%282%29_%28Booredatwork.com%29_013.png/1280px-Nothing_phone_%282%29_%28Booredatwork.com%29_013.png',
    'nothing_phone_2_01.png': 'https://thumb.wikimedia.org/wikipedia/commons/thumb/d/d0/Nothing_phone_%282%29_%28Booredatwork.com%29_001.png/1280px-Nothing_phone_%282%29_%28Booredatwork.com%29_001.png',
    'rog_phone_8_pro.jpg': 'https://thumb.wikimedia.org/wikipedia/commons/thumb/5/5d/ROG_Phone_8_Pro_Edition_sample_20240127.jpg/1280px-ROG_Phone_8_Pro_Edition_sample_20240127.jpg'
}

headers = {'User-Agent': 'OnlineMobileStore/1.0 (contact: info@mobilehub.local)'}

for fname, url in targets.items():
    file_path = out_dir / fname
    print(f"Fetching {fname}...")
    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=15) as resp, open(file_path, 'wb') as f:
            f.write(resp.read())
        print(f"Success: {fname} -> {file_path.stat().st_size} bytes")
    except Exception as e:
        print(f"Failed {fname}: {e}")
    time.sleep(1.5)
