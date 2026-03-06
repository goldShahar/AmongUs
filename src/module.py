from enum import Enum


class Status(Enum):
    created = 'CREATED'
    deleted = 'DELETED'

class Permissions(Enum):
    read = 'READ'
    readWrite = 'READWRITE'
