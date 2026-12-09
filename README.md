# Vereins-Inventarverwaltung

Eine Webanwendung zur Inventarisierung und Ausleihe von Vereinsgegenständen (z. B. Zelte, Beamer, Werkzeuge, Festzubehör). Sie zeigt jederzeit den aktuellen Standort, den Verfügbarkeitsstatus, die vollständige Ausleihhistorie sowie alle überfälligen Ausleihen an.

## Funktionsumfang

- **Inventarverwaltung (CRUD):** Gegenstände anlegen, anzeigen, bearbeiten und löschen (mit eindeutiger Inventarnummer).
- **Ausleihe & Rückgabe:** Ausleihe mit Ausleihername (Freitext) und Fälligkeitsdatum sowie Rückgabe-Erfassung innerhalb von Datenbanktransaktionen.
- **Status & Übersicht:** Live-Status (`verfügbar`, `ausgeliehen`, `überfällig`), KPI-Übersicht, Volltextsuche und Status-Filter.
- **Ausleihhistorie:** Vollständige Chronik aller bisherigen und offenen Ausleihen pro Gegenstand.
- **Überfälligkeits-Ansicht:** Zentrale Liste aller offenen Ausleihen mit überschrittenem Fälligkeitsdatum inkl. Verzugstagen und direkter Schnellrückgabe.

## Setup & Start mit Docker

### Voraussetzungen
- Docker Desktop (inkl. Docker Compose)

### 1. Umgebungsvariablen anlegen
Kopiere die Vorlage `.env.example` zu `.env` und passe bei Bedarf Ports oder Zugangsdaten an:

```bash
cp .env.example .env
```

*(Hinweis für Windows: Falls Port `3306` lokal bereits durch eine andere MySQL-Instanz belegt ist, einfach in `.env` den Wert `MYSQL_PORT=3307` setzen.)*

### 2. Gesamte Anwendung starten
```bash
docker compose up --build
```

Nach dem Start sind folgende Dienste erreichbar:
- **Frontend (SvelteKit):** http://localhost:5173
- **Backend API & Swagger UI:** http://localhost:8000/docs

### 3. Anwendung stoppen / zurücksetzen
```bash
# Container stoppen (Daten bleiben im Volume erhalten)
docker compose down

# Container stoppen und Datenbank komplett zurücksetzen
docker compose down -v
```

## Architektur

Die Anwendung folgt einer 3-Schichten-Architektur mit drei isolierten Docker-Services (`frontend`, `backend`, `db`).

```mermaid
flowchart LR
    User[Browser / Vereinsmitglied] -->|HTTP :5173| FE[Frontend<br/>SvelteKit + TypeScript]
    User -->|REST / JSON :8000| BE[Backend<br/>FastAPI + Pydantic + SQLAlchemy]
    FE -.->|src/lib/api.ts| BE
    BE -->|SQL / InnoDB-Transaktionen :3306| DB[(MySQL 8.4)]
```

### Datenmodell (1:n-Beziehung)

```mermaid
erDiagram
    ITEMS ||--o{ LOANS : "hat Ausleihen"
    ITEMS {
        int id PK
        string inventory_number UK
        string name
        string category
        string location
        text description
        datetime created_at
    }
    LOANS {
        int id PK
        int item_id FK
        string borrower_name
        datetime borrowed_at
        date due_date
        datetime returned_at
    }
```

- Eine Ausleihe gilt als **offen**, solange `returned_at IS NULL`.
- Eine Ausleihe gilt als **überfällig**, wenn `returned_at IS NULL` und `due_date < heute`.
- Um Doppel-Ausleihen bei parallelen Anfragen zuverlässig zu verhindern, werden Ausleihe und Rückgabe transaktional mit Zeilensperre (`SELECT ... FOR UPDATE` / `with_for_update()`) auf InnoDB ausgeführt.

## API-Endpunkte & Geschäftsregeln

| Methode | Pfad | Beschreibung | Statuscodes |
| :--- | :--- | :--- | :--- |
| `GET` | `/items` | Alle Gegenstände inkl. aktuellem Status | `200` |
| `POST` | `/items` | Neuen Gegenstand anlegen | `201`, `400` (doppelte Inv.-Nr.) |
| `GET` | `/items/{id}` | Gegenstand inkl. kompletter Ausleihhistorie | `200`, `404` |
| `PUT` | `/items/{id}` | Stammdaten eines Gegenstands bearbeiten | `200`, `400`, `404` |
| `DELETE` | `/items/{id}` | Gegenstand löschen (gesperrt bei offener Ausleihe) | `204`, `404`, `409` |
| `POST` | `/items/{id}/borrow` | Gegenstand ausleihen (transaktional mit Row-Lock) | `201`, `404`, `409` |
| `POST` | `/items/{id}/return` | Offene Ausleihe zurückgeben (transaktional) | `200`, `404`, `409` |
| `GET` | `/loans/overdue` | Liste aller offenen, überfälligen Ausleihen | `200` |

## Projektstruktur

```text
vereins-inventar/
├── backend/                # FastAPI, SQLAlchemy-Modelle, Pydantic-Schemas
├── frontend/               # SvelteKit 2 (Svelte 5, TypeScript, zentraler API-Client)
├── docker-compose.yml      # Orchestrierung von db, backend und frontend
├── .env.example            # Konfigurationsvorlage ohne Zugangsdaten
└── README.md               # Projektdokumentation & Architekturdiagramme
```

## Technologie-Stack

- **Backend:** Python 3.12, FastAPI, Pydantic v2, SQLAlchemy 2.0, PyMySQL
- **Frontend:** SvelteKit 2, Svelte 5, TypeScript, Vite
- **Datenbank:** MySQL 8.4 (InnoDB)
- **Containerisierung:** Docker & Docker Compose