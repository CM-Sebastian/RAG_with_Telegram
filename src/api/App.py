# Dependencias de logs y red
import json
import logging
import sys
import time

import requests

from src.config import AppConfig
from src.ingest import ingest_documents
from src.rag import PersonalRAG
from src.roles import get_role, menu_roles


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("rag_telegram_app")

config = AppConfig()


def recibirActualizaciones(offset: int | None) -> list:
    """Recibe actualizaciones mediante el método getUpdates de la API de Telegram."""
    parametros = {
        "offset": offset,
        "limit": 10,
        "timeout": 20,
    }

    respuesta = None
    try:
        url = f"{config.telegram_url}{config.my_bot_token}/getUpdates"
        respuesta = requests.get(url, params=parametros, timeout=config.request_timeout)
        respuesta.raise_for_status()
        contenido = respuesta.json()
        return contenido.get("result", [])
    except requests.exceptions.HTTPError:
        if respuesta is not None and respuesta.status_code == 409:
            logger.error(
                "Conflicto 409 de Telegram: otra instancia del bot está ejecutándose. "
                "Detén otros procesos para continuar."
            )
        else:
            logger.warning("Error HTTP al recibir actualizaciones de Telegram.")
        return []
    except requests.exceptions.RequestException as e:
        logger.warning("Error de red/conexión con Telegram (%s). Reintentando...", type(e).__name__)
        return []
    except Exception:
        logger.exception("Error inesperado al recibir actualizaciones")
        return []


def enviarRespuesta(chat_id: str | int, mensaje: str) -> dict | None:
    """Envia un mensaje de texto al chat de Telegram especificado."""
    if not chat_id or mensaje is None:
        raise ValueError("No existe chat_id o mensaje")

    # Telegram limita los mensajes a 4096 caracteres.
    MAX_LENGTH = 4000
    mensajes = [mensaje[i : i + MAX_LENGTH] for i in range(0, len(mensaje), MAX_LENGTH)]

    ultimo_resultado = None
    try:
        url = f"{config.telegram_url}{config.my_bot_token}/sendMessage"
        for sub_msg in mensajes:
            parametro = {
                "chat_id": chat_id,
                "text": sub_msg,
            }
            respuesta = requests.post(url, data=parametro, timeout=config.request_timeout)
            respuesta.raise_for_status()
            ultimo_resultado = respuesta.json()
        return ultimo_resultado
    except Exception:
        logger.exception("Error al enviar respuesta al chat %s", chat_id)
        return None


def lista_comandos(comandos: list[str]) -> str:
    str_comandos = "*Comandos disponibles en el Bot RAG:*\n\n"
    for cmd in comandos:
        str_comandos += f"• {cmd}\n"
    return str_comandos


def usuario_nombre(msg: dict) -> str:
    user = msg.get("message", {}).get("from", {})
    return user.get("username") or user.get("first_name") or "Usuario"


def ensure_rag_index() -> PersonalRAG:
    """Inicializa la ingesta si es necesaria y crea la instancia de PersonalRAG (Groq/Ollama)."""
    config.ensure_directories()
    try:
        ingest_documents(config, rebuild=False)
    except Exception:
        logger.exception("Error al verificar/ingerir documentos para RAG")
        raise

    try:
        return PersonalRAG(config)
    except Exception:
        logger.exception("Error al inicializar PersonalRAG")
        raise


def inicio_chat() -> int | None:
    """Consume actualizaciones iniciales pendientes si existen y retorna el siguiente offset."""
    actualizacion = recibirActualizaciones(offset=None)
    if not actualizacion:
        return None

    last_offset = None
    for msg in actualizacion:
        update_id = msg.get("update_id")
        if update_id is not None:
            last_offset = update_id + 1

    return last_offset


