USERS: dict[int, str] = {1: "ana"}

def find_user(uid: int) -> str | None:
    return USERS.get(uid)

def greet(uid: int) -> str:
    name = find_user(uid)
    if name is None:
        return "Hi stranger"
    return "Hi " + name.upper()
