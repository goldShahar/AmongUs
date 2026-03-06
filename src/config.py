from sqlalchemy import create_engine
from fastapi import FastAPI
from faker import Faker
import logging
import pymongo

app = FastAPI()


fake = Faker()

logging.basicConfig(level=logging.INFO)
LOGGER = logging.getLogger(__name__)

def get_db_engine():
    return create_engine('postgresql://postgres:postgres@localhost:5432/amongus_db')

while True:
    try:
        db_engine = get_db_engine().connect()
        if db_engine:
            break
    except Exception as e:
        LOGGER.warning(f'+++++Retrying to connect to db due to issue {e}+++++')


POSTGRES_DB_NAME = "amongus.mongo_dbs"
mongo_client = pymongo.MongoClient("mongodb://nraboy:password1234@localhost:27017")

POSTGRES_DB_USERS = "amongus.users"
