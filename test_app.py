import pytest
from app import app, db, Todo

@pytest.fixture
def client():
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'  # Use isolated in-memory DB for tests
    
    with app.test_client() as client:
        with app.app_context():
            db.create_all()
            yield client
            db.drop_all()

# --- POSITIVE API TEST CASES ---

def test_api_create_todo_success(client):
    """Test creating a valid task via POST."""
    response = client.post('/api/todos', json={"title": "Test Task", "complete": False})
    assert response.status_code == 201
    data = response.get_json()
    assert data['title'] == "Test Task"
    assert data['complete'] is False
    assert 'id' in data

def test_api_get_all_todos(client):
    """Test fetching all tasks via GET."""
    client.post('/api/todos', json={"title": "Task 1"})
    client.post('/api/todos', json={"title": "Task 2"})
    
    response = client.get('/api/todos')
    assert response.status_code == 200
    data = response.get_json()
    assert len(data) == 2

def test_api_get_single_todo_success(client):
    """Test getting a single valid task by ID via GET."""
    create_res = client.post('/api/todos', json={"title": "Single Item"})
    todo_id = create_res.get_json()['id']
    
    response = client.get(f'/api/todos/{todo_id}')
    assert response.status_code == 200
    assert response.get_json()['title'] == "Single Item"

def test_api_update_todo_success(client):
    """Test updating fields on a valid task via PUT."""
    create_res = client.post('/api/todos', json={"title": "Old Title", "complete": False})
    todo_id = create_res.get_json()['id']
    
    response = client.put(f'/api/todos/{todo_id}', json={"title": "New Title", "complete": True})
    assert response.status_code == 200
    data = response.get_json()
    assert data['title'] == "New Title"
    assert data['complete'] is True

def test_api_delete_todo_success(client):
    """Test deleting an existing task via DELETE."""
    create_res = client.post('/api/todos', json={"title": "To Be Deleted"})
    todo_id = create_res.get_json()['id']
    
    response = client.delete(f'/api/todos/{todo_id}')
    assert response.status_code == 200
    assert "deleted successfully" in response.get_json()['message']
    
    # Double check it's gone
    get_res = client.get(f'/api/todos/{todo_id}')
    assert get_res.status_code == 404

# --- NEGATIVE API TEST CASES ---

def test_api_create_todo_missing_title(client):
    """Test error handling when creating a task without a title."""
    response = client.post('/api/todos', json={})
    assert response.status_code == 400
    assert "missing required field" in response.get_json()['error']

def test_api_create_todo_empty_title(client):
    """Test error handling when sending an empty blank space string."""
    response = client.post('/api/todos', json={"title": "   "})
    assert response.status_code == 400

def test_api_get_todo_not_found(client):
    """Test error handling when retrieving a non-existent task ID."""
    response = client.get('/api/todos/999')
    assert response.status_code == 404
    assert "not found" in response.get_json()['error']

def test_api_update_todo_not_found(client):
    """Test error handling when trying to update a non-existent task ID."""
    response = client.put('/api/todos/999', json={"title": "Doesn't Matter"})
    assert response.status_code == 404

def test_api_update_todo_invalid_values(client):
    """Test error validation during updates."""
    create_res = client.post('/api/todos', json={"title": "Valid Title"})
    todo_id = create_res.get_json()['id']
    
    # Negative test: Blank title string validation
    res1 = client.put(f'/api/todos/{todo_id}', json={"title": "  "})
    assert res1.status_code == 400
    
    # Negative test: Invalid boolean type data check
    res2 = client.put(f'/api/todos/{todo_id}', json={"complete": "NotABoolean"})
    assert res2.status_code == 400

def test_api_delete_todo_not_found(client):
    """Test error handling when deleting a non-existent task ID."""
    response = client.delete('/api/todos/999')
    assert response.status_code == 404