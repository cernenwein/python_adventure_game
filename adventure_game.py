"""
Text-based Adventure Game - Course-End Project

Purpose: Provide a small CLI adventure to practice functions,
conditionals, input validation, and control flow.

Christopher Ernenwein, 2025
"""


def get_choice(prompt: str, options: list[str]) -> str:
    """Prompt until the user enters one of the allowed options.

    Returns the normalized (lowercase) choice.
    """
    normalized = {opt.lower(): opt for opt in options}
    while True:
        user_input = input(prompt).strip().lower()
        if user_input in normalized:
            return user_input
        print(f"Please enter one of: {', '.join(options)}")



# --- Data-driven map ---
# A minimal grid-based map .
# Each location has: title, desc, 
#   choices (text, next, outcome, optional gives/requires, message)
MAP: dict[str, dict] = {
    "1,1": {
        "title": "Clearing (Start)",
        "desc": "A quiet clearing with paths leading to a forest and a cave.",
        "choices": [
            {"text": "go forest", "next": "0,1", "outcome": "move", "message": "You head into the trees."},
            {"text": "go cave", "next": "2,1", "outcome": "move", "message": "You approach the cave mouth."},
            {"text": "search pack", "gives": ["rope"], "next": "1,1", "outcome": "move", "message": "You find a sturdy rope."},
        ],
    },
    "2,1": {
        "title": "Cave Entrance",
        "desc": "The cave breathes cold air. Darkness looms inside.",
        "choices": [
            {"text": "light torch", "gives": ["torch"], "next": "2,0", "outcome": "move", "message": "You light a torch and step inside."},
            {"text": "go in dark", "outcome": "lose", "message": "You stumble in the dark and the adventure ends."},
            {"text": "return clearing", "next": "1,1", "outcome": "move", "message": "You decide to regroup at the clearing."},
        ],
    },
    "2,0": {
        "title": "Dark Tunnel",
        "desc": "Passages split left and right; your torch flickers.",
        "choices": [
            {"text": "right passage", "requires": ["torch"], "next": "2,2", "outcome": "move", "message": "Your torch reveals safe stones across a pit. You advance toward a chamber."},
            {"text": "left passage", "outcome": "lose", "message": "A pit trap ends your quest."},
            {"text": "back to entrance", "next": "2,1", "outcome": "move", "message": "You retrace your steps to the cave mouth."},
        ],
    },
    "0,1": {
        "title": "Forest Edge",
        "desc": "Tall trees crowd the path; tracks lead deeper.",
        "choices": [
            {"text": "return clearing", "next": "1,1", "outcome": "move", "message": "You return to the clearing."},
            {"text": "follow tracks", "next": "0,2", "outcome": "move", "message": "You follow the tracks toward the river."},
            {"text": "go tall tree", "next": "0,0", "outcome": "move", "message": "You head toward a towering tree at the forest's edge."},
        ],
    },
    "0,0": {
        "title": "Tall Tree",
        "desc": "A massive tree with sturdy branches overlooks the forest.",
        "choices": [
            {"text": "climb tree", "requires": ["rope"], "next": "1,0", "outcome": "move", "message": "With the rope, you climb safely and spot a route to an old bridge."},
            {"text": "climb without rope", "outcome": "lose", "message": "You slip and fall. The adventure ends."},
            {"text": "back to edge", "next": "0,1", "outcome": "move", "message": "You return to the forest edge."},
        ],
    },
    "0,2": {
        "title": "River Bend",
        "desc": "A fast-moving river blocks the way. You see a narrow place to cross and a path along the bank.",
        "choices": [
            {"text": "follow river", "next": "1,0", "outcome": "move", "message": "You follow the river to an old bridge."},
            {"text": "cross now", "requires": ["rope"], "next": "1,0", "outcome": "move", "message": "Using the rope, you cross safely and reach the old bridge."},
            {"text": "cross without rope", "outcome": "lose", "message": "You are swept away by the current. The adventure ends."},
            {"text": "search ruins", "next": "1,2", "outcome": "move", "message": "You spot ancient ruins nearby and head there."},
        ],
    },
    "1,0": {
        "title": "Old Bridge",
        "desc": "A weathered bridge spans a rocky gorge. Some boards look weak.",
        "choices": [
            {"text": "test carefully", "next": "2,1", "outcome": "move", "message": "Testing each step, you make it across toward the cave entrance."},
            {"text": "rush across", "outcome": "lose", "message": "The boards give way. Your quest ends here."},
            {"text": "return upriver", "next": "0,2", "outcome": "move", "message": "You return to the river bend."},
        ],
    },
    "1,2": {
        "title": "Ruins",
        "desc": "Weathered stones and a cracked altar hint at a forgotten cult.",
        "choices": [
            {"text": "search altar", "gives": ["key"], "next": "2,1", "outcome": "move", "message": "You find a small key hidden under a loose stone and head toward the cave."},
            {"text": "return river", "next": "0,2", "outcome": "move", "message": "You leave the ruins and return to the river bend."},
        ],
    },
    "2,2": {
        "title": "Crystal Chamber",
        "desc": "Crystals glitter around a stone chest.",
        "choices": [
            {"text": "open chest", "requires": ["key"], "outcome": "win", "message": "The key fits! Inside lies the legendary treasure."},
            {"text": "force lid", "outcome": "lose", "message": "A trap springs as you pry the lid. The adventure ends."},
            {"text": "leave chamber", "next": "2,0", "outcome": "move", "message": "You return to the tunnel junction."},
        ],
    },
}


