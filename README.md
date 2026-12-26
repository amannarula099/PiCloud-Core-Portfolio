# PiCloud Core — Edge-Based Private Cloud Storage

**Aman Narula · Individual MCA capstone project · Thapar Institute of Engineering & Technology**

A self-hosted, multi-user personal cloud storage system originally developed for Raspberry Pi 5 using Django and Linux. This repository is a **sanitized, locally runnable academic portfolio**, derived from an archived PiCloud Core source snapshot. It is not the production server or a production deployment package.

**Live project:** [PiCloud Core](https://cloud.amannarula.com) (separate deployment; availability and access may vary).

## Application features demonstrated here

- Authenticated multi-user storage with per-user ownership checks.
- File upload, download, supported image/PDF preview and deletion.
- Folder creation, hierarchy, navigation and deletion.
- Per-user quota (5 GiB default) and storage usage tracking.
- Activity records for login, logout, uploads, downloads, previews, file deletion and folder operations.
- Django administration for viewing and adjusting user storage quotas.
- Local SQLite database and file storage, with a browser dashboard.

The original deployment also implemented email-based account workflows and administrator-approved OTP registration. Those authentication implementations, the live SMTP integration, and production access-control configuration are intentionally **not published**. The portfolio uses Django's standard local username/password authentication with no preconfigured account.

## Architecture

```mermaid
flowchart LR
    U[Browser] -->|Authenticated requests| D[Django application]
    D --> A[Accounts and profiles]
    D --> S[Storage and quotas]
    D --> L[Activity audit]
    A --> DB[(SQLite metadata)]
    S --> DB
    L --> DB
    S --> F[(Per-user file storage)]
    ADM[Django admin] --> A
```

The separately deployed project uses Raspberry Pi 5 (8 GB RAM), NVMe storage, ARM64 Linux, Gunicorn, Nginx, Cloudflare Tunnel for public application access and Tailscale for private administration. This is a high-level description only; the actual deployment rules and credentials are excluded.

## Source layout

| Directory | Purpose |
|---|---|
| `accounts/` | Profile/quota models, admin, local demonstration login/logout |
| `storage/` | Actual file and folder models, CRUD views, quota enforcement |
| `audit/` | Activity model, utility and per-user history view |
| `picloud/` | Sanitized Django settings and routing |
| `templates/` | Dashboard, activity, local login layout |
| `docs/` | Setup, scope and limitations |

## Run locally

Requires Python 3.12+, SQLite, and libmagic (e.g. `sudo apt install libmagic1` on Debian/Ubuntu). Install dependencies in a virtual environment. The example is for loopback-only development; do not expose Django's development server to the internet.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Set the generated value as `DJANGO_SECRET_KEY` in the private local `.env` file. Never commit it. Then:

```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver 127.0.0.1:8000
```

Open [http://localhost:8000](http://localhost:8000) and sign in using your own locally created account. Add a normal test user in Django admin if you want to compare isolation between users. Original template styling uses browser-loaded CSS/icon libraries, so full styling needs an internet connection.

```bash
python manage.py check
python manage.py test
```

See [scope and limitations](docs/SCOPE.md) for what was preserved, excluded and changed. No production credentials, database, uploads or infrastructure-specific settings are included. No open-source license has been assigned pending author review.
