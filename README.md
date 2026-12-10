# Aufgabenverwaltung – Webbasierte Anwendungen

## Voraussetzungen

- Python 3.10 oder neuer
- MySQL-Server (z.B. MySQL Community Server), gestartet auf `localhost:3306`
- Internetverbindung (jQuery wird von code.jquery.com geladen)

## Datenbank einrichten

In `app/persistence.py` Benutzer und Passwort des MySQL-Servers eintragen:

```python
DB_USER = "root"
DB_PASSWORT = "passwort"
```

Die Datenbank `aufgaben` einmalig in MySQL anlegen (z.B. in MySQL Workbench):

```sql
CREATE DATABASE aufgaben;
```

Die Tabellen und die Standard-Kategorien (Schule, Arbeit, Privat) werden beim Start automatisch angelegt.

## Starten

```bash
python3 -m pip install -r requirements.txt
python3 main.py
```

Danach im Browser öffnen: http://localhost:8000
API-Dokumentation (automatisch von FastAPI): http://localhost:8000/docs

Siehe Projektdokumentation für ausführliche Projektbeschreibung, Aufgabenstellung und weitere Hinweise.