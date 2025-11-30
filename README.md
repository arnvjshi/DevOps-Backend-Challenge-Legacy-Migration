# Inventory Legacy Migration - Submission

This repository modernizes the legacy JSON-based inventory into a SQL-backed service and exposes a FastAPI REST API. The project supports a local SQLite fallback (for quick testing) and a PostgreSQL-backed deployment provided via Docker Compose. The repo includes Nginx reverse proxy configuration, a systemd unit template, and instructions for exposing the API publicly via `ngrok`.

Quick summary:
- `migrate.py` — create `inventory.db` from `categories.json` and `inventory.json`.
- `app/main.py` — FastAPI app exposing `GET /api/products` and `POST /api/order`.
- `lib.py` — legacy pricing logic (used by the API). Do not modify.
- `nginx/inventory.conf` — Nginx proxy config (proxy `/api/` to `127.0.0.1:8000`).
- `systemd/inventory.service` — systemd unit template (update `ExecStart` to your venv if needed).
- `screenshots/` — place required submission screenshots here.

Tech stack (what you'll run):

- FastAPI (Python web framework)
- Uvicorn (ASGI server)
- SQLAlchemy (ORM)
- PostgreSQL (production DB via Docker Compose)
- SQLite (local quick-testing fallback)
- Nginx (reverse proxy)
- Docker & Docker Compose (deployment)
- pgAdmin (DB UI)
- ngrok (public tunnel for submission screenshots)

Setup (Ubuntu/Debian or WSL) — run these commands from project root:

```bash
# 1) Create a Python venv and install requirements
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 2) Run migration to create the database (SQLite by default)
# If you are using the Docker Compose stack, migration runs automatically at container start.
python migrate.py

# 3) Test the API locally (development)
# run with uvicorn (or use systemd instructions below)
uvicorn app.main:app --host 127.0.0.1 --port 8000

# 4) Use the test script
./scripts/test_api.sh http://127.0.0.1:8000
```

systemd (recommended for production/testing):

1. Copy `systemd/inventory.service` to `/etc/systemd/system/inventory.service`.
2. Update `ExecStart` to point to your virtualenv's `uvicorn` or use the absolute python path, for example:

```
ExecStart=/home/ubuntu/.venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000
```

3. Reload systemd and enable service:

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now inventory.service
sudo systemctl status inventory.service
```

Nginx setup (Ubuntu/Debian):

```bash
sudo cp nginx/inventory.conf /etc/nginx/sites-available/inventory
sudo ln -s /etc/nginx/sites-available/inventory /etc/nginx/sites-enabled/inventory
sudo nginx -t
sudo systemctl restart nginx
```

Public access (example using ngrok):

1. Install ngrok and authenticate with your account.
2. Run `ngrok http 80` on the server where Nginx is listening.
3. A public URL like `https://xxxx.ngrok.io` will be provided. Use `https://xxxx.ngrok.io/api/products`.

Docker (recommended for this submission)

1. Build and start all services (Postgres, pgAdmin, app, Nginx, ngrok):

```bash
docker-compose up --build -d
```

2. Check logs for app:

```bash
docker-compose logs -f app
```

3. Access endpoints through local Nginx (or tunnel):

```
http://localhost/api/products
POST http://localhost/api/order
```

4. pgAdmin is available on `http://localhost:5050` (use `admin@example.com` / `admin` from compose file) — add server with host `db`, port `5432`, user `inventory_user`, password `inventory_pass`.

ngrok in Docker Compose

- Set your ngrok authtoken in the environment before bringing the stack up:

```bash
export NGROK_AUTHTOKEN=your_ngrok_authtoken_here
docker-compose up --build -d
```

- After containers start, query the ngrok local API to get the public URL:

```bash
curl -s http://127.0.0.1:4040/api/tunnels | jq -r '.tunnels[0].public_url'
```

- Use the returned URL like `https://xxxxx.ngrok.io/api/products` for public access and capture your screenshots.


Submission checklist:
- `inventory.db` or SQL schema (run `migrate.py` to generate `inventory.db`).
- `nginx/inventory.conf` (included).
- `systemd/inventory.service` (included, update ExecStart before enabling).
- `screenshots/db_proof.png`, `logic_proof.png`, `service_status.png`, `browser_proof.png` placed in `screenshots/`.

If you want, I can also:
- Run a quick unit test script (requires you to run the service),
- Help prepare commands to capture the required screenshots.

## Screenshots (place images in `screenshots/`)

Add the following images to the `screenshots/` folder. Each image is referenced below and will render in the README once the file exists.

- `screenshots/db_proof.png`

	![DB Proof](screenshots/db_proof.png)

	- Capture: Run the SQL JOIN query in pgAdmin or `psql` and screenshot the results.
	- SQL to run:

		```sql
		SELECT p.id, p.name, p.price, p.stock, c.id AS category_id, c.name AS category_name
		FROM products p
		JOIN categories c ON p.category_id = c.id
		ORDER BY p.id
		LIMIT 20;
		```

- `screenshots/logic_proof.png`

	![Logic Proof](screenshots/logic_proof.png)

	- Capture: POST an order to the API and screenshot the JSON response showing `total_price`.
	- Example (replace with your public ngrok URL if using tunneling):

		```bash
		curl -X POST "http://localhost/api/order" \
			-H "Content-Type: application/json" \
			-d '{"product_id":101,"quantity":2}'
		```

- `screenshots/service_status.png`

	![Service Status](screenshots/service_status.png)

	- Capture: `systemctl status inventory.service` (if using systemd) OR `docker-compose ps` showing the services running. Screenshot the terminal output.

- `screenshots/browser_proof.png`

	![Browser Proof](screenshots/browser_proof.png)

	- Capture: Open the public ngrok URL or `http://localhost/api/products` in a browser and screenshot the JSON output or page.

- `screenshots/docker_stack.png`

	![Docker Stack](screenshots/docker_stack.png)

	- Capture: `docker-compose ps` or `docker ps` showing `db`, `pgadmin`, `app`, and `nginx` running. Screenshot the terminal output.


