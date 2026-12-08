import os
import sys
from decimal import Decimal
from PIL import Image, ImageDraw, ImageFont

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'store_project.settings')
import django
django.setup()

from django.contrib.auth.models import User
from accounts.models import CustomerProfile
from products.models import Category, Product
from orders.models import Order, OrderItem
from payments.models import Payment
from dashboard.models import InventoryLog


def create_smartphone_image(filepath, brand, model_name, bg_color=(240, 244, 248), accent_color=(37, 99, 235)):
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    img = Image.new('RGB', (600, 600), color=bg_color)
    draw = ImageDraw.Draw(img)

    # Draw rounded device silhouette
    phone_x1, phone_y1 = 180, 80
    phone_x2, phone_y2 = 420, 520
    draw.rounded_rectangle([phone_x1, phone_y1, phone_x2, phone_y2], radius=40, fill=(20, 24, 33), outline=(100, 116, 139), width=4)

    # Draw screen
    screen_x1, screen_y1 = 195, 110
    screen_x2, screen_y2 = 405, 490
    draw.rounded_rectangle([screen_x1, screen_y1, screen_x2, screen_y2], radius=24, fill=accent_color)

    # Draw camera notch / pill
    draw.rounded_rectangle([270, 92, 330, 102], radius=5, fill=(15, 23, 42))

    # Inner decorative gradient lines
    draw.line([220, 200, 380, 200], fill=(255, 255, 255, 120), width=2)
    draw.line([220, 420, 380, 420], fill=(255, 255, 255, 120), width=2)

    # Draw Brand and Model Text
    draw.text((300, 270), brand.upper(), fill=(255, 255, 255), anchor="mm")
    draw.text((300, 310), model_name, fill=(255, 255, 255), anchor="mm")
    draw.text((300, 350), "5G SMARTPHONE", fill=(220, 230, 255), anchor="mm")

    img.save(filepath, 'PNG')


