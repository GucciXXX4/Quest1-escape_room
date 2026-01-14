# Escape Room (text-based) - Single file version
# Works in VS Code terminal: python3 main.py

# ----------------------------
# Items / Doors / Keys
# ----------------------------
def make_room(name: str) -> dict:
    return {"name": name, "type": "room"}

def make_furniture(name: str) -> dict:
    return {"name": name, "type": "furniture"}

def make_door(name: str) -> dict:
    return {"name": name, "type": "door"}

def make_key(name: str, target_door: dict) -> dict:
    return {"name": name, "type": "key", "target": target_door}

# Rooms
game_room = make_room("game room")
bedroom_1 = make_room("bedroom 1")
bedroom_2 = make_room("bedroom 2")
living_room = make_room("living room")
outside = make_room("outside")

# Doors
door_a = make_door("door a")  # game room <-> bedroom 1
door_b = make_door("door b")  # bedroom 1 <-> bedroom 2
door_c = make_door("door c")  # bedroom 1 <-> living room
door_d = make_door("door d")  # living room <-> outside

# Furniture
couch = make_furniture("couch")
piano = make_furniture("piano")

queen_bed = make_furniture("queen bed")
double_bed = make_furniture("double bed")
dresser = make_furniture("dresser")
dining_table = make_furniture("dining table")

# Keys (follow the narrative)
key_a = make_key("key for door a", door_a)  # found in piano
key_b = make_key("key for door b", door_b)  # found under queen bed
key_c = make_key("key for door c", door_c)  # found in double bed
key_d = make_key("key for door d", door_d)  # found in dresser

all_rooms = [game_room, bedroom_1, bedroom_2, living_room, outside]
all_doors = [door_a, door_b, door_c, door_d]

# ----------------------------
# World relationships
# object_relations tells you:
# - what is inside a room (furniture + doors)
# - what is inside a furniture (keys)
# - which rooms a door connects
# ----------------------------
object_relations = {
    "game room": [couch, piano, door_a],
    "piano": [key_a],

    "bedroom 1": [queen_bed, door_a, door_b, door_c],
    "queen bed": [key_b],

    "bedroom 2": [double_bed, dresser, door_b],
    "double bed": [key_c],
    "dresser": [key_d],

    "living room": [dining_table, door_c, door_d],

    # Door connections (two rooms per door)
    "door a": [game_room, bedroom_1],
    "door b": [bedroom_1, bedroom_2],
    "door c": [bedroom_1, living_room],
    "door d": [living_room, outside],
}

# Initial game state template (copy this when starting)
INIT_GAME_STATE = {
    "current_room": game_room,
    "keys_collected": [],
    "target_room": outside
}

# ----------------------------
# Helper functions
# ----------------------------
def linebreak():
    print("\n" + "-" * 60 + "\n")

def normalize(text: str) -> str:
    return " ".join(text.strip().lower().split())

def has_key_for_door(door: dict) -> bool:
    return any(k.get("type") == "key" and k.get("target") == door for k in game_state["keys_collected"])

def list_room_items(room: dict) -> list[str]:
    return [item["name"] for item in object_relations.get(room["name"], [])]

def get_item_by_name_in_room(room: dict, item_name: str) -> dict | None:
    for item in object_relations.get(room["name"], []):
        if normalize(item["name"]) == normalize(item_name):
            return item
    return None

def get_next_room_of_door(door: dict, current_room: dict) -> dict:
    connected_rooms = object_relations.get(door["name"], [])
    for r in connected_rooms:
        if r != current_room:
            return r
    return current_room  # fallback (should not happen if relations are correct)

def prompt_action() -> str:
    while True:
        action = normalize(input("What would you like to do? Type 'explore' or 'examine': "))
        if action in ("explore", "examine"):
            return action
        print("Please type exactly: explore or examine.")

def prompt_yes_no(message: str) -> bool:
    while True:
        ans = normalize(input(message + " (yes/no): "))
        if ans in ("yes", "y"):
            return True
        if ans in ("no", "n"):
            return False
        print("Please answer yes or no.")

# ----------------------------
# Core gameplay functions
# ----------------------------
def start_game():
    print(
        "You wake up on an unfamiliar couch in a strange house with no windows.\n"
        "You can't remember how you got here.\n"
        "Your gut tells you danger is near — you must escape!"
    )
    linebreak()
    play_room(game_state["current_room"])

def play_room(room: dict):
    game_state["current_room"] = room

    # Win condition
    if game_state["current_room"] == game_state["target_room"]:
        print("Freedom! You've managed to escape the house. Congrats!")
        linebreak()
        return

    print(f"You are now in the {room['name']}.")
    action = prompt_action()

    if action == "explore":
        explore_room(room)
        linebreak()
        play_room(room)
        return

    if action == "examine":
        item_name = input("What would you like to examine? Type the item name: ")
        linebreak()
        examine_item(item_name)
        return

def explore_room(room: dict):
    items = list_room_items(room)
    if not items:
        print("You look around but find nothing interesting.")
        return
    print(f"You explore the {room['name']}. You find: " + ", ".join(items) + ".")

def examine_item(item_name: str):
    current_room = game_state["current_room"]
    item = get_item_by_name_in_room(current_room, item_name)

    if item is None:
        print("That item is not in this room. Try exploring to see what's here.")
        linebreak()
        play_room(current_room)
        return

    print(f"You examine the {item['name']}...")

    # If door: check key
    if item["type"] == "door":
        if has_key_for_door(item):
            print("It’s locked, but you have the key. You unlock it.")
            next_room = get_next_room_of_door(item, current_room)
            go = prompt_yes_no(f"Do you want to go through {item['name']} to the {next_room['name']}?")
            linebreak()
            if go:
                play_room(next_room)
            else:
                play_room(current_room)
        else:
            print("It’s locked, and you don’t have the key.")
            linebreak()
            play_room(current_room)
        return

    # If furniture: maybe contains a key
    container_name = item["name"]
    if container_name in object_relations and len(object_relations[container_name]) > 0:
        found_item = object_relations[container_name].pop(0)  # take first key
        # only collect if not already collected
        already = any(normalize(k["name"]) == normalize(found_item["name"]) for k in game_state["keys_collected"])
        if not already:
            game_state["keys_collected"].append(found_item)
            print(f"You find {found_item['name']} and take it.")
        else:
            print("You already collected what was hidden here.")
    else:
        print("There isn't anything interesting about it.")

    linebreak()
    play_room(current_room)

# ----------------------------
# Start game
# ----------------------------
game_state = INIT_GAME_STATE.copy()
start_game()
