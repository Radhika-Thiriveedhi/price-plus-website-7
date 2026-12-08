# Local & Production Deployment Notes

## Installation
```bash
pip install -r requirements.txt
```

## Running with Flask CLI or Python
```bash
python run.py
```

## Persistent Directories
- `instance/pricepulse.db` — Primary SQLite ledger
- `uploads/` — User-submitted product images, receipt photos, and store proof documents
- `exports/` — Generated CSV comparison and shop scorecard exports
