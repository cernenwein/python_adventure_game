# Course-End Project Report: Python Adventure Game with GitHub Copilot

- Student: Christopher Ernenwein
- Date: 2025-10-28
- File(s): `adventure_game.py`, `COPILOT_REPORT.md`
- Tooling: VS Code + GitHub Copilot

## Overview
This project implements a text-based adventure game driven by a data map (a Python dictionary of locations). The player explores a forest and a cave, picks up items (rope, torch, key), and aims to open a chest in a crystal chamber. I practiced functions (input helper and runner), data structures (dict/set for map and inventory), conditionals to handle outcomes (move/win/lose), and a replay loop. GitHub Copilot assisted with scaffolding the map engine, input handling patterns, and clean item gating (`requires`/`gives`) within choices.

## How GitHub Copilot Assisted
- Prompts/approach: I added docstrings/TODOs and brief comments describing the intent (e.g., "Generic loop to traverse a data-driven map"), which guided Copilot’s suggestions.
- Suggestions accepted: I used Copilot’s patterns for the `get_choice` loop, the map traversal structure, inventory display, and the replay loop. I edited messages and fields to fit my game.
- Efficiency gains: Copilot sped up writing the `requires`/`gives` gating and the choice filtering, and offered concise control flow that reduced bugs.
- Responsible use: I validated suggestions by running the game, checking win/lose branches, and ensuring item requirements worked before moving on.

## Key Challenges and Resolutions
- Input validation: Centralized with `get_choice(prompt, options)` to avoid duplication and keep nodes simple.
- Map schema design: I defined each location with `title`, `desc`, and `choices` including `text`, `next`, `outcome`, optional `requires` and `gives`, and a short `message`.
- Item gating: Used `requires`/`gives` so actions like "right passage" require `torch`, and opening the chest requires `key`. This kept logic declarative.
- Backtracking and dead-ends: Added safe return choices (e.g., back to entrance/edge) to prevent soft locks; risky choices still lead to clear lose states.
- Replay loop: Kept a simple loop with a restart prompt to encourage quick testing of branches.

## Enhancements and Modifications
- Data-driven map engine: Replaced ad-hoc branching with a `MAP` dict and a generic `run_map_adventure` loop.
- Inventory: Display current items and announce pickups; choices can `give` items and `require` items.
- Forest and cave content: Added Forest Edge, Tall Tree, River Bend, Old Bridge, Ruins, Cave Entrance, Dark Tunnel, and Crystal Chamber with outcomes.
- Key-gated win: The crystal chest requires a `key`; the safe cave route requires a `torch`.
- Replay loop: Map mode runs by default; players can quickly test alternate paths.



## Code Snippets (Examples)

```python
# Input validation helper (centralizes choice handling)
def get_choice(prompt: str, options: list[str]) -> str:
    normalized = {opt.lower(): opt for opt in options}
    while True:
        user_input = input(prompt).strip().lower()
        if user_input in normalized:
            return user_input
        print(f"Please enter one of: {', '.join(options)}")
```

```python
# MAP node example with requires/gives/outcome
MAP = {
    "2,1": {
        "title": "Cave Entrance",
        "desc": "The cave breathes cold air.",
        "choices": [
            {"text": "light torch", "gives": ["torch"], "next": "2,0", "outcome": "move", "message": "You light a torch."},
            {"text": "go in dark", "outcome": "lose", "message": "You stumble in the dark."},
        ],
    },
}
```

```python
# Core of the map traversal (filter, apply gives, handle outcome)
available = []
for ch in node["choices"]:
    req = set(ch.get("requires", []))
    if req and not req.issubset(inventory):
        continue
    available.append(ch)

option_texts = [c["text"] for c in available]
choice = get_choice(f"What do you do? ({'/'.join(option_texts)}): ", option_texts)
selected = next(c for c in available if c["text"] == choice)

inventory.update(selected.get("gives", []))
outcome = selected.get("outcome", "move")
```

```python
# Replay loop (clean restart without recursion)
if __name__ == "__main__":
    while True:
        result = start_game_map()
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
```

## Reflection
Prompting Copilot with concise comments and docstrings produced useful suggestions for the map engine and input handling. I evaluated each suggestion, simplified the schema to `requires`/`gives`/`outcome`, and verified branches with manual runs. Next, I plan to add more forest nodes, small hints, and lightweight tests around the traversal function.
