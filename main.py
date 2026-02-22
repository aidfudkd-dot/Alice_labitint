from fastapi import FastAPI, Request
from pydantic import BaseModel
from typing import Dict, List, Optional
import json
import random
import os

app = FastAPI()

# Модель для комнаты
class Room:
    def __init__(self, id: int, description: str, items: List[str] = None, traps: List[str] = None, hints: List[str] = None, paths: Dict[str, int] = None):
        self.id = id
        self.description = description
        self.items = items or []
        self.traps = traps or []
        self.hints = hints or []
        self.paths = paths or {}

# Модель для состояния игры
class GameState:
    def __init__(self, session_id: str):
        self.session_id = session_id
        self.current_room = 0
        self.inventory = []
        self.steps = 0
        self.maze = generate_maze()

# Генерация лабиринта
def generate_maze() -> Dict[int, Room]:
    num_rooms = random.randint(5, 10)
    maze = {}
    for i in range(num_rooms):
        description = f"Комната {i+1}. " + random.choice([
            "Здесь темно и сыро.",
            "Вы слышите эхо своих шагов.",
            "Стены покрыты мхом.",
            "В воздухе пахнет плесенью.",
            "Вы видите следы на полу."
        ])
        items = random.sample(["ключ", "меч", "зелье", "карта", "сокровище"], random.randint(0, 2))
        traps = random.sample(["ловушка с шипами", "яма", "отравленный воздух"], random.randint(0, 1))
        hints = random.sample(["Иди вперед, чтобы найти выход.", "Ключ нужен для двери.", "Будь осторожен с ловушками."], random.randint(0, 1))
        paths = {}
        if i > 0:
            paths["назад"] = i - 1  # Добавим путь назад для простоты
        if i < num_rooms - 1:
            paths["вперед"] = i + 1
        if random.choice([True, False]):
            paths["влево"] = random.randint(0, num_rooms-1)
        if random.choice([True, False]):
            paths["вправо"] = random.randint(0, num_rooms-1)
        maze[i] = Room(i, description, items, traps, hints, paths)
    # Выход в последней комнате
    maze[num_rooms-1].description += " Вы видите выход!"
    return maze

# Хранение сессий в памяти и JSON
sessions: Dict[str, GameState] = {}
SESSIONS_FILE = "sessions.json"

def load_sessions():
    if os.path.exists(SESSIONS_FILE):
        with open(SESSIONS_FILE, 'r') as f:
            data = json.load(f)
            for sid, state_data in data.items():
                state = GameState(sid)
                state.current_room = state_data['current_room']
                state.inventory = state_data['inventory']
                state.steps = state_data['steps']
                # maze не сохраняем, генерируем заново
                state.maze = generate_maze()
                sessions[sid] = state

def save_sessions():
    data = {}
    for sid, state in sessions.items():
        data[sid] = {
            'current_room': state.current_room,
            'inventory': state.inventory,
            'steps': state.steps
        }
    with open(SESSIONS_FILE, 'w') as f:
        json.dump(data, f)

load_sessions()

# Обработка интентов
def handle_intent(intent: str, entities: Dict, state: GameState) -> Dict:
    response_text = ""
    tts = ""
    end_session = False

    room = state.maze[state.current_room]

    if intent == "start_game":
        state.current_room = 0
        state.inventory = []
        state.steps = 0
        response_text = f"Добро пожаловать в лабиринт! {room.description} Что вы хотите сделать?"
        tts = f"<speaker audio=\"alice-sounds-game-8-bit-1.opus\"> {response_text}"

    elif intent == "move":
        direction = entities.get("direction")
        if direction in room.paths:
            state.current_room = room.paths[direction]
            state.steps += 1
            new_room = state.maze[state.current_room]
            response_text = f"Вы пошли {direction}. {new_room.description}"
            if new_room.items:
                response_text += f" Вы нашли: {', '.join(new_room.items)}."
            if state.current_room == len(state.maze) - 1:
                response_text += " Поздравляем! Вы выбрались из лабиринта!"
                end_session = True
                tts = f"<speaker audio=\"alice-sounds-game-win-1.opus\"> {response_text}"
            else:
                tts = f"<speaker audio=\"alice-sounds-things-footsteps-1.opus\"> {response_text}"
        else:
            response_text = "Нельзя пойти в эту сторону."
            tts = f"<speaker audio=\"alice-sounds-things-bell.opus\"> {response_text}"

    elif intent == "take_item":
        item = entities.get("item")
        if item in room.items:
            state.inventory.append(item)
            room.items.remove(item)
            response_text = f"Вы взяли {item}."
            tts = f"<speaker audio=\"alice-sounds-things-pickup-1.opus\"> {response_text}"
        else:
            response_text = f"Здесь нет {item}."
            tts = f"<speaker audio=\"alice-sounds-things-bell.opus\"> {response_text}"

    elif intent == "show_inventory":
        if state.inventory:
            response_text = f"У вас есть: {', '.join(state.inventory)}."
        else:
            response_text = "Ваш инвентарь пуст."
        tts = f"<speaker audio=\"alice-sounds-things-inventory-1.opus\"> {response_text}"

    elif intent == "hint":
        if room.hints:
            response_text = random.choice(room.hints)
        else:
            response_text = "Подсказок нет."
        tts = f"<speaker audio=\"alice-sounds-human-whisper-1.opus\"> {response_text}"

    elif intent == "status":
        response_text = f"Вы в комнате {state.current_room + 1}. Шагов: {state.steps}."
        tts = f"<speaker audio=\"alice-sounds-things-bell.opus\"> {response_text}"

    else:
        response_text = "Не понял команду. Попробуйте сказать 'идти вперед' или 'взять ключ'."
        tts = f"<speaker audio=\"alice-sounds-things-bell.opus\"> {response_text}"

    save_sessions()
    return {
        "response": {
            "text": response_text,
            "tts": tts,
            "end_session": end_session
        },
        "session": {
            "session_id": state.session_id,
            "message_id": 0,
            "user_id": "user"
        },
        "version": "1.0"
    }

# Эндпоинт для Алисы
@app.post("/alice")
async def alice_webhook(request: Request):
    data = await request.json()
    session_id = data["session"]["session_id"]
    if session_id not in sessions:
        sessions[session_id] = GameState(session_id)

    state = sessions[session_id]
    command = data["request"]["command"].lower()

    # Простой парсинг интентов (в реальности использовать NLU Алисы)
    intent = None
    entities = {}

    if "начать" in command or "запустить" in command:
        intent = "start_game"
    elif "идти" in command or "пойти" in command:
        intent = "move"
        if "влево" in command:
            entities["direction"] = "влево"
        elif "вправо" in command:
            entities["direction"] = "вправо"
        elif "вперед" in command:
            entities["direction"] = "вперед"
        elif "назад" in command:
            entities["direction"] = "назад"
    elif "взять" in command:
        intent = "take_item"
        # Предполагаем, что предмет следующий после "взять"
        words = command.split()
        if len(words) > 1:
            entities["item"] = words[1]
    elif "инвентарь" in command or "есть" in command:
        intent = "show_inventory"
    elif "подсказка" in command:
        intent = "hint"
    elif "где" in command or "прогресс" in command:
        intent = "status"

    if intent:
        return handle_intent(intent, entities, state)
    else:
        return {
            "response": {
                "text": "Не понял команду.",
                "tts": "Не понял команду.",
                "end_session": False
            },
            "session": data["session"],
            "version": "1.0"
        }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=int(os.environ.get("PORT", 8000)))