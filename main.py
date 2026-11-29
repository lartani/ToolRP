from fastapi import FastAPI
from routers.packs import router as packs_router

app = FastAPI()

app.include_router(packs_router)