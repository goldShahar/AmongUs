create schema amongus;

create table amongus.mongo_dbs (
    id varchar primary key not null,
    db_name varchar not null,
    status varchar(7) not null,
    username varchar not null,
    creation_time timestamp without time zone not null
);

create table amongus.users (
    username varchar not null,
    password varchar not null,
    deployment_id varchar not null,
    permission_level varchar not null
);