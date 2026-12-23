# Vereins-Inventarverwaltung

Eine Webanwendung zur Inventarisierung und Ausleihe von Vereinsgegenständen (z. B. Zelte, Beamer, Werkzeuge, Festzubehör). Sie zeigt jederzeit den aktuellen Standort, den Verfügbarkeitsstatus, die vollständige Ausleihhistorie sowie alle überfälligen Ausleihen an.

## Funktionsumfang

- **Inventarverwaltung (CRUD):** Gegenstände anlegen, anzeigen, bearbeiten und löschen (mit eindeutiger Inventarnummer).
- **Ausleihe & Rückgabe:** Ausleihe mit Ausleihername (Freitext) und Fälligkeitsdatum sowie Rückgabe-Erfassung innerhalb von Datenbanktransaktionen.
- **Status & Übersicht:** Live-Status (`verfügbar`, `ausgeliehen`, `überfällig`), KPI-Karten, Volltextsuche und Status-Filter.
- **Ausleihhistorie:** Vollständige Chronik aller bisherigen und offenen Ausleihen pro Gegenstand.
- **Überfälligkeits-Ansicht:** Zentrale Liste aller offenen Ausleihen mit überschrittenem Fälligkeitsdatum inkl. Verzugstagen und direkter Schnellrückgabe.
- **Einheitliches Datumsformat:** Alle Datumsangaben im Frontend werden im Format `TT.MM.JJJJ` dargestellt.

## Setup & Start mit Docker

### Voraussetzungen

- Docker Desktop (inkl. Docker Compose)

### 1. Umgebungsvariablen anlegen

Kopiere die Vorlage `.env.example` zu `.env` und passe bei Bedarf Ports oder Zugangsdaten an:

```bash
# macOS / Linux / PowerShell
cp .env.example .env
```

*(Hinweis für Windows: Falls Port `3306` lokal bereits durch eine andere MySQL-Instanz belegt ist, einfach in `.env` den Wert `MYSQL_PORT=3307` setzen. Der interne Port zwischen Backend und Datenbank bleibt `3306`.)*

### 2. Gesamte Anwendung starten

```bash
docker compose up --build
```

Nach dem Start sind folgende Dienste erreichbar:

- **Frontend (SvelteKit):** http://localhost:5173
- **Backend API & Swagger UI:** http://localhost:8000/docs
- **Healthcheck:** http://localhost:8000/health

### 3. Anwendung stoppen / zurücksetzen

```bash
# Container stoppen (Daten bleiben im Volume erhalten)
docker compose down

# Container stoppen und Datenbank komplett zurücksetzen
docker compose down -v
```

### Konfiguration (`.env`)

| Variable | Standard | Beschreibung |
| :--- | :--- | :--- |
| `MYSQL_ROOT_PASSWORD` | *(Pflichtwert)* | Root-Passwort für den MySQL-Container (wird auch in `DATABASE_URL` genutzt) |
| `MYSQL_DATABASE` | *(Pflichtwert)* | Name der Datenbank (z. B. `inventar_db`) |
| `MYSQL_PORT` | `3306` | Extern auf dem Host freigegebener MySQL-Port |
| `CORS_ORIGINS` | `http://localhost:5173` | Erlaubte Origin(s) für Cross-Origin-Anfragen ans Backend (kommagetrennt) |
| `VITE_API_URL` | `http://localhost:8000` | Basis-URL der Backend-API für den Browser |

## Architektur

Die Anwendung folgt einer 3-Schichten-Architektur mit drei isolierten Docker-Services (`frontend`, `backend`, `db`). Beim Start wartet `backend` über den Healthcheck auf die Bereitschaft von `db` und legt benötigte Tabellen automatisch an.

```mermaid
flowchart LR
    Browser["Browser"] -->|":5173"| Frontend["frontend<br/>SvelteKit 2 / Svelte 5<br/>TypeScript, Vite"]
    Browser -->|"REST-API :8000"| Backend["backend<br/>FastAPI<br/>Pydantic v2, SQLAlchemy 2.0"]
    Backend -->|"PyMySQL :3306"| DB[("db<br/>MySQL 8.4 / InnoDB<br/>Volume: db-data")]
```

### Datenmodell (1:n-Beziehung)

```mermaid
erDiagram
    items ||--o{ loans : "hat"

    items {
        int id PK "auto_increment"
        varchar inventory_number UK "max. 50, not null, index"
        varchar name "max. 150, not null"
        varchar category "max. 100, nullable"
        varchar location "max. 150, nullable"
        text description "nullable"
        datetime created_at "not null (UTC)"
    }

    loans {
        int id PK "auto_increment"
        int item_id FK "not null, index, ON DELETE CASCADE"
        varchar borrower_name "max. 150, not null"
        datetime borrowed_at "not null (UTC)"
        date due_date "not null"
        datetime returned_at "nullable (UTC)"
    }
```

