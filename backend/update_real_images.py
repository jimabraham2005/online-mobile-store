import os, sys, urllib.request, urllib.error, ssl
from decimal import Decimal

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "store_project.settings")
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "apps"))
import django
django.setup()

from products.models import Category, Product
from django.conf import settings

MEDIA_PRODUCTS = os.path.join(settings.MEDIA_ROOT, "products")
os.makedirs(MEDIA_PRODUCTS, exist_ok=True)

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124.0 Safari/537.36"}

def dl(url, filename):
    fp = os.path.join(MEDIA_PRODUCTS, filename)
    print(f"  DL {filename}...", end=" ")
    try:
        req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(req, timeout=25, context=ctx) as r:
            data = r.read()
        with open(fp, "wb") as f:
            f.write(data)
        kb = len(data)//1024
        if kb < 5:
            print(f"WARN small ({kb}KB)")
        else:
            print(f"OK ({kb}KB)")
        return f"products/{filename}"
    except Exception as e:
        print(f"FAIL: {e}")
        return None

def cat(name):
    obj, _ = Category.objects.get_or_create(name=name, defaults={"description": f"{name} smartphones","icon":"bi-phone","is_active":True})
    return obj

# 1. Update existing 5 products
UPDATES = [
    ("Samsung","Galaxy A55 5G","https://fdn2.gsmarena.com/vv/bigpic/samsung-galaxy-a55.jpg","samsung_galaxy_a55_5g.jpg"),
    ("Google","Pixel 8a","https://fdn2.gsmarena.com/vv/bigpic/google-pixel-8a.jpg","google_pixel_8a.jpg"),
    ("Nothing","Phone (2)","https://fdn2.gsmarena.com/vv/bigpic/nothing-phone-2.jpg","nothing_phone_2.jpg"),
    ("Asus","ROG Phone 8 Pro","https://fdn2.gsmarena.com/vv/bigpic/asus-rog-phone-8-pro.jpg","asus_rog_phone_8_pro.jpg"),
    ("Apple","iPhone 15 Pro Max","https://fdn2.gsmarena.com/vv/bigpic/apple-iphone-15-pro-max.jpg","apple_iphone_15_pro_max.jpg"),
]
print("=== Updating 5 existing products ===")
for brand, name, url, fn in UPDATES:
    try:
        p = Product.objects.get(brand=brand, name=name)
        rp = dl(url, fn)
        if rp:
            p.image = rp
            p.save()
            print(f"    Saved: {rp}")
    except Product.DoesNotExist:
        print(f"  SKIP: {brand} {name} not in DB")

