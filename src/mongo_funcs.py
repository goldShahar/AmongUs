import config


def create_mongo_db(db_name: str):
    db = config.mongo_client[db_name]
    db.create_collection(db_name)
