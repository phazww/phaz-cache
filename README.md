# phaz-cache — AI Cost & Latency Optimizer

> Прокси-сервер с семантическим кэшированием для AI-стартапов. Сокращает счета за OpenAI/Claude на 40–60% и ускоряет ответы с 5с до 100мс.

## 💰 Оффер

**«Срежем ваши расходы на LLM на 50% за 48 часов под ключ — $1,500»**

## 🚀 Быстрый старт

```bash
# 1. Клонировать
git clone https://github.com/phazww/phaz-cache.git
cd phaz-cache

# 2. Установить
pip install -r requirements.txt

# 3. Настроить
export OPENAI_API_KEY="sk-..."
export UPSTASH_REDIS_URL="your_redis_url"
export SEMANTIC_CACHE_ENABLED=true

# 4. Запустить
python proxy.py

# 5. Использовать
# Замените base_url в вашем коде на http://localhost:8080/v1
```

## 🔧 Как это работает

```
Ваше приложение → phaz-cache → OpenAI/Claude API
                      ↓
              Upstash Redis
         (векторный поиск)
```

1. Запрос приходит в прокси
2. Векторизуется (embeddings)
3. Поиск похожих запросов в Redis
4. Если схожесть > 0.95 → возврат кэша (100мс)
5. Если нет → запрос к LLM + сохранение в кэш

## 📊 Экономия

| Метрика | Без кэша | С phaz-cache |
|---|---|---|
| Стоимость 1K запросов | $15 | $7.50 |
| Среднее время ответа | 5.2с | 0.1с (кэш) |
| Нагрузка на API | 100% | 40-60% |

## 📁 Структура

```
phaz-cache/
├── proxy.py            # Прокси-сервер (FastAPI)
├── cache.py            # Семантический кэш (Redis + vectors)
├── calculator.py       # Калькулятор экономии
├── requirements.txt
└── README.md
```

## 🧮 Калькулятор экономии

```python
from calculator import estimate_savings

# Пример: стартап с 10K запросов/день
result = estimate_savings(
    requests_per_day=10000,
    avg_tokens=500,
    model="gpt-4o"
)

print(f"Экономия в месяц: ${result['monthly_savings']}")
print(f"Hit rate: {result['cache_hit_rate']}%")
```

## 🎯 Для кого

- AI-стартапы с большими счетами за LLM
- Чат-боты с повторяющимися вопросами
- RAG-системы
- Агенты с длинными диалогами

## 🤝 Оффер для клиентов

```
Сократите расходы на LLM на 40-60% за 48 часов:

✅ Прозрачный прокси (без изменений в коде)
✅ Семантический кэш (похожие запросы)
✅ Поддержка OpenAI, Anthropic, Gemini
✅ Мониторинг экономии в реальном времени
✅ Настройка под ключ за 2 дня

Цена: $1,500 под ключ
```

## 📞 Контакты

GitHub: github.com/phazww
Telegram: @phaz_dev

## 📄 Лицензия

MIT
