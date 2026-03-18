import pika
import pika.exceptions
import json
import logging
import time
from app.core.config import settings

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
        logger.info(f"")
        logger.info(f"[PUBLISHER] ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
        logger.info(f"[PUBLISHER] Novo pedido criado — iniciando publicação")
        logger.info(f"[PUBLISHER] ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
        logger.info(f"[PUBLISHER] Pedido ID  : {mensagem.get('pedido_id')}")
        logger.info(f"[PUBLISHER] Cliente ID : {mensagem.get('cliente_id')}")
        logger.info(f"[PUBLISHER] Total      : R${mensagem.get('total'):.2f}")
        logger.info(f"[PUBLISHER] Exchange   : {exchange} (Fanout)")

        connection = get_connection()
        channel = connection.channel()

        # declara a exchange do tipo fanout
        channel.exchange_declare(
            exchange=exchange,
            exchange_type="fanout",
            durable=True,
        )

        # publica a mensagem
        channel.basic_publish(
            exchange=exchange,
            routing_key="",
            body=json.dumps(mensagem),
            properties=pika.BasicProperties(
                delivery_mode=2
            ),
        )

        # verifica quantas mensagens estão em cada fila após publicar
        fila_status = channel.queue_declare(
            queue="pedido_criado_status",
            durable=True,
            passive=True,
        )
        fila_email = channel.queue_declare(
            queue="pedido_criado_email",
            durable=True,
            passive=True,
        )

        msgs_status = fila_status.method.message_count
        msgs_email = fila_email.method.message_count

        logger.info(f"")
        logger.info(f"[PUBLISHER] ✓ Mensagem publicada com sucesso!")
        logger.info(f"[PUBLISHER] ✓ Fila 'pedido_criado_status' — {msgs_status} mensagem(s) aguardando")
        logger.info(f"[PUBLISHER] ✓ Fila 'pedido_criado_email'  — {msgs_email} mensagem(s) aguardando")
        logger.info(f"[PUBLISHER] O pedido está na fila aguardando processamento...")
        logger.info(f"[PUBLISHER] Os subscribers irão consumir em instantes.")
        logger.info(f"[PUBLISHER] ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
        logger.info(f"")

        connection.close()

    except Exception as e:
        logger.error(f"[PUBLISHER] ✗ Falha ao publicar evento — exchange={exchange} erro={e}")
        raise