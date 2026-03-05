from sqlalchemy import create_engine
from datetime import datetime
from sqlalchemy import text
from faker import Faker
import logging


import mongo_funcs
import validtion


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



def new_deployment(db_name: str, username: str):
    if validtion.validated_username(username) and validtion.validated_db_name(db_name, username):
        LOGGER.info(f"Creating a new db")
        db_id = fake.uuid4()
        insert_query = f"INSERT INTO amongus.mongo_dbs (id, db_name, status, username, creation_time) VALUES (:id, :db_name, :status, :username, :creation_time)"
        params = {'id': db_id, 'db_name': db_name, 'status': 'CREATED', 'username': username,
                  'creation_time': datetime.today().strftime('%Y-%m-%d %H:%M:%S')}
        db_engine.execute(text(insert_query), params)

        mongo_funcs.create_mongo_db(db_name)
        LOGGER.info(f"Created db, id: {db_id}")
        return 200, "created db", db_id

    else:
        return 404, "couldn't create db"


new_deployment("user555-db-name", "user555")