def run_map_adventure(map_data: dict[str, dict], start_id: str) -> str:
    """Generic loop to traverse a data-driven map.

    Supports choices with fields:
    - text, next, outcome ('move'|'win'|'lose'), optional gives/requires, message.
    Returns 'win' or 'lose'.
    """
    current = start_id
    inventory: set[str] = set()

    while True:
        node = map_data[current]
        print(f"\n== {node['title']} ==\n{node['desc']}")
        if inventory:
            print(f"Inventory: {', '.join(sorted(inventory))}")

        # Filter choices by 'requires' if present
        available = []
        for ch in node["choices"]:
            req = set(ch.get("requires", []))
            if req and not req.issubset(inventory):
                continue
            available.append(ch)

        # Build menu
        option_texts = [c["text"] for c in available]
        choice = get_choice(f"What do you do? ({'/'.join(option_texts)}): ", option_texts)
        selected = next(c for c in available if c["text"] == choice)

        # Apply effects
        gives = selected.get("gives", [])
        if gives:
            inventory.update(gives)
            print(f"You obtain: {', '.join(gives)}")

        print(selected.get("message", ""))
        outcome = selected.get("outcome", "move")

        if outcome == "win":
            return "win"
        if outcome == "lose":
            return "lose"

        # Move to next node
        next_id = selected.get("next", current)
        current = next_id


def start_game() -> str:
    """Wrapper to start the data-driven map version using MAP.

    TODO: Expand MAP and switch main loop to call this when ready.
    """
    print("Welcome to the Adventure Game (Map Mode)!")
    name = input("What is your name, explorer? ").strip()
    if name:
        print(f"Greetings, {name}! Navigate wisely to find the treasure.")
    return run_map_adventure(MAP, start_id="1,1")


if __name__ == "__main__":
    # Simple loop to allow replaying after each run
    while True:
        # Using the data-driven map version by default
        result = start_game()
        if result == "win":
            print("Congratulations! You found the treasure!")
        elif result == "lose":
            print("Alas! Your adventure ends here this time.")
        else:
            print(f"The adventure ends with result: {result}")

        again = get_choice("Play again? (y/n): ", ["y", "n"])
        if again == "n":
            print("Thanks for playing. Farewell, adventurer!")
            break
