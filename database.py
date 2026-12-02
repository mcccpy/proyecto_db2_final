import logging
import os

import certifi
from dotenv import load_dotenv
from pymongo import MongoClient
from pymongo.errors import PyMongoError


load_dotenv()
logger = logging.getLogger(__name__)
_client = None


def dbConnection():
    """Return the configured MongoDB database, or None when it is unavailable."""
    global _client

    mongo_uri = os.getenv("MONGO_URI")
    if not mongo_uri:
        logger.error("MONGO_URI no está configurada.")
        return None

    try:
        if _client is None:
            _client = MongoClient(mongo_uri, tlsCAFile=certifi.where(), serverSelectionTimeoutMS=5000)
        _client.admin.command("ping")
        return _client[os.getenv("DB_NAME", "dbb_products_app")]
    except PyMongoError:
        logger.exception("No se pudo conectar con MongoDB.")
        if _client is not None:
            _client.close()
            _client = None
        return None