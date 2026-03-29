from app.services import new_helper

helpers_store = {}
next_helper_id = 1


def seed_helpers() -> None:
    global next_helper_id

    sample_helpers = [
        ("Sarah Mitchell", "Housing Support"),
        ("James Okafor", "Mental Health"),
        ("Priya Nair", "Food and Resources"),
    ]

    for name, speciality in sample_helpers:
        helper = new_helper(next_helper_id, name, speciality)
        helpers_store[next_helper_id] = helper
        next_helper_id += 1
