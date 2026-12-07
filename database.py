#pip install pymongo
#pip install certifi

import os
from pymongo import MongoClient
from dotenv import load_dotenv
import certifi

load_dotenv()  # lee MONGO_URI y MONGO_DB del archivo .env (si existe)

MONGO_URI = os.getenv('MONGO_URI', 'mongodb+srv://proyecto_accesos:4.HBuGwGtR44-sF@cluster0.vbiymxj.mongodb.net/proyecto_concecionaria')
MONGO_DB = os.getenv('MONGO_DB', 'proyecto_concecionaria')
ca = certifi.where()

def dbConnection():
    try:
        client = MongoClient(MONGO_URI, tlsCAFile=ca, serverSelectionTimeoutMS=5000)
        client.admin.command('ping')  # comprueba que Atlas responde de verdad
        db = client[MONGO_DB]
        return db
    except Exception as e:
        print("Error de conexión con la base de datos:", e)
        return None  # la app arranca igual y muestra el aviso "Sin conexión"
