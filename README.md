# Вкратце:
### Эндпоинты:
- GET    /songs        — список всех песен
- GET    /songs/{id}   — одна песня по id
- POST   /songs        — добавить песню
- DELETE /songs/{id}   — удалить песню

### Запуск API:
  `pip install fastapi 'uvicorn[standard]'` <br>
  `uvicorn app:app --reload`

### Запуск n-gram модели и тыпы:
`cp .env.example .env` <br>
`pip install -r requirements.txt` <br>
`python main.py --csv dataset.csv --n-songs 100` <br>
