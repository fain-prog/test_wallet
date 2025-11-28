from fastapi import FastAPI
from app.api import router as wallets_router

app = FastAPI(title='Wallets API')
app.include_router(wallets_router)


@app.on_event('startup')
async def startup():
    # nothing special for now
    pass
