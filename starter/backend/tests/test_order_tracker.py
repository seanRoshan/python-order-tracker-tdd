import pytest
from unittest.mock import Mock
from ..order_tracker import OrderTracker

# --- Fixtures for Unit Tests ---

@pytest.fixture
def mock_storage():
    """
    Provides a mock storage object for tests.
    This mock will be configured to simulate various storage behaviors.
    """
    mock = Mock()
    # By default, mock get_order to return None (no order found)
    mock.get_order.return_value = None
    # By default, mock get_all_orders to return an empty dict
    mock.get_all_orders.return_value = {}
    return mock

@pytest.fixture
def order_tracker(mock_storage):
    """
    Provides an OrderTracker instance initialized with the mock_storage.
    """
    return OrderTracker(mock_storage)

#
# --- Unit Tests for OrderTracker ---
#

# Tests for add_order
def test_add_order_successfully(order_tracker, mock_storage):
    """Tests adding a new order with default 'pending' status."""
    order_tracker.add_order("ORD001", "Laptop", 1, "CUST001")
    mock_storage.save_order.assert_called_once()


def test_add_order_raises_error_if_exists(order_tracker, mock_storage):
    """Tests that adding an order with a duplicate ID raises a ValueError."""
    mock_storage.get_order.return_value = {"order_id": "ORD_EXISTING"}

    with pytest.raises(ValueError, match="Order with ID 'ORD_EXISTING' already exists."):
        order_tracker.add_order("ORD_EXISTING", "New Item", 1, "CUST001")


def test_add_order_with_custom_status(order_tracker, mock_storage):
    """Tests adding an order with a custom status."""
    order_tracker.add_order("ORD002", "Phone", 2, "CUST002", status="shipped")

    call_args = mock_storage.save_order.call_args
    saved_order = call_args[0][1]
    assert saved_order["status"] == "shipped"


# Tests for get_order_by_id
def test_get_order_by_id_success(order_tracker, mock_storage):
    """Tests fetching an existing order by its ID."""
    expected_order = {
        "order_id": "ORD001",
        "item_name": "Laptop",
        "quantity": 1,
        "customer_id": "CUST001",
        "status": "pending"
    }
    mock_storage.get_order.return_value = expected_order

    result = order_tracker.get_order_by_id("ORD001")

    assert result == expected_order
    mock_storage.get_order.assert_called_with("ORD001")


def test_get_order_by_id_not_found(order_tracker, mock_storage):
    """Tests that fetching a non-existent order raises ValueError."""
    mock_storage.get_order.return_value = None

    with pytest.raises(ValueError, match="Order with ID 'NONEXISTENT' not found."):
        order_tracker.get_order_by_id("NONEXISTENT")


# Tests for update_order_status
def test_update_order_status_success(order_tracker, mock_storage):
    """Tests updating an order's status successfully."""
    existing_order = {
        "order_id": "ORD001",
        "item_name": "Laptop",
        "quantity": 1,
        "customer_id": "CUST001",
        "status": "pending"
    }
    mock_storage.get_order.return_value = existing_order

    result = order_tracker.update_order_status("ORD001", "shipped")

    assert result["status"] == "shipped"
    mock_storage.save_order.assert_called_once()


def test_update_order_status_not_found(order_tracker, mock_storage):
    """Tests that updating a non-existent order raises ValueError."""
    mock_storage.get_order.return_value = None

    with pytest.raises(ValueError, match="Order with ID 'NONEXISTENT' not found."):
        order_tracker.update_order_status("NONEXISTENT", "shipped")


# Tests for list_all_orders
def test_list_all_orders_empty(order_tracker, mock_storage):
    """Tests listing all orders when none exist."""
    mock_storage.get_all_orders.return_value = {}

    result = order_tracker.list_all_orders()

    assert result == []


def test_list_all_orders_with_data(order_tracker, mock_storage):
    """Tests listing all orders when multiple orders exist."""
    orders = {
        "ORD001": {"order_id": "ORD001", "item_name": "Laptop", "status": "pending"},
        "ORD002": {"order_id": "ORD002", "item_name": "Phone", "status": "shipped"}
    }
    mock_storage.get_all_orders.return_value = orders

    result = order_tracker.list_all_orders()

    assert len(result) == 2


# Tests for list_orders_by_status
def test_list_orders_by_status_matching(order_tracker, mock_storage):
    """Tests filtering orders by status with matching results."""
    orders = {
        "ORD001": {"order_id": "ORD001", "item_name": "Laptop", "status": "pending"},
        "ORD002": {"order_id": "ORD002", "item_name": "Phone", "status": "shipped"},
        "ORD003": {"order_id": "ORD003", "item_name": "Tablet", "status": "pending"}
    }
    mock_storage.get_all_orders.return_value = orders

    result = order_tracker.list_orders_by_status("pending")

    assert len(result) == 2
    assert all(order["status"] == "pending" for order in result)


def test_list_orders_by_status_no_matches(order_tracker, mock_storage):
    """Tests filtering orders by status with no matching results."""
    orders = {
        "ORD001": {"order_id": "ORD001", "item_name": "Laptop", "status": "pending"},
        "ORD002": {"order_id": "ORD002", "item_name": "Phone", "status": "shipped"}
    }
    mock_storage.get_all_orders.return_value = orders

    result = order_tracker.list_orders_by_status("delivered")

    assert result == []