# 2. Add 10 new products
NEW = [
    {
        "brand":"Samsung","name":"Galaxy S24+",
        "url":"https://fdn2.gsmarena.com/vv/bigpic/samsung-galaxy-s24plus.jpg","fn":"samsung_galaxy_s24_plus.jpg",
        "cat":"Flagship","price":Decimal("99999"),"dp":Decimal("89999"),"stock":20,"featured":True,
        "proc":"Snapdragon 8 Gen 3","ram":"12 GB","storage":"256 GB","disp":'6.7" Dynamic AMOLED 2X 120Hz',
        "cam":"50MP+10MP+10MP | 12MP","bat":"4900mAh 45W","os":"Android 14 One UI 6.1","color":"Onyx Black, Cobalt Violet",
        "desc":"Samsung Galaxy S24+ delivers flagship performance with Galaxy AI features and a stunning Dynamic AMOLED display.",
    },
    {
        "brand":"Apple","name":"iPhone 15",
        "url":"https://fdn2.gsmarena.com/vv/bigpic/apple-iphone-15.jpg","fn":"apple_iphone_15.jpg",
        "cat":"Flagship","price":Decimal("79900"),"dp":Decimal("74900"),"stock":25,"featured":True,
        "proc":"Apple A16 Bionic","ram":"6 GB","storage":"128 GB / 256 GB","disp":'6.1" Super Retina XDR OLED 60Hz',
        "cam":"48MP+12MP | 12MP","bat":"3877mAh 20W","os":"iOS 17","color":"Black, Blue, Green, Yellow, Pink",
        "desc":"iPhone 15 brings Dynamic Island, 48MP main camera, and USB-C connectivity with the powerful A16 Bionic chip.",
    },
    {
        "brand":"OnePlus","name":"OnePlus 12R",
        "url":"https://fdn2.gsmarena.com/vv/bigpic/oneplus-12r.jpg","fn":"oneplus_12r.jpg",
        "cat":"Mid-Range","price":Decimal("39999"),"dp":Decimal("36999"),"stock":30,"featured":False,
        "proc":"Snapdragon 8 Gen 2","ram":"8 GB / 16 GB","storage":"128 GB / 256 GB","disp":'6.78" AMOLED 120Hz',
        "cam":"50MP+8MP+2MP | 16MP","bat":"5500mAh 100W SUPERVOOC","os":"Android 14 OxygenOS 14","color":"Iron Gray, Cool Blue",
        "desc":"OnePlus 12R delivers flagship performance with Snapdragon 8 Gen 2 and blazing 100W fast charging.",
    },
    {
        "brand":"Xiaomi","name":"Redmi Note 13 Pro+",
        "url":"https://fdn2.gsmarena.com/vv/bigpic/xiaomi-redmi-note-13-pro-plus.jpg","fn":"xiaomi_redmi_note_13_pro_plus.jpg",
        "cat":"Mid-Range","price":Decimal("29999"),"dp":Decimal("26999"),"stock":40,"featured":False,
        "proc":"Dimensity 7200 Ultra","ram":"8 GB / 12 GB","storage":"256 GB","disp":'6.67" AMOLED 120Hz',
        "cam":"200MP+8MP+2MP | 16MP","bat":"5000mAh 120W","os":"Android 13 MIUI 14","color":"Aurora Purple, Mystic Silver",
        "desc":"Redmi Note 13 Pro+ boasts an incredible 200MP camera and 120W HyperCharge at a mid-range price.",
    },
    {
        "brand":"Google","name":"Pixel 8",
        "url":"https://fdn2.gsmarena.com/vv/bigpic/google-pixel-8.jpg","fn":"google_pixel_8.jpg",
        "cat":"Flagship","price":Decimal("74999"),"dp":Decimal("67999"),"stock":18,"featured":True,
        "proc":"Google Tensor G3","ram":"8 GB","storage":"128 GB / 256 GB","disp":'6.2" OLED 120Hz',
        "cam":"50MP+12MP | 10.5MP","bat":"4575mAh 27W","os":"Android 14","color":"Obsidian, Hazel, Rose",
        "desc":"Google Pixel 8 features the Tensor G3 chip with advanced AI photography and 7 years of OS updates.",
    },
    {
        "brand":"Samsung","name":"Galaxy Z Flip 5",
        "url":"https://fdn2.gsmarena.com/vv/bigpic/samsung-galaxy-z-flip5.jpg","fn":"samsung_galaxy_z_flip5.jpg",
        "cat":"Foldable","price":Decimal("99999"),"dp":Decimal("89999"),"stock":12,"featured":True,
        "proc":"Snapdragon 8 Gen 2","ram":"8 GB","storage":"256 GB / 512 GB","disp":'6.7" Foldable AMOLED 120Hz + 3.4" Cover',
        "cam":"12MP+12MP | 10MP","bat":"3700mAh 25W","os":"Android 13 One UI 5.1.1","color":"Mint, Lavender, Graphite, Cream",
        "desc":"Galaxy Z Flip 5 redefines style with its compact clamshell foldable design and large 3.4-inch cover display.",
    },
    {
        "brand":"Motorola","name":"Razr 50 Ultra",
        "url":"https://fdn2.gsmarena.com/vv/bigpic/motorola-razr-50-ultra.jpg","fn":"motorola_razr_50_ultra.jpg",
        "cat":"Foldable","price":Decimal("99999"),"dp":None,"stock":8,"featured":False,
        "proc":"Snapdragon 8s Gen 3","ram":"12 GB","storage":"512 GB","disp":'6.9" pOLED 165Hz + 4" Cover',
        "cam":"50MP+50MP | 32MP","bat":"4000mAh 45W","os":"Android 14","color":"Midnight Blue, Peach Fuzz",
        "desc":"Motorola Razr 50 Ultra features a massive 4-inch cover display and Snapdragon 8s Gen 3 in a sleek foldable form.",
    },
    {
        "brand":"Sony","name":"Xperia 5 V",
        "url":"https://fdn2.gsmarena.com/vv/bigpic/sony-xperia-5-v.jpg","fn":"sony_xperia_5_v.jpg",
        "cat":"Flagship","price":Decimal("84990"),"dp":Decimal("74990"),"stock":15,"featured":False,
        "proc":"Snapdragon 8 Gen 2","ram":"8 GB","storage":"128 GB / 256 GB","disp":'6.1" OLED 120Hz 21:9',
        "cam":"48MP+12MP Zeiss | 12MP","bat":"5000mAh 30W","os":"Android 13","color":"Platinum Silver, Black, Blue",
        "desc":"Sony Xperia 5 V offers a compact 21:9 cinematic OLED, Zeiss optics camera, and 5000mAh battery.",
    },
    {
        "brand":"Vivo","name":"V30 Pro",
        "url":"https://fdn2.gsmarena.com/vv/bigpic/vivo-v30-pro.jpg","fn":"vivo_v30_pro.jpg",
        "cat":"Mid-Range","price":Decimal("44999"),"dp":Decimal("40999"),"stock":25,"featured":False,
        "proc":"Snapdragon 7 Gen 3","ram":"12 GB","storage":"256 GB","disp":'6.78" AMOLED 120Hz',
        "cam":"50MP Sony IMX921+50MP+8MP | 50MP","bat":"5000mAh 80W","os":"Android 14 Funtouch 14","color":"Peacock Green, Elegant Black",
        "desc":"Vivo V30 Pro excels at portrait photography with its 50MP Sony sensor and aura light portrait tech.",
    },
    {
        "brand":"Realme","name":"Narzo 70 Pro 5G",
        "url":"https://fdn2.gsmarena.com/vv/bigpic/realme-narzo-70-pro-5g.jpg","fn":"realme_narzo_70_pro.jpg",
        "cat":"Budget","price":Decimal("19999"),"dp":Decimal("17999"),"stock":50,"featured":False,
        "proc":"Dimensity 7050","ram":"8 GB / 12 GB","storage":"128 GB / 256 GB","disp":'6.67" AMOLED 120Hz',
        "cam":"50MP Sony IMX882 OIS+8MP | 16MP","bat":"5000mAh 67W SUPERVOOC","os":"Android 14 Realme UI 5.0","color":"Glass Gold, Glass Green",
        "desc":"Realme Narzo 70 Pro 5G brings flagship camera features and premium glass design to an affordable price.",
    },
]

print("\n=== Adding 10 new products ===")
for p in NEW:
    print(f"\n  {p['brand']} {p['name']}")
    rp = dl(p["url"], p["fn"])
    c = cat(p["cat"])
    if Product.objects.filter(brand=p["brand"], name=p["name"]).exists():
        prod = Product.objects.get(brand=p["brand"], name=p["name"])
        print(f"  EXISTS — image update only")
        if rp:
            prod.image = rp
            prod.save()
        continue
    prod = Product.objects.create(
        brand=p["brand"], name=p["name"], category=c,
        price=p["price"], discount_price=p.get("dp"),
        stock=p["stock"], is_featured=p.get("featured", False), is_active=True,
        description=p["desc"], processor=p.get("proc",""), ram=p.get("ram",""),
        storage=p.get("storage",""), display=p.get("disp",""), camera=p.get("cam",""),
        battery=p.get("bat",""), os=p.get("os",""), color=p.get("color",""),
        image=rp or "",
    )
    print(f"  CREATED ID={prod.id} slug={prod.slug}")

print(f"\nDone! Total products: {Product.objects.count()}")
