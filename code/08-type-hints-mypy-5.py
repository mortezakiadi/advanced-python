from typing import NewType

UserId = NewType("UserId", int)
OrderId = NewType("OrderId", int)

def cancel(order: OrderId) -> None: ...

uid = UserId(42)
cancel(uid)
cancel(OrderId(7))
