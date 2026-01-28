# Test service - Folder Monitoring 
##  Установка

```bash
git clone <repo_url>
cd FolderMonitoring
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Создать .env
```bash
cp .env.example .env
```

## Запустить сервис
```bash
python -m src.main
```
## API и Swagger
- http://localhost:8000/docs
- http://localhost:8000/openapi.json

## Запуск тестов
```bash
python -m pytest tests -v
```