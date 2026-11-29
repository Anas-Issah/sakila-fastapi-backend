import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.api.dependencies import get_db
from app.services.user_services import get_current_user
from app.services import customer_services
from app.services import film_services
from app.repositories import customer_repository

from redis.exceptions import RedisError

@pytest.fixture(scope="function")
def client():
    def override_get_db():
        yield None

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as c:
        yield c

    app.dependency_overrides.clear()

@pytest.fixture(scope="function")
def auth_client(client):
    def override_get_current_user():
        return {
            "user_id":1
        }

    app.dependency_overrides[get_current_user] = override_get_current_user

    yield client

    app.dependency_overrides.pop(get_current_user, None)

@pytest.fixture
def mock_customer_service(monkeypatch):
    async def fake_get_customer(customer_id: int, conn):
        return {
            "customer_id": customer_id,
            "customer_first_name": "Mary",
            "customer_last_name": "Smith",
            "customer_email": "mary.smith@example.com",
        }

    monkeypatch.setattr(customer_services, "get_customer", fake_get_customer)

@pytest.fixture
def mock_film_service(monkeypatch):
    async def fake_get_film(film_id:int, conn):
        return {
            "film_id":1,
            "title":"The Terminator",
            "release_year":1984,
            "length":107,
            "rating":"R"
        }
    
    monkeypatch.setattr(film_services,"get_film",fake_get_film)



class FakeRedis():

    def __init__(self):
        self.data = { }

    async def set(self,key,customer_data,ex=None):
        self.data[key] = customer_data

    async def get(self,key):

        return self.data.get(key)

    async def delete(self,key):

        try:
           del self.data[key]
        except:
            pass

class FakeRedisWithGetError(FakeRedis):
    
    async def get(self,key):

        raise RedisError

    async def set(self,key,customer_dat,ex=None):
    
        raise RedisError

@pytest.fixture(scope="function")
def fake_redis(monkeypatch):
    fake = FakeRedis()
    async def fake_get_redis():
        return fake
    
    monkeypatch.setattr(customer_services,"get_redis",fake_get_redis)
    yield fake

calls = []
@pytest.fixture(scope="function")
def mock_get_customer_service(monkeypatch):
    
    async def fake_get_customer(customer_id: int, conn):

        calls.append(1)

        return (
            customer_id,"Mary","Smith","mary_smith@example.com"
        )

    monkeypatch.setattr(customer_repository,"get_customer",fake_get_customer)

@pytest.fixture
def mock_delete_customer_service(monkeypatch):
    async def fake_delete_customer(customer_id:int,conn):

        return True
    
    monkeypatch.setattr(customer_repository,"delete_customer",fake_delete_customer)


@pytest.fixture(scope="function")
def fake_redis_down(monkeypatch):
    fake = FakeRedisWithGetError()
    async def fake_return_redis_down():
        return fake

    monkeypatch.setattr(customer_services,"get_redis",fake_return_redis_down)

    yield fake