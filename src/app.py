import src.mongo_funcs as mongo_funcs
import src.validation as validation
import src.config as config
import src.module as module

from fastapi import APIRouter
from datetime import datetime
from sqlalchemy import text
import uvicorn


crud_router = APIRouter(prefix="/deployments")


@crud_router.get("")
def new_deployment(db_name: str, username: str):
    if validation.validated_username(username) and validation.validated_db_name(db_name, username):
        config.LOGGER.info(f"Creating a new db")
        db_id = config.fake.uuid4()
        insert_query = f"INSERT INTO amongus.mongo_dbs (id, db_name, status, username, creation_time) VALUES (:id, :db_name, :status, :username, :creation_time)"
        params = {'id': db_id, 'db_name': db_name, 'status': module.Status.created.value, 'username': username,
                  'creation_time': datetime.today().strftime('%Y-%m-%d %H:%M:%S')}
        config.db_engine.execute(text(insert_query), params)
        config.db_engine.commit()

        mongo_funcs.create_mongo_db(db_name)
        config.LOGGER.info(f"Created db, id: {db_id}")
        return 200, "created db", db_id

    return 404, "couldn't create db"




config.app.include_router(crud_router)

def start_server():
    print("starting server")
    uvicorn.run(config.app, host="localhost", port=8080)


if __name__ == "__main__":
    start_server()