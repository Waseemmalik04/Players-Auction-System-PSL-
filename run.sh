#!/bin/bash
cd "$(dirname "$0")"
[ -d backend/.venv ] || python3 -m venv backend/.venv
source backend/.venv/bin/activate
python -c "import fastapi" 2>/dev/null || pip install -r requirements.txt
[ -d frontend/node_modules ] || (cd frontend && npm install)
(cd backend && uvicorn main:app --host 127.0.0.1 --port 8000) &
(cd frontend && npm run dev) &
sleep 4; xdg-open http://localhost:5173 2>/dev/null || echo "Open http://localhost:5173"
wait
