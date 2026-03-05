create schema amongus;

create table amongus.mongo_dbs (
    id varchar primary key not null,
    db_name varchar not null,
    status varchar(7) not null,
    username varchar not null,
    creation_time timestamp without time zone not null
);