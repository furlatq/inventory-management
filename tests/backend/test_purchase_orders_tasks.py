"""
Tests for purchase order and task API endpoints.
"""
import pytest

import main


@pytest.fixture(autouse=True)
def reset_in_memory_state():
    """These endpoints mutate module-level lists; restore them so tests stay independent."""
    saved_purchase_orders = list(main.purchase_orders)
    saved_tasks = list(main.tasks)
    yield
    main.purchase_orders[:] = saved_purchase_orders
    main.tasks[:] = saved_tasks


@pytest.fixture
def po_payload():
    return {
        "backlog_item_id": "1",
        "supplier_name": "Industrial Supply Co",
        "quantity": 350,
        "unit_cost": 12.5,
        "expected_delivery_date": "2026-12-15",
        "notes": "Rush order",
    }


@pytest.fixture
def task_payload():
    return {"title": "Review shortages", "priority": "high", "dueDate": "2026-12-10"}


class TestPurchaseOrderEndpoints:
    """Test suite for purchase order endpoints."""

    def test_create_purchase_order(self, client, po_payload):
        """Test creating a purchase order for a backlog item."""
        response = client.post("/api/purchase-orders", json=po_payload)
        assert response.status_code == 200

        po = response.json()
        assert po["id"].startswith("PO-")
        assert po["backlog_item_id"] == "1"
        assert po["status"] == "pending"
        assert po["quantity"] == 350
        assert abs(po["unit_cost"] - 12.5) < 0.01
        assert "-" in po["created_date"]

    def test_create_duplicate_purchase_order(self, client, po_payload):
        """Test that a second PO for the same backlog item is rejected."""
        client.post("/api/purchase-orders", json=po_payload)
        response = client.post("/api/purchase-orders", json=po_payload)
        assert response.status_code == 400
        assert "already exists" in response.json()["detail"].lower()

    def test_create_purchase_order_unknown_backlog_item(self, client, po_payload):
        """Test creating a PO for a backlog item that doesn't exist."""
        response = client.post("/api/purchase-orders", json={**po_payload, "backlog_item_id": "nonexistent-999"})
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()

    def test_create_purchase_order_missing_fields(self, client):
        """Test validation of the request body."""
        response = client.post("/api/purchase-orders", json={"backlog_item_id": "1"})
        assert response.status_code == 422

    def test_get_purchase_order_by_backlog_item(self, client, po_payload):
        """Test getting the PO created for a backlog item."""
        created = client.post("/api/purchase-orders", json=po_payload).json()

        response = client.get("/api/purchase-orders/1")
        assert response.status_code == 200
        assert response.json()["id"] == created["id"]

    def test_get_nonexistent_purchase_order(self, client):
        """Test getting a PO for a backlog item without one."""
        response = client.get("/api/purchase-orders/nonexistent-999")
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()

    def test_backlog_reflects_purchase_order(self, client, po_payload):
        """Test that /api/backlog exposes the PO id and flag after creation."""
        before = {item["id"]: item for item in client.get("/api/backlog").json()}
        assert before["1"]["has_purchase_order"] is False
        assert before["1"]["purchase_order_id"] is None

        created = client.post("/api/purchase-orders", json=po_payload).json()

        after = {item["id"]: item for item in client.get("/api/backlog").json()}
        assert after["1"]["has_purchase_order"] is True
        assert after["1"]["purchase_order_id"] == created["id"]
        # Other items are unaffected
        assert after["2"]["purchase_order_id"] is None


class TestTaskEndpoints:
    """Test suite for task endpoints."""

    def test_get_all_tasks(self, client):
        """Test getting all tasks."""
        response = client.get("/api/tasks")
        assert response.status_code == 200
        assert isinstance(response.json(), list)

    def test_create_task(self, client, task_payload):
        """Test creating a task."""
        response = client.post("/api/tasks", json=task_payload)
        assert response.status_code == 200

        task = response.json()
        assert isinstance(task["id"], str)
        assert task["id"].startswith("task-")
        assert task["title"] == "Review shortages"
        assert task["priority"] == "high"
        assert task["dueDate"] == "2026-12-10"
        assert task["status"] == "pending"

    def test_new_tasks_come_first(self, client, task_payload):
        """Test that the newest task is listed first."""
        client.post("/api/tasks", json=task_payload)
        second = client.post("/api/tasks", json={**task_payload, "title": "Second"}).json()

        tasks = client.get("/api/tasks").json()
        assert tasks[0]["id"] == second["id"]

    def test_toggle_task(self, client, task_payload):
        """Test toggling a task between pending and completed."""
        task = client.post("/api/tasks", json=task_payload).json()

        response = client.patch(f"/api/tasks/{task['id']}")
        assert response.status_code == 200
        assert response.json()["status"] == "completed"

        response = client.patch(f"/api/tasks/{task['id']}")
        assert response.json()["status"] == "pending"

    def test_delete_task(self, client, task_payload):
        """Test deleting a task."""
        task = client.post("/api/tasks", json=task_payload).json()

        response = client.delete(f"/api/tasks/{task['id']}")
        assert response.status_code == 200

        ids = [t["id"] for t in client.get("/api/tasks").json()]
        assert task["id"] not in ids

    def test_toggle_nonexistent_task(self, client):
        """Test toggling a task that doesn't exist."""
        response = client.patch("/api/tasks/nonexistent-999")
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()

    def test_delete_nonexistent_task(self, client):
        """Test deleting a task that doesn't exist."""
        response = client.delete("/api/tasks/nonexistent-999")
        assert response.status_code == 404
