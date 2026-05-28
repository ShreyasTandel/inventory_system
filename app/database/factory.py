from app.database.mongodb import MongoDatabase
from app.constants import DBType

class DatabaseFactory:
    @staticmethod
    def create_database(db_type: str, config: dict = None):
        if db_type == DBType.MONGO_DB.value:
            return MongoDatabase()
        else:
            raise ValueError("Unsupported database")