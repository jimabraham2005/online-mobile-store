# pyright: reportAttributeAccessIssue=none, reportGeneralTypeIssues=none
# type: ignore
import sys
from pathlib import Path

# Ensure apps directory is on sys.path for test runner and language servers
_APPS_DIR = Path(__file__).resolve().parent.parent / 'apps'
if str(_APPS_DIR) not in sys.path:
    sys.path.insert(0, str(_APPS_DIR))


from decimal import Decimal
from unittest.mock import patch
from django.db import IntegrityError
from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from products.models import Category, Product, Wishlist
from cart.models import Cart, CartItem
from orders.models import Order, OrderItem
from payments.models import Payment
from dashboard.models import InventoryLog


class OnlineMobileStoreTests(TestCase):
    def setUp(self):
        self.client = Client()

        # Users
        self.admin = User.objects.create_superuser(
            username='test_admin', password='adminpassword', email='admin@test.com'
        )
        self.customer = User.objects.create_user(
            username='test_customer', password='customerpassword', email='customer@test.com'
        )

        # Category & Products
        self.category = Category.objects.create(name='Flagships', slug='flagships', is_active=True)
        self.phone1 = Product.objects.create(
            name='TestPhone Ultra',
            brand='Samsung',
            category=self.category,
            price=Decimal('1000.00'),
            discount_price=Decimal('900.00'),
            stock=10,
            description='Awesome flagship test phone',
            is_active=True,
            is_featured=True,
        )
        self.phone_low = Product.objects.create(
            name='LowStock Phone',
            brand='Apple',
            category=self.category,
            price=Decimal('800.00'),
            stock=2,
            description='Low stock device',
            is_active=True,
        )

    def test_customer_registration_and_login(self):
        """Test registration and profile creation."""
        response = self.client.post(reverse('accounts:register'), {
            'username': 'newuser',
            'email': 'newuser@test.com',
            'first_name': 'New',
            'last_name': 'User',
            'password': 'Password123',
            'confirm_password': 'Password123',
            'phone': '1234567890',
            'address': '123 Test St',
            'city': 'TestCity',
            'state': 'TS',
            'postal_code': '12345',
        }, follow=True)
        self.assertEqual(response.status_code, 200)
        user = User.objects.filter(username='newuser').first()
        self.assertIsNotNone(user)
        user.profile.refresh_from_db()
        self.assertEqual(user.profile.phone, '1234567890')

    def test_duplicate_username_registration_is_rejected_cleanly(self):
        """Database unique-constraint races should be surfaced as a form error, not a 500."""
        with patch('accounts.forms.CustomerRegistrationForm.is_valid', return_value=True), \
             patch('accounts.forms.CustomerRegistrationForm.save', side_effect=IntegrityError('UNIQUE constraint failed: auth_user.username')):
            response = self.client.post(reverse('accounts:register'), {
                'username': 'test_customer',
                'email': 'another@test.com',
                'first_name': 'Another',
                'last_name': 'Customer',
                'password': 'password123',
                'confirm_password': 'password123',
                'phone': '1234567890',
                'address': '123 Test St',
                'city': 'TestCity',
                'state': 'TS',
                'postal_code': '12345',
            }, follow=True)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'A user with this username already exists.')
        self.assertEqual(User.objects.filter(username='test_customer').count(), 1)

    def test_product_browsing_and_search(self):
        """Test browsing and searching."""
        # Catalog list
        response = self.client.get(reverse('products:product_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'TestPhone Ultra')

        # Filter by brand
        response = self.client.get(reverse('products:product_list') + '?brand=Samsung')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'TestPhone Ultra')

        # Search query
        response = self.client.get(reverse('products:search') + '?q=Ultra')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'TestPhone Ultra')

        # Product Detail
        response = self.client.get(self.phone1.get_absolute_url())
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, '₹900.00')

    def test_brand_boxes_filtering(self):
        """Test brand boxes filtering, multi-brand selection, and brands_data in context."""
        url = reverse('products:product_list')

        # Single brand: Samsung
        res_samsung = self.client.get(url, {'brand': ['Samsung']})
        self.assertEqual(res_samsung.status_code, 200)
        self.assertContains(res_samsung, 'TestPhone Ultra')
        self.assertNotContains(res_samsung, 'LowStock Phone')
        self.assertIn('brands_data', res_samsung.context)
        samsung_item = next(b for b in res_samsung.context['brands_data'] if b['name'] == 'Samsung')
        self.assertTrue(samsung_item['is_selected'])
        self.assertEqual(samsung_item['count'], 1)
        self.assertContains(res_samsung, 'onchange="this.form.submit()"')

        # Single brand: Apple
        res_apple = self.client.get(url, {'brand': ['Apple']})
        self.assertEqual(res_apple.status_code, 200)
        self.assertContains(res_apple, 'LowStock Phone')
        self.assertNotContains(res_apple, 'TestPhone Ultra')

        # Multiple brands: Apple and Samsung
        res_multi = self.client.get(f"{url}?brand=Apple&brand=Samsung")
        self.assertEqual(res_multi.status_code, 200)
        self.assertContains(res_multi, 'TestPhone Ultra')
        self.assertContains(res_multi, 'LowStock Phone')
        self.assertEqual(set(res_multi.context['selected_brands']), {'Apple', 'Samsung'})

        # Empty/whitespace brand parameter should be sanitized and not filter everything out
        res_empty = self.client.get(f"{url}?brand=&brand=   ")
        self.assertEqual(res_empty.status_code, 200)
        self.assertContains(res_empty, 'TestPhone Ultra')
        self.assertContains(res_empty, 'LowStock Phone')

    def test_cart_operations_and_stock_limits(self):
        """Test adding to cart and bounds checking."""
        self.client.login(username='test_customer', password='customerpassword')

        # Add 1 unit
        response = self.client.post(reverse('cart:add_to_cart', kwargs={'product_id': self.phone1.id}), {
            'quantity': 1,
        }, follow=True)
        self.assertEqual(response.status_code, 200)

        cart = Cart.objects.get(user=self.customer)
        self.assertEqual(cart.get_total_quantity, 1)
        self.assertEqual(cart.get_subtotal, Decimal('900.00'))

        # Exceed stock limit
        item = cart.items.first()
        response = self.client.post(reverse('cart:update_cart_item', kwargs={'item_id': item.id}), {
            'quantity': 50,
        }, follow=True)
        item.refresh_from_db()
        self.assertEqual(item.quantity, 10)  # Capped at stock = 10

    def test_checkout_and_payment_workflow(self):
        """Test entire customer checkout and payment simulation."""
        self.client.login(username='test_customer', password='customerpassword')

        # Put item in cart
        self.client.post(reverse('cart:add_to_cart', kwargs={'product_id': self.phone1.id}), {'quantity': 2})

        # Submit checkout form with Cash on Delivery
        response = self.client.post(reverse('orders:checkout'), {
            'full_name': 'Test Customer',
            'email': 'customer@test.com',
            'phone': '555-0101',
            'shipping_address': '456 Market St',
            'city': 'San Francisco',
            'state': 'CA',
            'postal_code': '94105',
            'payment_method': Payment.METHOD_COD,
        }, follow=True)

        self.assertEqual(response.status_code, 200)
        order = Order.objects.filter(user=self.customer).first()
        self.assertIsNotNone(order)
        self.assertEqual(order.status, Order.STATUS_CONFIRMED)
        self.assertEqual(order.total_amount, Decimal('1949.00'))

        # Stock should be deducted
        self.phone1.refresh_from_db()
        self.assertEqual(self.phone1.stock, 8)  # 10 - 2 = 8

        # Inventory log created
        log = InventoryLog.objects.filter(product=self.phone1, change_type='Order Deduction').first()
        self.assertIsNotNone(log)
        self.assertEqual(log.quantity_change, -2)

    def test_multicustomer_stock_reduction_and_no_stock_display(self):
        """
        When customer 1 buys a phone:
        1. If phone had 1 unit in stock, stock reduces to 0.
        2. When customer 2 logs in, 'No Stock' is shown across catalog, detail, and home.
        3. Customer 2 cannot add the out-of-stock phone to cart.
        """
        # Create a single-stock product
        single_phone = Product.objects.create(
            name='Exclusive Edition Phone',
            brand='OnePlus',
            category=self.category,
            price=Decimal('700.00'),
            stock=1,
            description='Only one piece made',
            is_active=True,
            is_featured=True,
        )

        customer2 = User.objects.create_user(
            username='test_customer2', password='customer2password', email='customer2@test.com'
        )

        # Customer 1 buys the single-stock phone
        self.client.login(username='test_customer', password='customerpassword')
        self.client.post(reverse('cart:add_to_cart', kwargs={'product_id': single_phone.id}), {'quantity': 1})
        self.client.post(reverse('orders:checkout'), {
            'full_name': 'Customer One',
            'email': 'customer@test.com',
            'phone': '111-222-3333',
            'shipping_address': '101 First Ave',
            'city': 'San Jose',
            'state': 'CA',
            'postal_code': '95112',
            'payment_method': Payment.METHOD_COD,
        }, follow=True)

        # Verify stock reduced to 0
        single_phone.refresh_from_db()
        self.assertEqual(single_phone.stock, 0)
        self.assertFalse(single_phone.is_in_stock)

        # Customer 1 logs out
        self.client.logout()

        # Customer 2 logs in
        login_res = self.client.post(reverse('accounts:login'), {
            'username': 'test_customer2',
            'password': 'customer2password',
        }, follow=True)
        self.assertEqual(login_res.status_code, 200)

        # Customer 2 views Home page - should show "No Stock"
        home_res = self.client.get(reverse('products:home'))
        self.assertEqual(home_res.status_code, 200)
        self.assertContains(home_res, 'No Stock')

        # Customer 2 views Product List - should show "No Stock"
        list_res = self.client.get(reverse('products:product_list'))
        self.assertEqual(list_res.status_code, 200)
        self.assertContains(list_res, 'No Stock')

        # Customer 2 views Product Detail - should show "No Stock Available"
        detail_res = self.client.get(single_phone.get_absolute_url())
        self.assertEqual(detail_res.status_code, 200)
        self.assertContains(detail_res, 'No Stock Available')

        # Customer 2 tries to add out-of-stock phone to cart - should be rejected
        add_res = self.client.post(
            reverse('cart:add_to_cart', kwargs={'product_id': single_phone.id}),
            {'quantity': 1},
            follow=True
        )
        self.assertContains(add_res, 'no stock available')

    def test_multicustomer_stock_reduction_syncs_existing_cart_on_login(self):
        """
        If customer 2 had the item in cart prior to customer 1 purchasing the last stock:
        When customer 2 logs in, cart is automatically synced, removing the out-of-stock item
        and informing customer 2.
        """
        limited_phone = Product.objects.create(
            name='Rare Limited Phone',
            brand='Sony',
            category=self.category,
            price=Decimal('1200.00'),
            stock=1,
            description='Rare edition',
            is_active=True,
        )

        customer2 = User.objects.create_user(
            username='test_customer_sync', password='password123', email='sync@test.com'
        )

        # Customer 2 logs in and puts the phone in cart
        self.client.login(username='test_customer_sync', password='password123')
        self.client.post(reverse('cart:add_to_cart', kwargs={'product_id': limited_phone.id}), {'quantity': 1})
        c2_cart = Cart.objects.get(user=customer2)
        self.assertEqual(c2_cart.items.count(), 1)
        self.client.logout()

        # Customer 1 logs in and buys that last unit
        self.client.login(username='test_customer', password='customerpassword')
        self.client.post(reverse('cart:add_to_cart', kwargs={'product_id': limited_phone.id}), {'quantity': 1})
        self.client.post(reverse('orders:checkout'), {
            'full_name': 'Buyer One',
            'email': 'customer@test.com',
            'phone': '111-222-3333',
            'shipping_address': '101 First Ave',
            'city': 'San Jose',
            'state': 'CA',
            'postal_code': '95112',
            'payment_method': Payment.METHOD_COD,
        }, follow=True)

        limited_phone.refresh_from_db()
        self.assertEqual(limited_phone.stock, 0)
        self.client.logout()

        # Customer 2 logs back in: cart must automatically sync and remove the out of stock item
        login_res = self.client.post(reverse('accounts:login'), {
            'username': 'test_customer_sync',
            'password': 'password123',
        }, follow=True)
        self.assertEqual(login_res.status_code, 200)
        self.assertContains(login_res, 'no stock available and was removed from your cart')

        # Verify customer 2's cart is now empty
        c2_cart.refresh_from_db()
        self.assertEqual(c2_cart.items.count(), 0)

    def test_online_payment_deducts_stock_at_checkout_and_prevents_double_deduction(self):
        """
        Placing an order with simulated online payment (Card/UPI) deducts stock immediately at checkout,
        and completing payment simulation does not deduct stock a second time.
        """
        self.client.login(username='test_customer', password='customerpassword')
        self.client.post(reverse('cart:add_to_cart', kwargs={'product_id': self.phone_low.id}), {'quantity': 1})
        initial_stock = self.phone_low.stock  # 2

        # Checkout with Demo Card Payment
        response = self.client.post(reverse('orders:checkout'), {
            'full_name': 'Online Card Buyer',
            'email': 'customer@test.com',
            'phone': '555-9999',
            'shipping_address': '789 Pine St',
            'city': 'Seattle',
            'state': 'WA',
            'postal_code': '98101',
            'payment_method': Payment.METHOD_CARD,
        })
        self.assertEqual(response.status_code, 302)

        # Stock must be deducted immediately upon checkout
        self.phone_low.refresh_from_db()
        self.assertEqual(self.phone_low.stock, initial_stock - 1)  # 1

        order = Order.objects.filter(user=self.customer).first()
        self.assertEqual(order.status, Order.STATUS_PENDING)

        # Simulate Payment Success
        sim_res = self.client.post(
            reverse('payments:process_payment', kwargs={'order_number': order.order_number}),
            {'action': 'simulate_success'},
            follow=True
        )
        self.assertEqual(sim_res.status_code, 200)
        order.refresh_from_db()
        self.assertEqual(order.status, Order.STATUS_CONFIRMED)

        # Stock must NOT be deducted a second time
        self.phone_low.refresh_from_db()
        self.assertEqual(self.phone_low.stock, initial_stock - 1)  # Still 1

    def test_admin_dashboard_access_security(self):
        """Customers must NOT access admin dashboard, only staff."""
        # Non-logged in access redirects to login
        response = self.client.get(reverse('dashboard:home'))
        self.assertEqual(response.status_code, 302)

        # Regular customer access is redirected / forbidden
        self.client.login(username='test_customer', password='customerpassword')
        response = self.client.get(reverse('dashboard:home'))
        self.assertEqual(response.status_code, 302)

        # Admin access is permitted
        self.client.login(username='test_admin', password='adminpassword')
        response = self.client.get(reverse('dashboard:home'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Store Dashboard')

    def test_admin_inventory_restock(self):
        """Test admin can restock smartphone."""
        self.client.login(username='test_admin', password='adminpassword')
        response = self.client.post(reverse('dashboard:restock_product', kwargs={'product_id': self.phone_low.id}), {
            'quantity': 15,
            'notes': 'Restocked via batch 101',
        }, follow=True)
        self.assertEqual(response.status_code, 200)
        self.phone_low.refresh_from_db()
        self.assertEqual(self.phone_low.stock, 17)  # 2 + 15 = 17

    def test_unauthenticated_user_cannot_add_to_cart_or_view_cart(self):
        """Unauthenticated guests must NOT be able to add items to cart or view cart."""
        # 1. Standard POST to add to cart without login
        response = self.client.post(reverse('cart:add_to_cart', kwargs={'product_id': self.phone1.id}), {
            'quantity': 1,
        })
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse('accounts:login'), response.url)
        # Verify no cart item created
        self.assertEqual(CartItem.objects.count(), 0)

        # 2. AJAX POST to add to cart without login
        ajax_response = self.client.post(
            reverse('cart:add_to_cart', kwargs={'product_id': self.phone1.id}),
            {'quantity': 1},
            HTTP_X_REQUESTED_WITH='XMLHttpRequest'
        )
        self.assertEqual(ajax_response.status_code, 401)
        data = ajax_response.json()
        self.assertEqual(data.get('status'), 'login_required')
        self.assertIn(reverse('accounts:login'), data.get('login_url'))
        self.assertEqual(CartItem.objects.count(), 0)

        # 3. Viewing cart without login redirects to login
        cart_view_response = self.client.get(reverse('cart:cart_detail'))
        self.assertEqual(cart_view_response.status_code, 302)
        self.assertIn(reverse('accounts:login'), cart_view_response.url)

    def test_unauthenticated_user_cannot_add_to_wishlist_or_view_wishlist(self):
        """Unauthenticated guests must NOT be able to add to wishlist or view wishlist."""
        # 1. Standard POST to toggle wishlist without login
        response = self.client.post(reverse('products:toggle_wishlist', kwargs={'product_id': self.phone1.id}))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse('accounts:login'), response.url)
        self.assertEqual(Wishlist.objects.count(), 0)

        # 2. AJAX POST to toggle wishlist without login
        ajax_response = self.client.post(
            reverse('products:toggle_wishlist', kwargs={'product_id': self.phone1.id}),
            HTTP_X_REQUESTED_WITH='XMLHttpRequest'
        )
        self.assertEqual(ajax_response.status_code, 401)
        data = ajax_response.json()
        self.assertEqual(data.get('status'), 'login_required')
        self.assertIn(reverse('accounts:login'), data.get('login_url'))
        self.assertEqual(Wishlist.objects.count(), 0)

        # 3. Viewing wishlist without login redirects to login
        wishlist_view_response = self.client.get(reverse('products:wishlist'))
        self.assertEqual(wishlist_view_response.status_code, 302)
        self.assertIn(reverse('accounts:login'), wishlist_view_response.url)

    def test_authenticated_user_wishlist_workflow(self):
        """Logged-in customer can toggle, add, view, and remove items from wishlist."""
        self.client.login(username='test_customer', password='customerpassword')

        # 1. Toggle to add
        response = self.client.post(
            reverse('products:toggle_wishlist', kwargs={'product_id': self.phone1.id}),
            follow=True
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(Wishlist.objects.filter(user=self.customer, product=self.phone1).exists())
        self.assertEqual(Wishlist.objects.filter(user=self.customer).count(), 1)

        # 2. View wishlist page
        wishlist_page = self.client.get(reverse('products:wishlist'))
        self.assertEqual(wishlist_page.status_code, 200)
        self.assertContains(wishlist_page, 'TestPhone Ultra')
        self.assertContains(wishlist_page, 'My Saved Wishlist')

        # 3. Toggle again to remove
        response = self.client.post(
            reverse('products:toggle_wishlist', kwargs={'product_id': self.phone1.id}),
            follow=True
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Wishlist.objects.filter(user=self.customer, product=self.phone1).exists())
        self.assertEqual(Wishlist.objects.filter(user=self.customer).count(), 0)

        # 4. Add via add_to_wishlist view
        response = self.client.post(
            reverse('products:add_to_wishlist', kwargs={'product_id': self.phone1.id}),
            follow=True
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(Wishlist.objects.filter(user=self.customer, product=self.phone1).exists())

        # 5. Remove via remove_from_wishlist view
        response = self.client.post(
            reverse('products:remove_from_wishlist', kwargs={'product_id': self.phone1.id}),
            follow=True
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Wishlist.objects.filter(user=self.customer, product=self.phone1).exists())

    def test_order_management_access_and_filters(self):
        """Test Order Management access control, order listing, and filtering."""
        # Unauthenticated or normal customer should not access admin orders
        self.client.force_login(self.customer)
        response = self.client.get(reverse('dashboard:orders'))
        self.assertIn(response.status_code, [302, 403])

        # Staff admin can access order management
        self.client.force_login(self.admin)
        response = self.client.get(reverse('dashboard:orders'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Order Management')

        # Create an order and verify it appears in admin orders
        order = Order.objects.create(
            user=self.customer,
            order_number='ORD-TEST-MGMT-001',
            full_name='Test Buyer',
            email='customer@test.com',
            phone='9876543210',
            shipping_address='123 Test St',
            city='Bangalore',
            state='Karnataka',
            postal_code='560001',
            total_amount=Decimal('900.00'),
            status='Pending'
        )
        response = self.client.get(reverse('dashboard:orders'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'ORD-TEST-MGMT-001')
        self.assertContains(response, 'Test Buyer')

        # Test search filter
        response = self.client.get(reverse('dashboard:orders') + '?q=ORD-TEST-MGMT-001')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'ORD-TEST-MGMT-001')

    def test_customer_management_access_and_search(self):
        """Test Customer Management access control, user directory, and search."""
        # Regular customer blocked
        self.client.force_login(self.customer)
        response = self.client.get(reverse('dashboard:customers'))
        self.assertIn(response.status_code, [302, 403])

        # Staff admin can access customer management
        self.client.force_login(self.admin)
        response = self.client.get(reverse('dashboard:customers'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Customer Management')
        self.assertContains(response, 'test_customer')

        # Test customer search
        response = self.client.get(reverse('dashboard:customers') + '?q=test_customer')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'test_customer')

    def test_admin_navigation_options_present(self):
        """Test that Order Management and Customer Management options appear in nav and dashboard."""
        self.client.force_login(self.admin)

        # Check storefront navbar contains management links in user dropdown
        store_response = self.client.get(reverse('products:home'))
        self.assertEqual(store_response.status_code, 200)
        self.assertContains(store_response, reverse('dashboard:orders'))
        self.assertContains(store_response, reverse('dashboard:customers'))
        self.assertContains(store_response, 'Order Management')
        self.assertContains(store_response, 'Customer Management')

        # Check admin dashboard page contains quick action navigation tiles
        dash_response = self.client.get(reverse('dashboard:home'))
        self.assertEqual(dash_response.status_code, 200)
        self.assertContains(dash_response, reverse('dashboard:orders'))
        self.assertContains(dash_response, reverse('dashboard:customers'))
        self.assertContains(dash_response, 'Order Management')
        self.assertContains(dash_response, 'Customer Management')