- Eine Ausleihe gilt als **offen**, solange `returned_at IS NULL`.
- Eine Ausleihe gilt als **überfällig**, wenn `returned_at IS NULL` und `due_date < heute`.
- Um Doppel-Ausleihen und Konflikte bei parallelen Anfragen zu verhindern, laufen **Ausleihe, Rückgabe und Löschen** transaktional mit Zeilensperre (`SELECT ... FOR UPDATE` / `with_for_update()`) auf InnoDB.
- Beim Löschen eines Gegenstands ohne offene Ausleihe werden zugehörige zurückgegebene Ausleihen per `ON DELETE CASCADE` mit entfernt.

## API-Endpunkte & Geschäftsregeln

| Methode | Pfad | Beschreibung | Statuscodes |
| :--- | :--- | :--- | :--- |
| `GET` | `/health` | Erreichbarkeitsprüfung des Backends | `200` |
| `GET` | `/items` | Alle Gegenstände inkl. aktuellem Status | `200` |
| `POST` | `/items` | Neuen Gegenstand anlegen | `201`, `400` (doppelte Inv.-Nr.), `422` |
| `GET` | `/items/{item_id}` | Gegenstand inkl. kompletter Ausleihhistorie | `200`, `404` |
| `PUT` | `/items/{item_id}` | Stammdaten eines Gegenstands bearbeiten | `200`, `400`, `404`, `422` |
| `DELETE` | `/items/{item_id}` | Gegenstand löschen (gesperrt bei offener Ausleihe) | `204`, `404`, `409` |
| `POST` | `/items/{item_id}/borrow` | Gegenstand ausleihen (transaktional mit Row-Lock) | `201`, `404`, `409`, `422` |
| `POST` | `/items/{item_id}/return` | Offene Ausleihe zurückgeben (transaktional) | `200`, `404`, `409` |
| `GET` | `/loans/overdue` | Liste aller offenen, überfälligen Ausleihen | `200` |

## Projektstruktur

```text
vereins-inventar/
├── backend/
│   ├── Dockerfile                            # Python-3.12-Image mit Uvicorn (--reload)
│   ├── requirements.txt                      # FastAPI, SQLAlchemy, PyMySQL & Abhängigkeiten
│   ├── database.py                           # SQLAlchemy-Engine, Session-Dependency & DB-Warteschleife
│   ├── models.py                             # ORM-Modelle (Item, Loan) inkl. 1:n-Relation & Cascade
│   ├── schemas.py                            # Pydantic-v2-Schemas & Eingabevalidierung
│   └── main.py                               # FastAPI-App, CORS & alle REST-Endpunkte
├── frontend/
│   ├── .gitignore                            # Ignoriert lokale Frontend-Build-/Paketordner
│   ├── Dockerfile                            # Node-20-Image für Vite-Dev-Server
│   ├── package.json                          # Abhängigkeiten & Skripte (dev, build, check)
│   ├── svelte.config.js                      # SvelteKit-Konfiguration (Runes-Modus aktiv)
│   ├── tsconfig.json                         # TypeScript-Konfiguration
│   ├── vite.config.ts                        # Vite-Konfiguration
│   └── src/
│       ├── app.d.ts                          # SvelteKit-/TypeScript-Typdeklarationen
│       ├── app.html                          # HTML-Grundgerüst
│       ├── lib/
│       │   ├── api.ts                        # Zentraler API-Client, Typen & formatDate()
│       │   └── ItemForm.svelte               # Wiederverwendbares Formular (Anlegen & Bearbeiten)
│       └── routes/
│           ├── +layout.svelte                # Globales Layout, Navigation & Basis-Styling
│           ├── +page.svelte                  # Inventarübersicht mit KPI-Karten, Suche & Filtern
│           ├── overdue/
│           │   └── +page.svelte              # Überfällige Ausleihen inkl. Schnellrückgabe
│           └── items/
│               ├── new/
│               │   └── +page.svelte          # Seite „Neuer Gegenstand“
│               └── [id]/
│                   ├── +page.svelte          # Detailseite mit Ausleihe, Rückgabe & Historie
│                   └── edit/
│                       └── +page.svelte      # Seite „Gegenstand bearbeiten“
├── docker-compose.yml                        # Orchestrierung von db, backend und frontend
├── .env.example                              # Konfigurationsvorlage ohne echte Zugangsdaten
├── .gitignore                                # Schließt .env, node_modules, __pycache__ etc. aus
└── README.md                                 # Projektdokumentation & Architekturdiagramme
```

## Bewusste Abgrenzung

- **Keine Authentifizierung / Benutzerkonten:** Gemäß Aufgabenstellung sind alle API-Endpunkte ohne Login oder Token direkt aufrufbar.
- **Ausleiher als Freitext:** Ausleihende Personen werden direkt als Name erfasst, ohne separate Mitgliederverwaltung.
- **Vereinfachtes Datenmodell:** Fokus auf ein Hauptobjekt (`Item`) mit verknüpfter Ausleihhistorie (`Loan`).

## Technologie-Stack

- **Backend:** Python 3.12, FastAPI, Pydantic v2, SQLAlchemy 2.0, PyMySQL
- **Frontend:** SvelteKit 2, Svelte 5, TypeScript, Vite
- **Datenbank:** MySQL 8.4 (InnoDB)
- **Containerisierung:** Docker & Docker Compose