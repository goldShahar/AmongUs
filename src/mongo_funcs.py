import config


def create_mongo_db(db_name: str):
    db = config.mongo_client[db_name]
    db.create_collection(db_name)

def change_db_name(old_name: str, new_name: str):
    for collection in config.mongo_client[old_name].list_collection_names():
        config.mongo_client[new_name].create_collection(collection)
        for data_row in config.mongo_client[old_name][collection].find():
            config.mongo_client[new_name][collection].insert_one(data_row)

    config.mongo_client.drop_database(old_name)

def delete_db(db_name: str):
    config.mongo_client.drop_database(db_name)
