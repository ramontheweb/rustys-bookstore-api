import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# direct import
from app.main import app
from app.database import get_db
from app.models import Base

SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, 
    connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)

@pytest.fixture(autouse=True)
def setup_database():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)

def test_create_book():
    response = client.post(
        "/books/",
        json={
            "title": "Test Book",
            "author": "Test Author",
            "description": "Test Description",
            "price": 29.99,
            "isbn": "1234567890123"
        }
    )
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Test Book"
    assert data["author"] == "Test Author"
    assert "id" in data

def test_get_books():
    # Create book first
    client.post("/books/", json={
        "title": "Test Book",
        "author": "Test Author", 
        "price": 29.99,
        "isbn": "1234567890123"
    })
    
    response = client.get("/books/")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["title"] == "Test Book"

def test_get_book_not_found():
    response = client.get("/books/999")
    assert response.status_code == 404

def test_update_book():
    # Create then update
    create_response = client.post("/books/", json={
        "title": "Original Title",
        "author": "Test Author", 
        "price": 29.99,
        "isbn": "1234567890123"
    })
    book_id = create_response.json()["id"]
    
    update_response = client.put(f"/books/{book_id}", json={
        "title": "Updated Title",
        "price": 19.99
    })
    assert update_response.status_code == 200
    data = update_response.json()
    assert data["title"] == "Updated Title"
    assert data["price"] == 19.99

def test_delete_book():
    create_response = client.post("/books/", json={
        "title": "To Delete",
        "author": "Test Author", 
        "price": 29.99,
        "isbn": "1234567890124"
    })
    book_id = create_response.json()["id"]
    
    delete_response = client.delete(f"/books/{book_id}")
    assert delete_response.status_code == 200
    
    get_response = client.get(f"/books/{book_id}")
    assert get_response.status_code == 404
