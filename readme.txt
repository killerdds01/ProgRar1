# News Scraper & Aggregator (modulare)

## Requisiti
- Python 3.10+
- `pip install -r requirements.txt`

## Setup rapido
```bash
python -m venv venv
source venv/bin/activate # su Windows: venv\Scripts\activate
pip install -r requirements.txt
python -c "from app import create_app; from app.db import create_all; app=create_app(); create_all(); print('DB pronto')"
FLASK_APP=manage.py flask run # oppure: python manage.py