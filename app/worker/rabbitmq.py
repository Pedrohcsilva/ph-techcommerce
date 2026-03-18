import pika
import pika.exceptions
import json
import logging
import time
from app.core.config import settings

# cria o logger para este módulo
logger = logging.getLogger(__name__)


def get_connection(tentativas: int = 10, espera: int = 3):
    """
    Cria e retorna uma conexão com o RabbitMQ.
    Tenta reconectar automaticamente em caso de falha.
    """
    parameters = pika.URLParameters(settings.rabbitmq_url)
    for tentativa in range(1, tentativas + 1):
        try:
            connection = pika.BlockingConnection(parameters)
            logger.info("Conexão com RabbitMQ estabelecida com sucesso.")
            return connection
        except pika.exceptions.AMQPConnectionError as e:
            logger.warning(
                f"Tentativa {tentativa}/{tentativas} falhou — aguardando {espera}s... erro={e}"
            )
            time.sleep(espera)
    raise Exception("Não foi possível conectar ao RabbitMQ após várias tentativas.")


def publicar_evento(exchange: str, mensagem: dict):
    """
    Publica um evento numa Exchange do tipo Fanout.
    Todos os subscribers conectados recebem uma cópia da mensagem.
    """
    try:
        connection = get_connection()
        channel = connection.channel()

        # declara a exchange do tipo fanout
        # fanout = envia para todos os subscribers conectados
        channel.exchange_declare(
            exchange=exchange,
            exchange_type="fanout",
            durable=True,
        )

        channel.basic_publish(
            exchange=exchange,
            routing_key="",  # fanout ignora o routing_key
            body=json.dumps(mensagem),
            properties=pika.BasicProperties(
                delivery_mode=2  # mensagem persistente em disco
            ),
        )

        logger.info(f"Evento publicado — exchange={exchange} mensagem={mensagem}")
        connection.close()

    except Exception as e:
        logger.error(f"Falha ao publicar evento — exchange={exchange} erro={e}")
        raise