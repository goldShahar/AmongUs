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

        deployment_id = config.fake.uuid4()
        query = f"INSERT INTO {config.POSTGRES_DB_NAME} (id, db_name, status, username, creation_time) VALUES (:id, :db_name, :status, :username, :creation_time)"
        params = {'id': deployment_id, 'db_name': db_name, 'status': module.Status.created.value, 'username': username,
                  'creation_time': datetime.today().strftime('%Y-%m-%d %H:%M:%S')}
        config.db_engine.execute(text(query), params)
        config.db_engine.commit()

        mongo_funcs.create_mongo_db(db_name)

        config.LOGGER.info(f"Created db, id: {deployment_id}")
        return 200, "created db", deployment_id

    return 404, "couldn't create db"


def get_all_db_info(deployment_id: str) -> str | None:
    if validation.does_id_exist(deployment_id) is not None:
        query = f"SELECT (id, username, db_name, status, creation_time) FROM {config.POSTGRES_DB_NAME} WHERE id = (:id)"
        params = {'id': deployment_id}
        result = config.db_engine.execute(text(query), params)
        return result.first()[0]
    else:
        return None


@crud_router.get("/{deployment_id}")
def get_deployment(deployment_id: str):
    result = get_all_db_info(deployment_id)
    if result:
        info_list = result.split(",")
        info_list.pop(1)
        return 200, "db exists", ",".join(info_list)
    else:
        return 404, "db doesn't exists"


@crud_router.put("/{deployment_id}")
def update_deployment_name(deployment_id: str, new_name: str):
    if validation.does_id_exist(deployment_id):
        db_info = get_all_db_info(deployment_id).split(",")
        username = db_info[1]
        old_name = db_info[2]

        if validation.validated_db_name(new_name, username):
            query = f"UPDATE {config.POSTGRES_DB_NAME} SET db_name = (:new_name) WHERE id = (:id)"
            params = {'id': deployment_id, 'new_name': new_name}
            config.db_engine.execute(text(query), params)
            config.db_engine.commit()

            mongo_funcs.change_db_name(old_name, new_name)

            return "OK", 200, deployment_id
        return 404, "new name is invalid"

    else:
        return 404, "id doesn't exist"


@crud_router.delete("/{deployment_id}")
def delete_deployment(deployment_id: str):
    if validation.does_id_exist(deployment_id):
        db_name = get_all_db_info(deployment_id).split(",").pop(2)
        print(db_name)

        if db_name in config.mongo_client.list_database_names():
            config.mongo_client.drop_database(db_name)
            query = f"UPDATE {config.POSTGRES_DB_NAME} SET status = (:status) WHERE id = (:id)"
            params = {'id': deployment_id, 'status': module.Status.deleted.value}
            config.db_engine.execute(text(query), params)
            config.db_engine.commit()

            mongo_funcs.delete_db(db_name)
            config.LOGGER.info(f"Deleted {db_name}")
            return "OK", 200, deployment_id

        else:
            return 404, "db doesn't exist"
    else:
        return 404, "id doesn't exist"


config.app.include_router(crud_router)

def start_server():
    print("starting server")
    uvicorn.run(config.app, host="localhost", port=8080)


if __name__ == "__main__":
    start_server()