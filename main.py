from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from routes.entrepreneur import router as entrepreneur_router
from routes.matching import router as matching_router


app = FastAPI()

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# API routes
app.include_router(
    entrepreneur_router,
    prefix="/api"
)

app.include_router(
    matching_router,
    prefix="/api"
)


# Serve frontend CSS, JS and images
app.mount(
    "/css",
    StaticFiles(directory="frontend/css"),
    name="css"
)

app.mount(
    "/js",
    StaticFiles(directory="frontend/js"),
    name="js"
)

app.mount(
    "/images",
    StaticFiles(directory="frontend/images"),
    name="images"
)


# Frontend pages
@app.get("/")
def home():
    return FileResponse("frontend/index.html")


@app.get("/index.html")
def index():
    return FileResponse("frontend/index.html")


@app.get("/login.html")
def login():
    return FileResponse("frontend/login.html")


@app.get("/register.html")
def register():
    return FileResponse("frontend/register.html")


@app.get("/dashboard.html")
def dashboard():
    return FileResponse("frontend/dashboard.html")


@app.get("/profile.html")
def profile():
    return FileResponse("frontend/profile.html")


@app.get("/scheme-details.html")
def scheme_details():
    return FileResponse("frontend/scheme-details.html")


@app.get("/home.html")
def home_page():
    return FileResponse("frontend/home.html")