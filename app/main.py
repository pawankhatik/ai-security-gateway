from fastapi import FastAPI, Request, Form, Depends
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from starlette.middleware.sessions import SessionMiddleware
from fastapi.staticfiles import StaticFiles
from datetime import datetime

from app.security.masking import mask_pii
from app.llm.router import route_to_llm

app = FastAPI()

app.add_middleware(SessionMiddleware, secret_key="super-secret-key")

app.mount("/static", StaticFiles(directory="static"), name="static")

templates = Jinja2Templates(directory="templates")

# Fake users
USERS = {
    "admin": {"password": "admin123", "role": "admin"},
    "user": {"password": "user123", "role": "standard"},
}

TOKEN_USAGE = 0
TOKEN_USAGE = 0
PROMPT_LOGS = []


def get_current_user(request: Request):
    user = request.session.get("user")
    if not user:
        return None
    return user


@app.get("/", response_class=HTMLResponse)
def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})


@app.post("/login")
def login(request: Request, username: str = Form(...), password: str = Form(...)):
    if username in USERS and USERS[username]["password"] == password:
        request.session["user"] = username
        request.session["role"] = USERS[username]["role"]
        return RedirectResponse("/dashboard", status_code=302)
    return RedirectResponse("/", status_code=302)


@app.get("/dashboard", response_class=HTMLResponse)
def dashboard(request: Request):
    user = get_current_user(request)
    if not user:
        return RedirectResponse("/")
    return templates.TemplateResponse("dashboard.html", {
        "request": request,
        "user": user,
        "role": request.session.get("role"),
        "tokens": TOKEN_USAGE
    })


@app.post("/chat")
async def chat(request: Request, message: str = Form(...), ai_provider: str = Form(...)):
    global TOKEN_USAGE, PROMPT_LOGS

    user = get_current_user(request)
    if not user:
        return RedirectResponse("/")

    masked = mask_pii(message)

    response = route_to_llm(masked)

    TOKEN_USAGE += len(message.split())

    # Log entry
    PROMPT_LOGS.append({
        "username": user,
        "prompt": message,
        "masked_prompt": masked,
        "ai": ai_provider,
        "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    })

    return templates.TemplateResponse("dashboard.html", {
        "request": request,
        "user": user,
        "role": request.session.get("role"),
        "response": response,
        "tokens": TOKEN_USAGE
    })


@app.get("/admin", response_class=HTMLResponse)
def admin_panel(request: Request):
    if request.session.get("role") != "admin":
        return RedirectResponse("/dashboard")

    return templates.TemplateResponse("admin.html", {
        "request": request,
        "tokens": TOKEN_USAGE,
        "logs": PROMPT_LOGS
    })


@app.get("/logout")
def logout(request: Request):
    request.session.clear()
    return RedirectResponse("/")