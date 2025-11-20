import os, json, requests
from dotenv import load_dotenv
load_dotenv()

# ==== Настройки окружения ====
BASE_URL = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
API_KEY = os.getenv("OPENAI_API_KEY")

if not API_KEY:
    raise RuntimeError("OPENAI_API_KEY не задан в окружении")

CHAT_URL = f"{BASE_URL}/chat/completions"


# ==== Загружаем FAQ.json ====
FAQ_FILE = "FAQ.json"
faq_data = []

if os.path.exists(FAQ_FILE):
    with open(FAQ_FILE, "r", encoding="utf-8") as f:
        faq_data = json.load(f)
else:
    print("⚠ ВНИМАНИЕ: FAQ.json не найден. Бот будет работать без FAQ.")


# ==== Системное сообщение ====
SYSTEM_PROMPT = (
    "Ты AI-консультант Банка. "
    "У тебя есть список FAQ (вопрос-ответ). "
    "Клиент задает вопрос: "
    "Задача: "
    "1. Найди наиболее похожий вопрос из FAQ. "
    "2. Если нашел — дай готовый ответ, не придумывай новый. "
    "3. Если нет ничего похожего, ответь строго: "
    "\"Пожалуйста, свяжитесь по этому вопросу с оператором по номеру 9090.\""
)



# ==== Поиск в FAQ ====
def search_faq(question: str):
    question_lower = question.lower()
    for entry in faq_data:
        if question_lower in entry["question"].lower():
            return entry["answer"]
    return None


# ==== Отправка запроса в LLM ====
def ask_llm(question: str) -> str:

    # 1) Сначала ищем ответ в FAQ.json
    faq_answer = search_faq(question)
    if faq_answer:
        return faq_answer

    # 2) Если в FAQ нет — обращаемся к модели
    payload = {
        "model": MODEL,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": question},
        ],
        "temperature": 0.2,
    }

    try:
        resp = requests.post(
            CHAT_URL,
            headers={
                "Authorization": f"Bearer {API_KEY}",
                "Content-Type": "application/json"
            },
            data=json.dumps(payload),
            timeout=60
        )
        resp.raise_for_status()
        obj = json.loads(resp.text)
        return obj["choices"][0]["message"]["content"].strip()

    except requests.exceptions.RequestException as e:
        return f"Ошибка запроса: {e}"


# ==== Основной цикл бота ====
def main():
    print("Банковский консультант запущен. Задайте вопрос (или /exit):")

    while True:
        try:
            q = input("\nВы: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nДо свидания!"); break

        if not q:
            continue

        if q.lower() in ("/exit", "exit", "quit"):
            print("До свидания!"); break

        print(f"\nБот: {ask_llm(q)}")


if __name__ == "__main__":
    main()