def main():
    rol = get_role("5")  # Rol por defecto (Resumen corporativo)
    comandos = [
        "/start - Mensaje de bienvenida",
        "/help - Mostrar comandos disponibles",
        "/status - Estado del sistema RAG",
        "/roles - Ver y cambiar rol del asistente",
        "/1 a /6 - Selección directa de rol",
    ]

    provider_name = "Groq API (Online)" if (config.llm_provider.lower() == "groq" or config.grok_token) else "Ollama (Local)"
    model_name = config.groq_model if "Groq" in provider_name else config.llm_model

    logger.info("==================================================")
    logger.info("🚀 Iniciando Bot de Telegram con RAG Personal")
    logger.info("⚡ LLM Provider : %s", provider_name)
    logger.info("🧠 Modelo LLM   : %s", model_name)
    logger.info("🔎 Colección    : %s", config.collection_name)
    logger.info("🌐 Telegram URL : %s", config.telegram_url)
    logger.info("==================================================")

    rag = None
    try:
        rag = ensure_rag_index()
        logger.info("✅ Motor RAG e índice Qdrant cargados correctamente.")
    except Exception as e:
        logger.error("❌ No se pudo inicializar el motor RAG: %s", e)
        sys.exit(1)

    try:
        offset = inicio_chat()

        logger.info("📡 Escuchando mensajes continuamente en Telegram...")
        while True:
            try:
                actualizacion = recibirActualizaciones(offset)

                for msg in actualizacion:
                    update_id = msg.get("update_id")
                    if update_id is None:
                        continue
                    if offset is not None and update_id < offset:
                        continue

                    offset = update_id + 1
                    chat_id = msg.get("message", {}).get("from", {}).get("id")
                    if not chat_id:
                        continue

                    username = usuario_nombre(msg)
                    texto = msg.get("message", {}).get("text", "").strip()
                    if not texto:
                        continue

                    logger.info("📩 Mensaje recibido de @%s [Chat ID %s]: %s", username, chat_id, texto)

                    match texto:
                        case "/start":
                            saludo = (
                                f"¡Hola @{username}! Bienvenido al Bot RAG para presentaciones.\n\n"
                                #f"Proveedor LLM: {provider_name}\n"
                                f"Modelo: `{model_name}`\n"
                                f"Rol actual: {rol['label']}\n\n"
                                "Envía cualquier pregunta libre para consultar la base de datos RAG o usa /help para más información."
                            )
                            enviarRespuesta(chat_id, saludo)

                        case "/help":
                            enviarRespuesta(chat_id, lista_comandos(comandos))

                        case "/status":
                            estado = (
                                "**Estado del Sistema RAG:**\n"
                                #f"Proveedor LLM:** {provider_name}\n"
                                f"Modelo: `{model_name}`\n"
                                f"Colección Qdrant:** `{config.collection_name}`\n"
                                f"Rol activo: {rol['label']}\n"
                                f"Fuentes Debug: {'Activadas' if config.debug_sources else 'Desactivadas'}\n"
                            )
                            enviarRespuesta(chat_id, estado)

                        case "/roles":
                            enviarRespuesta(chat_id, f"Seleccione un rol ingresando el número (ej: /1):\n\n{menu_roles()}")

                        case "/1" | "/2" | "/3" | "/4" | "/5" | "/6":
                            num_rol = texto.strip().lstrip("/")
                            rol = get_role(num_rol)
                            logger.info("🎭 Rol cambiado a: %s por @%s", rol['label'], username)
                            enviarRespuesta(chat_id, f"Rol cambiado a: *{rol['label']}*")

                        case _:
                            try:
                                logger.info("⚡ Procesando consulta RAG con Groq para @%s...", username)
                                enviarRespuesta(chat_id, "...")
                                
                                start_time = time.perf_counter()
                                result = rag.ask(texto, rol, username)
                                elapsed = time.perf_counter() - start_time
                                
                                logger.info("✅ Respuesta generada en %.2f segundos para @%s", elapsed, username)
                                enviarRespuesta(chat_id, result["answer"])

                                if config.debug_sources and result.get("sources"):
                                    for source in result["sources"]:
                                        enviarRespuesta(
                                            chat_id,
                                            f"📄 Fuente: {source['file_name']} | Score: {source['score']:.4f}",
                                        )
                            except Exception as err:
                                logger.exception("Error al generar respuesta con RAG/Groq para @%s", username)
                                enviarRespuesta(
                                    chat_id,
                                    "⚠️ Ocurrió un error al procesar tu solicitud con la API de Groq. Intenta de nuevo más tarde."
                                )
                time.sleep(1)
            except Exception as e:
                logger.exception("Error en el bucle principal de Telegram: %s", e)
                time.sleep(5)
    except KeyboardInterrupt:
        logger.info("\n🛑 Interrupción de teclado recibida. Deteniendo bot de Telegram...")
    finally:
        if rag:
            logger.info("🔒 Cerrando cliente Qdrant y recursos RAG...")
            rag.close()
            logger.info("👋 Bot finalizado limpiamente.")


if __name__ == "__main__":
    main()
