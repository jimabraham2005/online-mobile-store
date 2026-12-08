import urllib.request
import json

candidates = [
    'File:Samsung Galaxy A55 5G 2024 (cropped).jpg',
    'File:Samsung Galaxy A55 5G 2024.jpg',
    'File:Google pixel 8a.jpg',
    'File:Rear view of Pixel 8a.jpg',
    'File:IPhone 15 pro max.png',
    'File:Apple iPhone 15 Pro.jpg',
    'File:Nothing phone (2) (Booredatwork.com) 001.png',
    'File:Nothing phone (2) (Booredatwork.com) 013.png',
    'File:ROG Phone 6 display model.png',
    'File:The back of the Tencent ROG Phone 5.png'
]

for title in candidates:
    url = f"https://commons.wikimedia.org/w/api.php?action=query&titles={urllib.parse.quote(title)}&prop=imageinfo&iiprop=url|size&format=json"
    req = urllib.request.Request(url, headers={'User-Agent': 'OnlineMobileStore/1.0'})
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            pages = data.get('query', {}).get('pages', {})
            for k, v in pages.items():
                if 'imageinfo' in v and len(v['imageinfo']) > 0:
                    info = v['imageinfo'][0]
                    print(f"{title} | {info['width']}x{info['height']} | {info['size']} | {info['url']}")
    except Exception as e:
        print(f"{title} error: {e}")
