#pip install pymongo
#pip install certifi

from pymongo import MongoClient
import certifi

MONGO_URI = 'mongodb+srv://proyecto_accesos:4.HBuGwGtR44-sF@cluster0.vbiymxj.mongodb.net/proyecto_concecionaria'
ca = certifi.where()

def dbConnection(): 
    try: 
        client = MongoClient(MONGO_URI) 
        db = client['db_productos_app'] 
        return db 
    except Exception as e:
        print("Error de conexión con la base de datos:", e)

 
