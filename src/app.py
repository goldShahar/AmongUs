import src.mongo_funcs as mongo_funcs
import src.validation as validation
import src.sql_funcs as sql_funcs
import src.app_auth as app_auth
import src.config as config
import src.module as module

from fastapi import APIRouter
import uvicorn


@config.app.get("/")
def read_current_user(username: app_auth.Annotated[str, app_auth.Depends(app_auth.get_current_username)]):
    return {"username": username}


crud_router = APIRouter(prefix="/deployments")

@crud_router.get("")
def new_deployment(username: app_auth.Annotated[str, app_auth.Depends(app_auth.get_current_username)],
                   db_name: str):
    if validation.validated_db_name(db_name, username):
        config.LOGGER.info(f"Creating a new db")

        deployment_id = sql_funcs.create_db(db_name, username)
        connect_user_to_deployment(username,deployment_id, module.Permissions.readWrite.value)
        mongo_funcs.create_mongo_db(db_name)

        config.LOGGER.info(f"Created db, id: {deployment_id}")
        return "OK", 200, deployment_id

    config.LOGGER.info("Couldn't create db due to invalid username or db name")
    return 404, "couldn't create db"


@crud_router.get("/{deployment_id}")
def get_deployment(username: app_auth.Annotated[str, app_auth.Depends(app_auth.get_current_username)],
                   deployment_id: str):
    result = sql_funcs.get_all_db_info(deployment_id)
    if result:
        info_list = result.split(",")
        info_list.pop(1)
        return 200, "deployment exists", ",".join(info_list)
    else:
        return 404, "deployment doesn't exists"


@crud_router.put("/{deployment_id}")
def update_deployment_name(username: app_auth.Annotated[str, app_auth.Depends(app_auth.get_current_username)],
                           deployment_id: str, new_name: str):
    if sql_funcs.does_deployment_exist(deployment_id):
        db_info = sql_funcs.get_all_db_info(deployment_id).split(",")
        old_name = db_info[2]

        if validation.validated_db_name(new_name, username):
            sql_funcs.update_db_name(deployment_id, new_name)
            mongo_funcs.change_db_name(old_name, new_name)

            config.LOGGER.info(f"Updated db name from {old_name} to {new_name}")
            return "OK", 200, deployment_id
        return 404, "new name is invalid"

    else:
        return 404, "deployment doesn't exist"


@crud_router.delete("/{deployment_id}")
def delete_deployment(username: app_auth.Annotated[str, app_auth.Depends(app_auth.get_current_username)],
                      deployment_id: str):
    if sql_funcs.get_db_admin(deployment_id) != username:
        return 404, "you don't have permissions"

    if sql_funcs.does_deployment_exist(deployment_id):
        db_name = sql_funcs.get_all_db_info(deployment_id).split(",").pop(2)

        if db_name in config.mongo_client.list_database_names():
            sql_funcs.update_db_status_to_delete(deployment_id, db_name)
            mongo_funcs.delete_db(db_name)

            config.LOGGER.info(f"Deleted {db_name}")
            return "Delete was successful", 204

        else:
            return 404, "db doesn't exist"
    else:
        return 404, "deployment doesn't exist"


@crud_router.get("/connection_string/{deployment_id}")
def get_connection_string(username: app_auth.Annotated[str, app_auth.Depends(app_auth.get_current_username)],
                          deployment_id: str):
    if sql_funcs.does_deployment_exist(deployment_id):
        db_name = sql_funcs.get_all_db_info(deployment_id).split(",").pop(2)
        return "OK", 200, f"mongodb+srv://{db_name}"

    else:
        return 404, "deployment doesn't exist"

config.app.include_router(crud_router)



user_router = APIRouter(prefix="/users")

@user_router.post("/")
def create_user(username: str, password: str):
    if validation.validated_username(username) and validation.validated_password(password):
        sql_funcs.add_user(username, password)
        config.LOGGER.info(f"Added user {username}:{password}")
        return "OK", 200, "Added user"

    return 404, "Username or password is invalid"


@user_router.post("/{username}")
def connect_user_to_deployment(username: app_auth.Annotated[str, app_auth.Depends(app_auth.get_current_username)],
                               deployment_id: str, permission_level: str = module.Permissions.read.value):
    if validation.validated_permission_level(permission_level) and sql_funcs.does_deployment_exist(deployment_id):
        sql_funcs.connect_user_to_deployment(username, deployment_id, permission_level)
        return "OK", 200, "Connected user to deployment"

    return 404, "Couldn't connect user to deployment"

config.app.include_router(user_router)



def start_server():
    print("starting server")
    uvicorn.run(config.app, host="localhost", port=8080)


if __name__ == "__main__":
    start_server()