# Python Order Tracker (TDD)

A Flask-based order tracking application built using Test-Driven Development (TDD) methodology. This project demonstrates the **Red → Green → Refactor** cycle for building reliable backend services.

![Screenshot of web application frontend](https://github.com/user-attachments/assets/375894d2-6b0b-43a6-aca9-e0e8cc52d20a)

## Features

- **Order Management**: Add, retrieve, update, and list customer orders
- **Status Tracking**: Track order statuses (pending, shipped, delivered, etc.)
- **RESTful API**: Full REST API for order operations
- **In-Memory Storage**: Simple storage implementation for development
- **Web Interface**: Basic frontend for interacting with orders
- **Comprehensive Tests**: Unit tests and API integration tests

## Project Structure

```
python-order-tracker-tdd/
├── README.md
├── LICENSE.txt
├── CODEOWNERS
└── starter/
    ├── backend/
    │   ├── __init__.py
    │   ├── app.py              # Flask application and API endpoints
    │   ├── order_tracker.py    # Core business logic
    │   ├── in_memory_storage.py # Storage implementation
    │   ├── requirements.txt
    │   └── tests/
    │       ├── __init__.py
    │       ├── test_order_tracker.py  # Unit tests
    │       └── test_api.py            # API integration tests
    ├── frontend/
    │   ├── index.html
    │   ├── css/
    │   │   └── style.css
    │   └── js/
    │       └── script.js
    ├── pytest.ini
    └── README.md
```

## Requirements

- Python 3.8+
- Flask 3.1.2
- pytest 8.4.1

## Installation

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd python-order-tracker-tdd
   ```

2. Create and activate a virtual environment:
   ```bash
   # macOS/Linux
   python -m venv venv
   source venv/bin/activate

   # Windows
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

3. Install dependencies:
   ```bash
   cd starter/backend
   pip install -r requirements.txt
   ```

## Running the Application

From the `starter` directory:

```bash
python -m backend.app
```

The application will be available at `http://127.0.0.1:5000/`

## Running Tests

From the `starter` directory:

```bash
# Run all tests
pytest

# Run unit tests only
pytest backend/tests/test_order_tracker.py

# Run API tests only
pytest backend/tests/test_api.py

# Run with verbose output
pytest -v
```

## API Reference

### Create Order
```
POST /api/orders
Content-Type: application/json

{
    "order_id": "ORD001",
    "item_name": "Laptop",
    "quantity": 1,
    "customer_id": "CUST001",
    "status": "pending"  // optional, defaults to "pending"
}

Response: 201 Created
```

### Get Order
```
GET /api/orders/{order_id}

Response: 200 OK | 404 Not Found
```

### Update Order Status
```
PUT /api/orders/{order_id}/status
Content-Type: application/json

{
    "new_status": "shipped"
}

Response: 200 OK
```

### List All Orders
```
GET /api/orders

Response: 200 OK
```

### List Orders by Status
```
GET /api/orders?status=pending

Response: 200 OK
```

## TDD Workflow Guide

This project is designed for learning Test-Driven Development. Follow the **Red → Green → Refactor** cycle:

### The TDD Cycle

1. **RED**: Write a failing test that defines expected behavior
2. **GREEN**: Write the minimum code to make the test pass
3. **REFACTOR**: Improve the code while keeping tests passing

### Part 1: Unit Testing the OrderTracker

Build the `OrderTracker` class one test at a time in `backend/tests/test_order_tracker.py`.

**Cycle 1: Adding a Basic Order**

1. Write the test:
   ```python
   def test_add_order_successfully(order_tracker, mock_storage):
       """Tests adding a new order with default 'pending' status."""
       order_tracker.add_order("ORD001", "Laptop", 1, "CUST001")
       mock_storage.save_order.assert_called_once()
   ```

2. Run to see it fail:
   ```bash
   pytest backend/tests/test_order_tracker.py
   ```

3. Implement the minimum code in `order_tracker.py`:
   ```python
   def add_order(self, order_id: str, item_name: str, quantity: int, customer_id: str, status: str = "pending"):
       order = {
           "order_id": order_id,
           "item_name": item_name,
           "quantity": quantity,
           "customer_id": customer_id,
           "status": status
       }
       self.storage.save_order(order_id, order)
   ```

4. Run tests again to see them pass

**Cycle 2: Preventing Duplicate Orders**

1. Write the test:
   ```python
   def test_add_order_raises_error_if_exists(order_tracker, mock_storage):
       """Tests that adding an order with a duplicate ID raises a ValueError."""
       mock_storage.get_order.return_value = {"order_id": "ORD_EXISTING"}

       with pytest.raises(ValueError, match="Order with ID 'ORD_EXISTING' already exists."):
           order_tracker.add_order("ORD_EXISTING", "New Item", 1, "CUST001")
   ```

2. Run to see it fail

3. Update `add_order` to include validation:
   ```python
   def add_order(self, order_id: str, item_name: str, quantity: int, customer_id: str, status: str = "pending"):
       if self.storage.get_order(order_id):
           raise ValueError(f"Order with ID '{order_id}' already exists.")

       order = {
           "order_id": order_id,
           "item_name": item_name,
           "quantity": quantity,
           "customer_id": customer_id,
           "status": status
       }
       self.storage.save_order(order_id, order)
   ```

4. Run tests to verify all pass

**Continue with remaining methods:**

- `get_order_by_id` - Fetch orders, handle non-existent IDs
- `update_order_status` - Change status, handle missing orders
- `list_all_orders` - Return all current orders
- `list_orders_by_status` - Filter orders by status

### Part 2: Building the API

Once unit tests pass, implement the API endpoints in `backend/app.py`:

1. Run API tests to see them fail:
   ```bash
   pytest backend/tests/test_api.py
   ```

2. Implement each endpoint to make tests pass

3. Run the full test suite:
   ```bash
   pytest
   ```

### Part 3: Manual Testing

1. Start the Flask server:
   ```bash
   python -m backend.app
   ```

2. Open `http://127.0.0.1:5000/` in your browser

3. Test the application:
   - Add orders using the form
   - View all orders
   - Update order statuses
   - Filter orders by status

## Core Components

### OrderTracker

The `OrderTracker` class (`backend/order_tracker.py`) contains the core business logic:

| Method | Description |
|--------|-------------|
| `add_order()` | Create a new order with validation |
| `get_order_by_id()` | Retrieve an order by its ID |
| `update_order_status()` | Change an order's status |
| `list_all_orders()` | Get all orders |
| `list_orders_by_status()` | Filter orders by status |

### InMemoryStorage

The `InMemoryStorage` class (`backend/in_memory_storage.py`) provides a simple storage implementation using a Python dictionary. Data is not persisted between application restarts.

## License

See [LICENSE.txt](LICENSE.txt) for details.
