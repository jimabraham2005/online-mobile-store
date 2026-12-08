import urllib.request
from pathlib import Path

raw_dir = Path(r"C:\Users\jimab\.gemini\antigravity-ide\brain\385abcbd-f858-4d4b-b899-223f3dd1adcd\scratch\raw_images")
raw_dir.mkdir(parents=True, exist_ok=True)

images_to_download = {
    'galaxy_a55.jpg': 'https://upload.wikimedia.org/wikipedia/commons/f/fe/Samsung_Galaxy_A55_5G_2024_%28cropped%29.jpg',
    'pixel_8a_rear.jpg': 'https://upload.wikimedia.org/wikipedia/commons/d/d4/Rear_view_of_Pixel_8a.jpg',
    'pixel_8a_blue.jpg': 'https://upload.wikimedia.org/wikipedia/commons/5/52/Google_pixel_8a.jpg',
    'iphone_15_pro_max.png': 'https://upload.wikimedia.org/wikipedia/commons/5/5f/IPhone_15_pro_max.png',
    'iphone_15_pro.jpg': 'https://upload.wikimedia.org/wikipedia/commons/1/19/Apple_iPhone_15_Pro.jpg',
    'nothing_phone_2.png': 'https://upload.wikimedia.org/wikipedia/commons/d/d0/Nothing_phone_%282%29_%28Booredatwork.com%29_001.png',
    'rog_phone_8_pro.jpg': 'https://upload.wikimedia.org/wikipedia/commons/5/5d/ROG_Phone_8_Pro_Edition_sample_20240127.jpg',
}

headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'}

for fname, url in images_to_download.items():
    out_path = raw_dir / fname
    print(f"Downloading {fname}...")
    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=20) as resp, open(out_path, 'wb') as f:
            f.write(resp.read())
        print(f"Saved {fname} ({out_path.stat().st_size} bytes)")
    except Exception as e:
        print(f"Failed {fname}: {e}")
