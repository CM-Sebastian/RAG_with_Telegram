#Depndencias de logs
import logging

#Dependencias para usar telegram
import requests
import json
import time

#Dependencias del RAG
from src.config import AppConfig
from src.rag import PersonalRAG
from src.roles import get_role, menu_roles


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
    if not chat_id or not mensaje:
        raise ValueError("No existe chat_id o mensaje")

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



def lista_comandos(comandos: list):
    strComandos = "Todos los comandos disponibles:\n"
    for cmd in comandos:
        strComandos += f"{cmd}\n"

    return strComandos


def usuario_nombre(msg: dict) -> str:
    user = msg.get("message", {}).get("from", {})
    return user.get("username") or user.get("first_name") or "Usuario"


def inicio_chat():
    chat_id = None
    actualizacion = recibirActualizaciones(offset=None)
    if not actualizacion:
        return
    
    for msg in actualizacion:
        chat_id = msg["message"]["from"]["id"]

    enviarRespuesta(chat_id,"Inicio del chat, use: /help para listar los comandos")



def main():

    #Datos del RAG
    rol = get_role("5")

    #Datos necesarios para el chat
    offset = None
    chat_id = None
    comandos =  [
            
            "/help: Ayuda",
            "/roles: Mostrar roles"

    ]
    try:
        rag = PersonalRAG(config)
    except Exception as e:
        enviarRespuesta(chat_id, f"Sucedio un error:\n{e}")

    try:
        inicio_chat()
        while True:
            actualizacion = recibirActualizaciones(offset)
            for msg in actualizacion:
                if msg["update_id"] == offset:
                    continue

                offset = msg["update_id"]
                chat_id = msg["message"]["from"]["id"]
                print(msg)

                if not msg:
                    continue

                username = usuario_nombre(msg)
                match msg["message"]["text"]:
                    case "/start":
                        enviarRespuesta(chat_id, f"Hola {username}, bienvenido al bot. Usa /help para ver los comandos disponibles.")
                    case "/help":
                        enviarRespuesta(chat_id,lista_comandos(comandos))
                    case "/roles":
                        enviarRespuesta(chat_id,f"Seleccione un rol (Ingrese el numero):\n{menu_roles()}")
                    case "/1":
                        rol = get_role("1")
                        enviarRespuesta(chat_id, f"Rol cambiado a: {rol['label']}")
                    case "/2":
                        rol = get_role("2")
                        enviarRespuesta(chat_id, f"Rol cambiado a: {rol['label']}")
                    case "/3":
                        rol = get_role("3")
                        enviarRespuesta(chat_id, f"Rol cambiado a: {rol['label']}")
                    case "/4":
                        rol = get_role("4")
                        enviarRespuesta(chat_id, f"Rol cambiado a: {rol['label']}")
                    case "/5":
                        rol = get_role("5")
                        enviarRespuesta(chat_id, f"Rol cambiado a: {rol['label']}")
                    case "/6":
                        rol = get_role("6")
                        enviarRespuesta(chat_id, f"Rol cambiado a: {rol['label']}")
                    case "/help":
                        enviarRespuesta(chat_id,lista_comandos(comandos))
                    case "/roles":
                        enviarRespuesta(chat_id,f"Seleccione un rol (Ingrese el numero):\n{menu_roles()}")
                    case "/1":
                        rol = get_role("1")
                        enviarRespuesta(chat_id, f"Rol cambiado a: {rol['label']}")
                    case "/2":
                        rol = get_role("2")
                        enviarRespuesta(chat_id, f"Rol cambiado a: {rol['label']}")
                    case "/3":
                        rol = get_role("3")
                        enviarRespuesta(chat_id, f"Rol cambiado a: {rol['label']}")
                    case "/4":
                        rol = get_role("4")
                        enviarRespuesta(chat_id, f"Rol cambiado a: {rol['label']}")
                    case "/5":
                        rol = get_role("5")
                        enviarRespuesta(chat_id, f"Rol cambiado a: {rol['label']}")
                    case "/6":
                        rol = get_role("6")
                        enviarRespuesta(chat_id, f"Rol cambiado a: {rol['label']}")
                    case _:
                        enviarRespuesta(chat_id,"...")
                        respuestaIA = rag.ask(msg["message"]["text"],rol, username)
                        enviarRespuesta(chat_id,respuestaIA["answer"])
                    
            time.sleep(1)
    finally:
        rag.close()
main()
