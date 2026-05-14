import json
from pathlib import Path
DATA_FILE = Path(__file__).resolve().parents[1] / 'data' / 'mock_data.json'
def load_mock_data():
    with open(DATA_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)
