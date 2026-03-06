import src.config as config
import src.module as module

from datetime import datetime
from sqlalchemy import text


def does_deployment_exist(deployment_id: str) -> bool:
    query = f"SELECT (id) FROM {config.POSTGRES_DB_NAME} WHERE id = (:id)"
    params = {'id': deployment_id}
    return config.db_engine.execute(text(query), params).first()


def get_all_db_info(deployment_id: str) -> str | None:
    if does_deployment_exist(deployment_id) is not None:
        query = f"SELECT (id, username, db_name, status, creation_time) FROM {config.POSTGRES_DB_NAME} WHERE id = (:id)"
        params = {'id': deployment_id}
        result = config.db_engine.execute(text(query), params)
        return result.first()[0]
    else:
        return None

def get_db_admin(deployment_id: str) -> str:
    return get_all_db_info(deployment_id).split(",")[1]


def create_db(db_name: str, username: str) -> str:
    deployment_id = config.fake.uuid4()
    query = f"INSERT INTO {config.POSTGRES_DB_NAME} (id, db_name, status, username, creation_time) VALUES (:id, :db_name, :status, :username, :creation_time)"
    params = {'id': deployment_id, 'db_name': db_name, 'status': module.Status.created.value, 'username': username,
              'creation_time': datetime.today().strftime('%Y-%m-%d %H:%M:%S')}
    config.db_engine.execute(text(query), params)
    config.db_engine.commit()

    return deployment_id

def update_db_name(deployment_id: str, new_name: str):
    query = f"UPDATE {config.POSTGRES_DB_NAME} SET db_name = (:new_name) WHERE id = (:id)"
    params = {'id': deployment_id, 'new_name': new_name}
    config.db_engine.execute(text(query), params)
    config.db_engine.commit()

def update_db_status_to_delete(deployment_id: str, db_name: str):
    config.mongo_client.drop_database(db_name)
    query = f"UPDATE {config.POSTGRES_DB_NAME} SET status = (:status) WHERE id = (:id)"
    params = {'id': deployment_id, 'status': module.Status.deleted.value}
    config.db_engine.execute(text(query), params)
    config.db_engine.commit()


def add_user(username: str, password: str):
    query = (f"INSERT INTO {config.POSTGRES_DB_USERS} (username, password) "
             f"VALUES (:username, :password)")
    params = {'username': username, 'password': password}
    config.db_engine.execute(text(query), params)
    config.db_engine.commit()

def get_password(username: str) -> str:
    query = f"SELECT (password) FROM {config.POSTGRES_DB_USERS} WHERE username = (:username)"
    params = {'username': username}
    return config.db_engine.execute(text(query), params).first()[0]

def connect_user_to_deployment(username: str, deployment_id: str, permission_level: str):
    params = {'deployment_id': deployment_id, 'permission_level': permission_level, 'username': username}
    query = (f"UPDATE {config.POSTGRES_DB_USERS} "
             f"SET deployment_id = (:deployment_id) "
             f"WHERE username = (:username)")
    config.db_engine.execute(text(query), params)

    query = (f"UPDATE {config.POSTGRES_DB_USERS} "
             f"SET permission_level = (:permission_level) "
             f"WHERE username = (:username)")
    config.db_engine.execute(text(query), params)
    config.db_engine.commit()