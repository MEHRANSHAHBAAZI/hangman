import random
from fastapi import FastAPI, HTTPException
from stages import stages
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)





word_list = ["cheetah", "zebra", "wolf", "fox", "elephant"]
MAX_WRONG = len(stages) - 1


game_state = {
    "word": random.choice(word_list),
    "guesses": [],
    "wrong": 0,
    "status": "playing"
}


def get_display_word():
    return "".join(
        letter if letter in game_state["guesses"] else "_"
        for letter in game_state["word"]
    )


def update_status():
    if game_state["wrong"] >= MAX_WRONG:
        game_state["status"] = "lost"
    elif "_" not in get_display_word():
        game_state["status"] = "won"





@app.get("/game")
def get_game():
    return {
        "stage": stages[game_state["wrong"]],
        "word": get_display_word(),
        "wrong": game_state["wrong"],
        "status": game_state["status"]
    }


@app.post("/guess")
def guess_letter(input_letter: str):

    if game_state["status"] != "playing":
        raise HTTPException(status_code=400, detail="Game is over. Reset first.")

    letter = input_letter.lower().strip()

    if len(letter) != 1 or not letter.isalpha():
        raise HTTPException(status_code=400, detail="Enter a single valid letter.")

    if letter in game_state["guesses"]:
        raise HTTPException(status_code=400, detail="Letter already guessed.")

    game_state["guesses"].append(letter)

    if letter not in game_state["word"]:
        game_state["wrong"] += 1

    update_status()

    return {
        "stage": stages[game_state["wrong"]],
        "word": get_display_word(),
        "wrong": game_state["wrong"],
        "status": game_state["status"]
    }


@app.post("/reset")
def reset_game():
    game_state["word"] = random.choice(word_list)
    game_state["guesses"] = []
    game_state["wrong"] = 0
    game_state["status"] = "playing"

    return {"message": "Game reset!"}