def run():
    print("Starting database seeding...")

    # 1. Superuser / Admin
    admin_user, created = User.objects.get_or_create(
        username='admin',
        defaults={
            'email': 'admin@mobilehub.com',
            'first_name': 'Store',
            'last_name': 'Administrator',
            'is_staff': True,
            'is_superuser': True,
        }
    )
    if created:
        admin_user.set_password('admin123')
        admin_user.save()
        print("Created Superuser: admin / admin123")
    else:
        admin_user.set_password('admin123')
        admin_user.is_staff = True
        admin_user.is_superuser = True
        admin_user.save()

    # 2. Demo Customer
    customer_user, created = User.objects.get_or_create(
        username='customer',
        defaults={
            'email': 'customer@example.com',
            'first_name': 'John',
            'last_name': 'Doe',
            'is_staff': False,
        }
    )
    if created:
        customer_user.set_password('customer123')
        customer_user.save()
        print("Created Customer: customer / customer123")
    else:
        customer_user.set_password('customer123')
        customer_user.save()

    # Update Customer Profile
    prof, _ = CustomerProfile.objects.get_or_create(user=customer_user)
    prof.phone = '+1 (555) 019-2834'
    prof.address = '742 Evergreen Tech Way, Suite 400'
    prof.city = 'San Francisco'
    prof.state = 'CA'
    prof.postal_code = '94105'
    prof.save()

    # 3. Categories
    categories_data = [
        {
            'name': 'Flagship Smartphones',
            'slug': 'flagship-smartphones',
            'description': 'Ultimate performance, top-tier computational cameras, and premium titanium craftsmanship.',
            'icon': 'bi-stars',
        },
        {
            'name': 'Foldable & Flip Phones',
            'slug': 'foldable-flip-phones',
            'description': 'Revolutionary folding displays and compact clamshell technology.',
            'icon': 'bi-aspect-ratio',
        },
        {
            'name': 'Gaming & Performance',
            'slug': 'gaming-performance',
            'description': 'Hyper-fast refresh rates, specialized cooling systems, and monster battery capacities.',
            'icon': 'bi-controller',
        },
        {
            'name': 'Budget & Mid-Range',
            'slug': 'budget-mid-range',
            'description': 'Exceptional value offering high quality features and long battery life without high prices.',
            'icon': 'bi-wallet2',
        },
    ]

    cat_map = {}
    for c_data in categories_data:
        cat, _ = Category.objects.get_or_create(
            slug=c_data['slug'],
            defaults={
                'name': c_data['name'],
                'description': c_data['description'],
                'icon': c_data['icon'],
                'is_active': True,
            }
        )
        cat_map[c_data['name']] = cat

    # 4. Products
    products_data = [
        {
            'name': 'iPhone 15 Pro Max',
            'brand': 'Apple',
            'category': cat_map['Flagship Smartphones'],
            'price': Decimal('1199.00'),
            'discount_price': Decimal('1149.00'),
            'description': 'Forged in aerospace-grade titanium with the groundbreaking Apple A17 Pro chip, customizable Action button, and the most versatile 5x optical zoom iPhone camera system ever made.',
            'stock': 18,
            'is_featured': True,
            'processor': 'Apple A17 Pro (3nm, 6-core)',
            'ram': '8GB',
            'storage': '256GB NVMe',
            'display': '6.7" Super Retina XDR OLED, 120Hz ProMotion',
            'camera': '48MP Main + 12MP 5x Telephoto + 12MP Ultra-wide',
            'battery': '4422 mAh, MagSafe Wireless Charging',
            'os': 'iOS 17 (Upgradable to iOS 18)',
            'color': 'Natural Titanium, Black Titanium, Blue Titanium',
            'warranty': '1 Year Apple Official Warranty',
            'accent': (59, 130, 246),
        },
        {
            'name': 'Galaxy S24 Ultra',
            'brand': 'Samsung',
            'category': cat_map['Flagship Smartphones'],
            'price': Decimal('1299.00'),
            'discount_price': Decimal('1199.00'),
            'description': 'Galaxy AI is here. Epic titanium shield protection, embedded S Pen stylus, and unmatched 200MP camera zoom capabilities powered by Snapdragon 8 Gen 3 for Galaxy.',
            'stock': 22,
            'is_featured': True,
            'processor': 'Snapdragon 8 Gen 3 for Galaxy (4nm)',
            'ram': '12GB',
            'storage': '512GB UFS 4.0',
            'display': '6.8" Dynamic AMOLED 2X, 120Hz, Corning Gorilla Armor',
            'camera': '200MP Main + 50MP 5x Tele + 10MP 3x Tele + 12MP Ultra-wide',
            'battery': '5000 mAh, 45W Fast Charging',
            'os': 'Android 14, One UI 6.1',
            'color': 'Titanium Gray, Titanium Black, Titanium Violet',
            'warranty': '1 Year Samsung Care Warranty',
            'accent': (99, 102, 241),
        },
        {
            'name': 'Pixel 8 Pro',
            'brand': 'Google',
            'category': cat_map['Flagship Smartphones'],
            'price': Decimal('999.00'),
            'discount_price': Decimal('899.00'),
            'description': 'Engineered by Google with Tensor G3. The most intelligent Pixel ever with pro-level computational photography, Audio Magic Eraser, Best Take, and 7 years of OS updates.',
            'stock': 14,
            'is_featured': True,
            'processor': 'Google Tensor G3 + Titan M2 Security',
            'ram': '12GB LPDDR5X',
            'storage': '128GB UFS 3.1',
            'display': '6.7" Super Actua OLED, 1-120Hz LTPO',
            'camera': '50MP Octa PD Main + 48MP Quad PD Ultrawide + 48MP Telephoto',
            'battery': '5050 mAh, 30W Fast Charge',
            'os': 'Android 14 with 7 Years OS Updates',
            'color': 'Bay Blue, Obsidian, Porcelain',
            'warranty': '1 Year Google Hardware Warranty',
            'accent': (16, 185, 129),
        },
        {
            'name': 'Galaxy Z Fold 5',
            'brand': 'Samsung',
            'category': cat_map['Foldable & Flip Phones'],
            'price': Decimal('1799.00'),
            'discount_price': Decimal('1649.00'),
            'description': 'Unfold an immersive 7.6-inch tablet-grade screen in your pocket. Redesigned zero-gap Flex Hinge, multi-active window multitasking, and full S Pen Fold Edition support.',
            'stock': 8,
            'is_featured': True,
            'processor': 'Snapdragon 8 Gen 2 for Galaxy',
            'ram': '12GB',
            'storage': '512GB UFS 4.0',
            'display': '7.6" Main QXGA+ AMOLED 120Hz + 6.2" Cover Display',
            'camera': '50MP Dual Pixel OIS + 10MP Telephoto + 12MP Ultrawide',
            'battery': '4400 mAh, 25W Fast Charging',
            'os': 'Android 13, One UI 5.1.1 (Upgradable)',
            'color': 'Icy Blue, Phantom Black, Cream',
            'warranty': '1 Year Samsung Official Warranty',
            'accent': (168, 85, 247),
        },
        {
            'name': 'OnePlus 12',
            'brand': 'OnePlus',
            'category': cat_map['Flagship Smartphones'],
            'price': Decimal('799.00'),
            'discount_price': Decimal('749.00'),
            'description': 'Fast and Smooth beyond belief. 4th Gen Hasselblad Camera for Mobile, blazing Snapdragon 8 Gen 3, and record-breaking 5400 mAh battery with 100W SUPERVOOC charging.',
            'stock': 19,
            'is_featured': True,
            'processor': 'Qualcomm Snapdragon 8 Gen 3',
            'ram': '16GB LPDDR5X',
            'storage': '512GB UFS 4.0',
            'display': '6.82" 2K 120Hz ProXDR Display with LTPO 4.0',
            'camera': '50MP Sony LYT-808 + 64MP 3x Periscope + 48MP Ultrawide',
            'battery': '5400 mAh, 100W SUPERVOOC + 50W AIRVOOC',
            'os': 'OxygenOS 14 based on Android 14',
            'color': 'Silky Black, Flowy Emerald',
            'warranty': '1 Year OnePlus Official Warranty',
            'accent': (239, 68, 68),
        },
        {
            'name': 'ROG Phone 8 Pro',
            'brand': 'Asus',
            'category': cat_map['Gaming & Performance'],
            'price': Decimal('1199.00'),
            'discount_price': None,
            'description': 'Beyond gaming. Powered by Snapdragon 8 Gen 3, featuring revolutionary GameCool 8 thermal architecture, customizable AniMe Vision mini-LED rear display, and 165Hz AMOLED panel.',
            'stock': 7,
            'is_featured': False,
            'processor': 'Snapdragon 8 Gen 3 (3.3 GHz)',
            'ram': '16GB LPDDR5X',
            'storage': '512GB UFS 4.0',
            'display': '6.78" Samsung Flexible AMOLED 165Hz, 2500 nits peak',
            'camera': '50MP Sony IMX890 Gimbal OIS + 32MP Telephoto + 13MP Ultrawide',
            'battery': '5500 mAh, 65W HyperCharge',
            'os': 'ROG UI based on Android 14',
            'color': 'Phantom Black',
            'warranty': '1 Year Asus Global Warranty',
            'accent': (220, 38, 38),
        },
        {
            'name': 'Phone (2)',
            'brand': 'Nothing',
            'category': cat_map['Budget & Mid-Range'],
            'price': Decimal('599.00'),
            'discount_price': Decimal('549.00'),
            'description': 'Iconic transparent design with the innovative Glyph Interface. Powered by Snapdragon 8+ Gen 1 with dual 50MP Sony IMX890 sensors and custom monochrome Nothing OS.',
            'stock': 15,
            'is_featured': False,
            'processor': 'Snapdragon 8+ Gen 1 (4nm)',
            'ram': '12GB',
            'storage': '256GB',
            'display': '6.7" Flexible LTPO OLED, 120Hz adaptive',
            'camera': '50MP Sony IMX890 OIS + 50MP Samsung JN1 Ultrawide',
            'battery': '4700 mAh, 45W Fast Charging + 15W Qi Wireless',
            'os': 'Nothing OS 2.5 (Android 14)',
            'color': 'Dark Gray, White',
            'warranty': '1 Year Official Warranty',
            'accent': (100, 116, 139),
        },
        {
            'name': 'Pixel 8a',
            'brand': 'Google',
            'category': cat_map['Budget & Mid-Range'],
            'price': Decimal('499.00'),
            'discount_price': None,
            'description': 'The AI phone that fits your budget. Delivers Google Tensor G3 power, Google AI photo tools like Audio Magic Eraser and Best Take, and guaranteed 7 years of software support.',
            'stock': 25,
            'is_featured': False,
            'processor': 'Google Tensor G3',
            'ram': '8GB LPDDR5x',
            'storage': '128GB',
            'display': '6.1" Actua OLED 120Hz, Corning Gorilla Glass 3',
            'camera': '64MP Quad PD Main + 13MP Ultrawide',
            'battery': '4492 mAh, 18W Fast Charging',
            'os': 'Android 14 with 7 Years Updates',
            'color': 'Aloe, Bay, Porcelain, Obsidian',
            'warranty': '1 Year Google Warranty',
            'accent': (34, 197, 94),
        },
        {
            'name': 'Galaxy A55 5G',
            'brand': 'Samsung',
            'category': cat_map['Budget & Mid-Range'],
            'price': Decimal('399.00'),
            'discount_price': Decimal('369.00'),
            'description': 'Premium metal frame with Corning Gorilla Glass Victus+. High-clarity 50MP OIS camera, vibrant 120Hz Super AMOLED display, and IP67 water and dust resistance.',
            'stock': 35,
            'is_featured': False,
            'processor': 'Samsung Exynos 1480 (4nm) with AMD Xclipse 530 GPU',
            'ram': '8GB',
            'storage': '128GB (MicroSD expandable up to 1TB)',
            'display': '6.6" Super AMOLED 120Hz FHD+',
            'camera': '50MP OIS Main + 12MP Ultrawide + 5MP Macro',
            'battery': '5000 mAh, 25W Fast Charging',
            'os': 'Android 14, One UI 6.1 (4 OS Upgrades)',
            'color': 'Awesome Navy, Awesome Iceblue, Awesome Lilac',
            'warranty': '1 Year Official Warranty',
            'accent': (59, 130, 246),
        },
        {
            'name': 'iPhone 13',
            'brand': 'Apple',
            'category': cat_map['Budget & Mid-Range'],
            'price': Decimal('599.00'),
            'discount_price': Decimal('529.00'),
            'description': 'Super-bright Super Retina XDR display with durable Ceramic Shield. A15 Bionic chip for lightning performance and dual-camera system with Cinematic mode.',
            'stock': 3,  # Low stock test case
            'is_featured': False,
            'processor': 'Apple A15 Bionic (5nm)',
            'ram': '4GB',
            'storage': '128GB NVMe',
            'display': '6.1" Super Retina XDR OLED',
            'camera': '12MP Wide with Sensor-shift OIS + 12MP Ultrawide',
            'battery': '3240 mAh, MagSafe Wireless Charging',
            'os': 'iOS 17',
            'color': 'Midnight, Starlight, Blue, Pink',
            'warranty': '1 Year Apple Official Warranty',
            'accent': (30, 41, 59),
        },
        {
            'name': 'Galaxy Z Flip 5',
            'brand': 'Samsung',
            'category': cat_map['Foldable & Flip Phones'],
            'price': Decimal('1099.00'),
            'discount_price': Decimal('999.00'),
            'description': 'Pocket-sized power with a flex-forward design. The Galaxy Z Flip 5 combines a larger cover display, improved hinge durability, and AI-enhanced cameras in a compact flip form factor.',
            'stock': 12,
            'is_featured': True,
            'processor': 'Snapdragon 8 Gen 2 for Galaxy',
            'ram': '8GB',
            'storage': '256GB UFS 4.0',
            'display': '6.7" FHD+ Main AMOLED 120Hz + 3.4" Cover Display',
            'camera': '12MP Wide + 12MP Ultrawide, 10MP Front Camera',
            'battery': '3700 mAh, 25W Fast Charging',
            'os': 'Android 14, One UI 6.1',
            'color': 'Mint, Graphite, Cream, Lavender',
            'warranty': '1 Year Samsung Official Warranty',
            'accent': (45, 212, 191),
        },
        {
            'name': 'Motorola Razr Plus 2024',
            'brand': 'Motorola',
            'category': cat_map['Foldable & Flip Phones'],
            'price': Decimal('999.00'),
            'discount_price': Decimal('899.00'),
            'description': 'A bold flip phone with a cinematic outer display, immersive sound, and premium finish. Built for creators who want flexibility without sacrificing style.',
            'stock': 10,
            'is_featured': False,
            'processor': 'Snapdragon 8s Gen 3',
            'ram': '12GB',
            'storage': '512GB UFS 4.0',
            'display': '6.9" pOLED Main + 3.6" External Interactive Display',
            'camera': '50MP Main + 13MP Ultrawide, 32MP Front Camera',
            'battery': '4000 mAh, 45W Fast Charging',
            'os': 'Android 14 with My UX',
            'color': 'Peach Fuzz, Midnight Blue, Glacier Blue',
            'warranty': '1 Year Motorola Warranty',
            'accent': (251, 146, 60),
        },
        {
            'name': 'Xiaomi 14 Ultra',
            'brand': 'Xiaomi',
            'category': cat_map['Flagship Smartphones'],
            'price': Decimal('1099.00'),
            'discount_price': Decimal('1049.00'),
            'description': 'Leica-tuned optics meet a 6.73-inch QHD+ display and Snapdragon 8 Gen 3 muscle. Designed for speed, clarity, and premium mobile photography.',
            'stock': 16,
            'is_featured': True,
            'processor': 'Snapdragon 8 Gen 3',
            'ram': '16GB LPDDR5X',
            'storage': '512GB UFS 4.0',
            'display': '6.73" LTPO AMOLED 120Hz, 3200 nits peak',
            'camera': '50MP Leica Main + 50MP Telephoto + 50MP Ultra-wide + 32MP Front',
            'battery': '5300 mAh, 90W Fast Charging',
            'os': 'HyperOS based on Android 14',
            'color': 'Black, White, Titanium',
            'warranty': '1 Year Xiaomi Official Warranty',
            'accent': (14, 165, 233),
        },
        {
            'name': 'Vivo X100 Pro',
            'brand': 'Vivo',
            'category': cat_map['Flagship Smartphones'],
            'price': Decimal('949.00'),
            'discount_price': None,
            'description': 'A flagship imaging machine with ZEISS optics, cinematic color tuning, and high-end silicon battery technology for long, reliable all-day use.',
            'stock': 11,
            'is_featured': False,
            'processor': 'MediaTek Dimensity 9300',
            'ram': '12GB LPDDR5T',
            'storage': '512GB UFS 4.0',
            'display': '6.78" LTPO AMOLED 120Hz, 3000 nits peak',
            'camera': '50MP ZEISS Main + 50MP Telephoto + 50MP Ultrawide',
            'battery': '5400 mAh, 100W FlashCharge',
            'os': 'FuntouchOS 14 based on Android 14',
            'color': 'Brown, White, Black',
            'warranty': '1 Year Vivo Warranty',
            'accent': (217, 119, 6),
        },
        {
            'name': 'Redmi Note 13 Pro+',
            'brand': 'Xiaomi',
            'category': cat_map['Budget & Mid-Range'],
            'price': Decimal('449.00'),
            'discount_price': Decimal('399.00'),
            'description': 'Flagship-level camera and display performance at a mid-range price. With a 200MP main sensor, ultra-fast charging, and a vivid 120Hz AMOLED display.',
            'stock': 28,
            'is_featured': False,
            'processor': 'MediaTek Dimensity 7200-Ultra',
            'ram': '12GB',
            'storage': '256GB UFS 3.1',
            'display': '6.67" AMOLED 120Hz, Dolby Vision',
            'camera': '200MP Main + 8MP Ultrawide + 2MP Macro',
            'battery': '5000 mAh, 120W HyperCharge',
            'os': 'HyperOS based on Android 13',
            'color': 'Arctic White, Midnight Black, Fusion Purple',
            'warranty': '1 Year Xiaomi Official Warranty',
            'accent': (168, 85, 247),
        },
        {
            'name': 'Oppo Find N3 Flip',
            'brand': 'Oppo',
            'category': cat_map['Foldable & Flip Phones'],
            'price': Decimal('949.00'),
            'discount_price': Decimal('879.00'),
            'description': 'A stylish clamshell foldable with a vivid cover screen, premium camera setup, and a flexible hinge that feels polished and durable in hand.',
            'stock': 9,
            'is_featured': False,
            'processor': 'MediaTek Dimensity 9300',
            'ram': '12GB',
            'storage': '256GB UFS 4.0',
            'display': '6.8" AMOLED Main + 3.26" Cover Display',
            'camera': '50MP Main + 48MP Ultrawide + 32MP Front',
            'battery': '4300 mAh, 67W Fast Charging',
            'os': 'ColorOS 14 based on Android 14',
            'color': 'Cream Gold, Sleek Black, Moonlit Purple',
            'warranty': '1 Year Oppo Warranty',
            'accent': (234, 88, 12),
        },
    ]

    media_dir = os.path.join(os.path.dirname(__file__), 'media', 'products')

    for p_info in products_data:
        # Generate image
        slug_name = f"{p_info['brand'].lower()}_{p_info['name'].lower().replace(' ', '_').replace('(', '').replace(')', '').replace('+', 'plus')}.png"
        img_filepath = os.path.join(media_dir, slug_name)
        create_smartphone_image(img_filepath, p_info['brand'], p_info['name'], accent_color=p_info['accent'])

        rel_img_path = f"products/{slug_name}"

        product, created = Product.objects.get_or_create(
            name=p_info['name'],
            brand=p_info['brand'],
            defaults={
                'category': p_info['category'],
                'price': p_info['price'],
                'discount_price': p_info['discount_price'],
                'description': p_info['description'],
                'stock': p_info['stock'],
                'is_featured': p_info['is_featured'],
                'is_active': True,
                'image': rel_img_path,
                'processor': p_info['processor'],
                'ram': p_info['ram'],
                'storage': p_info['storage'],
                'display': p_info['display'],
                'camera': p_info['camera'],
                'battery': p_info['battery'],
                'os': p_info['os'],
                'color': p_info['color'],
                'warranty': p_info['warranty'],
            }
        )
        if created:
            InventoryLog.objects.create(
                product=product,
                change_type='Restock',
                quantity_change=product.stock,
                previous_stock=0,
                new_stock=product.stock,
                notes="Initial store catalog stocking",
                created_by=admin_user,
            )

    # 5. Create a demo completed order so Dashboard displays live sales & analytics immediately
    if not Order.objects.exists():
        demo_phone = Product.objects.filter(name='iPhone 15 Pro Max').first()
        if demo_phone:
            order = Order.objects.create(
                user=customer_user,
                full_name='John Doe',
                email='customer@example.com',
                phone='+1 (555) 019-2834',
                shipping_address='742 Evergreen Tech Way, Suite 400',
                city='San Francisco',
                state='CA',
                postal_code='94105',
                total_amount=demo_phone.get_effective_price,
                shipping_fee=Decimal('0.00'),
                status=Order.STATUS_CONFIRMED,
                notes='Deliver to reception desk please',
            )
            OrderItem.objects.create(
                order=order,
                product=demo_phone,
                product_name=f"{demo_phone.brand} {demo_phone.name}",
                price=demo_phone.get_effective_price,
                quantity=1,
                subtotal=demo_phone.get_effective_price,
            )
            Payment.objects.create(
                order=order,
                amount=order.total_amount,
                payment_method='Demo Card Payment (Credit / Debit)',
                payment_status=Payment.STATUS_COMPLETED,
            )
            print(f"Created sample confirmed order #{order.order_number} for customer")

    print("Database seeding completed successfully!")


if __name__ == '__main__':
    run()
