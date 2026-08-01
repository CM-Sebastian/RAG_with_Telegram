#Depndencias de logs
import logging

#Dependencias para usar telegram
import requests
import json
import time

#Dependencias del RAG
from src.config import AppConfig
from src.rag import PersonalRAG
from src.roles import get_role
from ..roles import get_role, menu_roles


logger = logging.getLogger("rag_app")

config = AppConfig()


def recibirActualizaciones(offset: str):

    parametro = {
        "chat_id": "",
        "text": "",
        "offset": offset
    }
    try:
        respuestaMensajes = requests.get(config.telegram_url + config.my_bot_token + "/getUpdates",params=parametro)
        actualizaciones = respuestaMensajes.json()
        return actualizaciones['result']
    except Exception as e:
        print(f"Error al recibir actualizaciones: {e}")
        return None

def enviarRespuesta(chat_id: str, mensaje: str):
    try:
        parametro = {
            "chat_id": chat_id,
            "text": mensaje
        }
        respuesta = requests.post(config.telegram_url + config.my_bot_token + "/sendMessage", data=parametro)
        return respuesta.json()
    except Exception as e:
        print(f"Error al enviar algo: {e}")
        return None

#Uso de RAG

def seleccionarRol(chat_id):
    enviarRespuesta(chat_id,f"Seleccione un rol (Ingrese el numero): {menu_roles()}")






def main():

    #Datos del RAG
    rol = get_role("5")

    #Datos necesarios para el chat
    offset = None
    chat_id = None

    try:
        rag = PersonalRAG(config)
    except Exception as e:
        enviarRespuesta(chat_id, f"Sucedio un error:\n{e}")

    try:
        while True:
            actualizacion = recibirActualizaciones(offset)
            for msg in actualizacion:
                if msg["update_id"] != offset:
                    offset = msg["update_id"]
                    chat_id = msg["message"]["from"]["id"]
                    print(msg)
                else:
                    continue

                
                match msg["message"]["text"]:
                    case "/1":
                        rol = get_role("1")
                        enviarRespuesta(chat_id, f"Rol cambiado a: {rol["label"]}")
                    case "/2":
                        rol = get_role("2")
                        enviarRespuesta(chat_id, f"Rol cambiado a: {rol["label"]}")
                    case "/3":
                        rol = get_role("3")
                        enviarRespuesta(chat_id, f"Rol cambiado a: {rol["label"]}")
                    case "/4":
                        rol = get_role("4")
                        enviarRespuesta(chat_id, f"Rol cambiado a: {rol["label"]}")
                    case "/5":
                        rol = get_role("5")
                        enviarRespuesta(chat_id, f"Rol cambiado a: {rol["label"]}")
                    case "/3":
                        rol = get_role("6")
                        enviarRespuesta(chat_id, f"Rol cambiado a: {rol["label"]}")
                    case "/roles":
                        seleccionarRol(chat_id)
                    case _:
                        respuestaIA = rag.ask(msg["message"]["text"],rol)
                        enviarRespuesta(chat_id,respuestaIA["answer"])
                    
            time.sleep(1)
    finally:
        rag.close()
main()
