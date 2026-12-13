from fastapi import FastAPI
from .logger import logger
from .models.profile import Base
from .db.db_config import engine

Base.metadata.create_all(bind = engine)

app = FastAPI()

@app.get('/health')
def get_health():
    logger.info("Health endpoint engaged")
    return {'status': 'healthy'}