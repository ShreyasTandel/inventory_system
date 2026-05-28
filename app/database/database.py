from app.database.factory import DatabaseFactory
from app.config import settings
from app.constants import DBType

Database = DatabaseFactory.create_database(
    db_type=DBType.MONGO_DB.value
)