from  app.services.customer_services import get_customer,delete_customer
from conftest import calls

import pytest

@pytest.mark.asyncio
async def test_get_customer_func(fake_redis,mock_get_customer_service):

    # first call - cache miss
    response = await get_customer(1,False)

    assert response["customer_id"] == 1
    assert len(calls) == 1 

    # second call - cache hit
    response1 = await get_customer(1,False)

    assert response1["customer_id"] == 1
    assert len(calls) == 1
    


@pytest.mark.asyncio
async def test_delete_customer_function(fake_redis,mock_get_customer_service,mock_delete_customer_service):

    fake_redis.data["customer1"] = {
                "customer_id": 1,
                "customer_first_name": "Mary",
                "customer_last_name": "Smith",
                "customer_email": "mary.smith@example.com",
            }

    
    response = await delete_customer(1,False)
    assert fake_redis.data.pop("customer1",None) == None

@pytest.mark.asyncio
async def test_get_customer_redis_down(fake_redis_down,mock_get_customer_service):

    response = await get_customer(1,False)

    assert response["customer_id"] == 1
    