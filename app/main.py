from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import items
from app.routers import categories
from app.routers import collections
from app.routers import bins
from app.routers import locations
from app.routers import themes
from app.routers import manufacturers

app = FastAPI(title="Holiday Inventory API")
app.include_router(items.router)
app.include_router(categories.router)
app.include_router(collections.router)
app.include_router(bins.router)
app.include_router(locations.router)
app.include_router(themes.router)
app.include_router(manufacturers.router)

@app.get("/")
def health_check():
    return {"status": "ok"}


origins = [
    "http://localhost:5174",
    "http://127.0.0.1:5174",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
