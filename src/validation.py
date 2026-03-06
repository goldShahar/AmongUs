import src.config as config
import src.module as module

def validated_username(username: str) -> bool:
    return len(username) > 3

def validated_db_name(db_name: str, username:str) -> bool:
    return (db_name[: len(username)] == username
            and len(db_name) > len(username)
            and db_name not in config.mongo_client.list_database_names())

def validated_password(password: str) -> bool:
    return len(password) > 3

def validated_permission_level(permission_level: str) -> bool:
    return permission_level in module.Permissions