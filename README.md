# Rookout Sample Python Todo Application

Sample Python Todo Application used with the Rookout Training Workshop.  
Enhanced with a REST API feature that supports full CRUD operations on **Todos**.

---

## 📌 API Endpoints

### Create Todo
- POST /todos  
- Request JSON:  
{
  "title": "sleep"
}  
- Response: 201 Created  
{
  "id": "1",
  "title": "sleep",
  "completed": true
}

---

### Read Todos
- GET /todos → returns all todos  
- GET /todos/<id> → returns a single todo  
- Response: 200 OK  
[
  {
    "id": "ABC123XYZ",
    "title": "Buy milk",
    "completed": false
  }
]

---

### Update Todo
- PUT /todos/<id>  
- Request JSON:  
{
  "title": "Buy bread",
  "completed": true
}  
- Response: 200 OK  
{
  "id": "1",
  "title": "sleep",
  "completed": true
}

---

### Delete Todo
- DELETE /todos/<id>  
- Response: 200 OK  
{
  "message": "Deleted"
}

---

## ⚙️ Technical Notes
- Data is stored in-memory (no database).  
- All requests/responses use JSON.  
- Proper HTTP status codes are returned:  
  - 201 → Created  
  - 200 → Success  
  - 400 → Bad Request  
  - 404 → Not Found  