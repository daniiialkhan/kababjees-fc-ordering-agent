**Kababjees Fried Chicken — Ordering Agent**

This repository contains a simple conversational food-ordering agent for "Kababjees" built with a FastAPI backend and a Chainlit frontend. The agent supports browsing a menu, adding/removing items from a cart (managed in chat context), and placing orders persisted to a SQLite database.

**Quick Summary**:
- **Backend**: `backend/` — FastAPI app, SQLAlchemy models, order persistence to `kababjees.db`.
- **Frontend**: `frontend/` — Chainlit app that talks to the backend.
- **DB**: SQLite database initialized via `backend/database.py`.

**Features**
- **Menu**: Pre-populated menu items inserted at startup by `init_menu()`.
- **Chat-based ordering**: The assistant maintains per-chat context and cart state.
- **Order persistence**: Placed orders are saved to the `orders` table in SQLite.

**Repository Layout**
- `backend/` : FastAPI backend
  - `main.py` : API routes and FastAPI app
  - `agent.py` : Agent logic (chat sessions, cart handling, order placement)
  - `database.py` : SQLAlchemy models and `init_menu()` initializer
  - `models.py` : Pydantic request/response models
  - `requirements.txt` : Backend Python dependencies
- `frontend/` : Chainlit UI client
  - `app.py` : Chainlit app that forwards messages to the backend
  - `requirements.txt` : Frontend Python dependencies
- `.env` : Environment variables (contains `GEMINI_API_KEY` etc.)

**Requirements**
- Python 3.10 or newer recommended.
- On Windows PowerShell, use the commands below. Adjust `pip`/`python` if using a virtual environment.

**Backend Setup & Run**
- Install backend dependencies:
  - `pip install -r backend/requirements.txt`

- (Optional) Create and edit `.env` in project root to set environment variables:
  - `GEMINI_API_KEY` — your generative model API key (sensitive; do not commit)
  - `BACKEND_URL` — backend base URL used by frontend (default `http://localhost:8000`)

- Run the backend locally (development):
  - `uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000`

Notes:
- On first run `backend/database.py` will create `kababjees.db` and populate menu items via `init_menu()`.

**Frontend (Chainlit) Setup & Run**
- Install frontend dependencies:
  - `pip install -r frontend/requirements.txt`

- Run Chainlit locally (recommended):
  - `chainlit run frontend/app.py`

The frontend will create a unique chat session per user and forward messages to `BACKEND_URL`.

**API Endpoints (Backend)**
- `GET /` : Health check — returns a simple running message.
- `POST /chat` : Main chat endpoint.
  - Request body: `{"chat_id": "<uuid>", "message": "<user message>"}`
  - Response: `AgentResponse` (`response`, `cart_items`, `total`)
- `GET /menu` : Returns the current menu (items with availability=1).
- `GET /chat/history/{chat_id}` : Returns chat session history (for debugging/monitoring).

Note: The frontend attempts to call `DELETE /cart/{chat_id}` on chat end; this endpoint is not present in the backend `main.py` file by default. If you want automatic cart clearing on chat end, consider adding a small route that calls `agent.clear_chat_session(chat_id)`.

**Example: curl commands**
- Get menu:
  - `curl http://localhost:8000/menu`
- Send a chat message:
  - `curl -X POST http://localhost:8000/chat -H "Content-Type: application/json" -d '{"chat_id":"<id>","message":"Show me the menu"}'`

**Database**
- SQLite file: `kababjees.db` (created in the `backend` working directory when the app runs).
- Tables are defined in `backend/database.py` with SQLAlchemy.

**Development Notes & TODOs**
- `agent.py` contains the conversational logic and references a generative model API. The code in the repository currently contains placeholder/omitted sections — review and supply your model key in `.env` if you intend to use remote LLMs.
- Secure your `GEMINI_API_KEY` and never commit it to source control.
- Consider adding unit tests or integration tests for endpoints in `backend/`.

**Troubleshooting**
- If the menu doesn't appear, ensure `kababjees.db` was created and populated. Re-run the backend; `init_menu()` runs at the bottom of `database.py`.
- If the frontend cannot reach the backend, confirm `BACKEND_URL` is correct and that CORS is allowed (the backend currently sets `allow_origins=["*"]`).

**License**
- MIT License — feel free to adapt and extend.

**Contributing / Next Steps**
- Implement missing endpoint(s) the frontend expects (e.g., `DELETE /cart/{chat_id}`).
- Harden production settings: use a proper DB, add auth, rate limits, and secure API keys.

---
If you'd like, I can also:
- add a `DELETE /cart/{chat_id}` endpoint to the backend
- implement simple unit tests for the API
- or redact/rotate the placeholder API key in `.env`

Enjoy building with the agent — tell me what you'd like me to do next.
