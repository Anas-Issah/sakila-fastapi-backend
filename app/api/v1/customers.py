from typing import Annotated

from fastapi import APIRouter, Depends, Query

from app.schemas import CustomerResponse, CustomerSearch, NewCustomer
from app.services import customer_services
from app.services.user_services import user_rate_limit

from ..dependencies import DbDep, currentUserDep

router = APIRouter(prefix="/customers", tags=["Customers"])


@router.get(
    "/{customer_id}",
    response_model=CustomerResponse,
    dependencies=[Depends(user_rate_limit(10, 60000))],
)
async def get_customer(customer_id: int, conn: DbDep, current_user: currentUserDep):

    return await customer_services.get_customer(customer_id, conn)


@router.get(
    "/",
    response_model=list[CustomerResponse],
    dependencies=[Depends(user_rate_limit(10, 60000))],
)
async def get_customers(
    conn: DbDep,
    current_user: currentUserDep,
    offset: int | None = None,
    limit: int | None = None,
):

    return await customer_services.get_customers(offset, limit, conn)


@router.get(
    "/search/",
    response_model=CustomerResponse | list[CustomerResponse],
    dependencies=[Depends(user_rate_limit(10, 60000))],
)
async def search_customer(
    customer: Annotated[CustomerSearch, Query()],
    conn: DbDep,
    current_user: currentUserDep,
):

    return await customer_services.search_customers(
        customer.first_name, customer.last_name, conn
    )


@router.get(
    "/{customer_id}/rentals", dependencies=[Depends(user_rate_limit(10, 60000))]
)
async def get_customer_rental_history(
    customer_id: int, conn: DbDep, current_user: currentUserDep
):

    return await customer_services.get_customer_rental_history(customer_id, conn)


@router.get(
    "/{customer_id}/payment", dependencies=[Depends(user_rate_limit(10, 60000))]
)
async def get_customer_payment_history(
    customer_id: int, conn: DbDep, current_user: currentUserDep
):

    return await customer_services.get_customer_payment_history(customer_id, conn)


@router.post("", dependencies=[Depends(user_rate_limit(10, 60000))])
async def add_customer(
    customer: NewCustomer, conn: DbDep, current_user: currentUserDep
):

    return await customer_services.add_customer(
        customer.store_id,
        customer.first_name,
        customer.last_name,
        customer.email,
        customer.address_id,
        conn,
    )


@router.delete("/{customer_id}")
async def delete_customer(customer_id: int, conn: DbDep, current_user: currentUserDep):

    return await customer_services.delete_customer(customer_id, conn)
