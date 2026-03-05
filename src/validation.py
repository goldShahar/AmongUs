from sqlalchemy import text
import config

def validated_username(username: str) -> bool:
    return len(username) > 3

def validated_db_name(db_name: str, username:str) -> bool:
    return (db_name[: len(username)] == username
            and len(db_name) > len(username)
            and db_name not in config.mongo_client.list_database_names())

def does_id_exist(deployment_id: str) -> bool:
    query = f"SELECT (id) FROM {config.POSTGRES_DB_NAME} WHERE id = (:id)"
    params = {'id': deployment_id}
    return config.db_engine.execute(text(query), params).first()
