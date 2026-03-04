create schema amongus;

create table amongus.amongus_schema (
    id int not null primary key,
    db_name varchar,
    status varchar(7),
    username varchar,
    creation_time timestamp
);