from django.test import TestCase

# Create your tests here.
import pytest
from decimal import Decimal
from rest_framework.test import APIClient
from users.models import User
from menu.models import Category, MenuItem
from Orders.models import Order


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def setup_data(db):
    customer = User.objects.create_user(
        username='cust1', email='c@test.com', password='Password123!', role='customer'
    )
    staff = User.objects.create_user(
        username='staff1', email='s@test.com', password='Password123!', role='staff'
    )
    manager = User.objects.create_user(
        username='mgr1', email='m@test.com', password='Password123!', role='manager'
    )
    cat = Category.objects.create(name='Main Course')
    biryani = MenuItem.objects.create(
        name='Hyderabadi Biryani', price=Decimal('250.00'), category=cat, is_available=True
    )
    sold_out_item = MenuItem.objects.create(
        name='Mango Lassi', price=Decimal('80.00'), category=cat, is_available=False
    )
    return {
        'customer': customer,
        'staff': staff,
        'manager': manager,
        'biryani': biryani,
        'sold_out': sold_out_item,
    }


def test_orphan_order_prevented_when_item_unavailable(api_client, setup_data):
    api_client.force_authenticate(user=setup_data['customer'])
    payload = {
        'items': [
            {'menu_item': setup_data['biryani'].id, 'quantity': 1},
            {'menu_item': setup_data['sold_out'].id, 'quantity': 1},
        ]
    }
    res = api_client.post('/api/orders/', payload, format='json')
    assert res.status_code == 400
    assert Order.objects.count() == 0  # Zero orphan orders created!


def test_rbac_customer_cannot_update_status_or_generate_bill(api_client, setup_data):
    api_client.force_authenticate(user=setup_data['customer'])
    order_res = api_client.post(
        '/api/orders/',
        {'items': [{'menu_item': setup_data['biryani'].id, 'quantity': 2}]},
        format='json',
    )
    assert order_res.status_code == 201
    order_id = order_res.data['id']

    # Customer blocked from updating status (403 Forbidden)
    status_res = api_client.patch(
        f'/api/orders/{order_id}/status/', {'status': 'preparing'}, format='json'
    )
    assert status_res.status_code == 403

    # Customer blocked from generating bill (403 Forbidden)
    bill_res = api_client.post(f'/api/orders/{order_id}/bill/')
    assert bill_res.status_code == 403


def test_full_order_lifecycle_and_gst_billing(api_client, setup_data):
    # 1. Customer places order for 2x Biryani (2 * 250 = 500.00)
    api_client.force_authenticate(user=setup_data['customer'])
    order_res = api_client.post(
        '/api/orders/',
        {'items': [{'menu_item': setup_data['biryani'].id, 'quantity': 2}]},
        format='json',
    )
    order_id = order_res.data['id']

    # 2. Staff cannot skip pending -> delivered directly
    api_client.force_authenticate(user=setup_data['staff'])
    bad_transition = api_client.patch(
        f'/api/orders/{order_id}/status/', {'status': 'delivered'}, format='json'
    )
    assert bad_transition.status_code == 400

    # 3. Valid state transitions: pending -> preparing -> ready -> delivered
    for next_state in ['preparing', 'ready', 'delivered']:
        r = api_client.patch(
            f'/api/orders/{order_id}/status/', {'status': next_state}, format='json'
        )
        assert r.status_code == 200

    # 4. Manager generates 18% GST bill (500 + 90 = 590.00)
    api_client.force_authenticate(user=setup_data['manager'])
    bill_res = api_client.post(f'/api/orders/{order_id}/bill/')
    assert bill_res.status_code == 201
    assert Decimal(bill_res.data['total_amount']) == Decimal('500.00')
    assert Decimal(bill_res.data['tax']) == Decimal('90.00')
    assert Decimal(bill_res.data['grand_total']) == Decimal('590.00')