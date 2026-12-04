# Run App

## Backend

```powershell
.\.venv\Scripts\Activate.ps1
uvicorn app.main:app --host 127.0.0.1 --port 8002
```

Health check:

```powershell
Invoke-RestMethod -Uri "http://127.0.0.1:8002/health"
```

Ingest sample documents:

```powershell
$body = @{ source_dir = "data/sample_docs" } | ConvertTo-Json
Invoke-RestMethod -Uri "http://127.0.0.1:8002/ingest" -Method Post -ContentType "application/json" -Body $body
```

## Frontend

```powershell
cd frontend
npm install
npm run dev -- --port 5174
```

Open:

```text
http://127.0.0.1:5174
```

If your backend runs on another port, create `frontend/.env`:

```env
VITE_API_BASE_URL=http://127.0.0.1:8002
```

## Tests

```powershell
.\.venv\Scripts\python.exe -m pytest tests -q
```
