from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware

from app.api.lessons import router as lesson_router
from app.api.auth import router as auth_router
from app.api.admin import router as admin_router
from app.api.news import router as news_router
from app.api.users import router as users_router
from app.api.weather import router as weather_router
from app import models
from app.database import engine

models.Base.metadata.create_all(bind=engine)

app = FastAPI()

# Add CORS middleware
origins = [
    "http://localhost:5173", # The origin of the React frontend
    "http://localhost:3000", # Another common React dev port
    "http://127.0.0.1:5173",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Static + templates
app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")

# Routers
app.include_router(lesson_router)
app.include_router(auth_router, prefix="/auth", tags=["auth"])
app.include_router(admin_router, prefix="/admin", tags=["admin"])
app.include_router(news_router, prefix="/news", tags=["news"])
app.include_router(users_router, prefix="/users", tags=["users"])
app.include_router(weather_router, prefix="/weather", tags=["weather"])

@app.api_route("/", methods=["GET", "HEAD"], response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})
