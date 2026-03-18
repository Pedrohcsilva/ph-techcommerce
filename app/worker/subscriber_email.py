import json
import logging
import time
from app.worker.rabbitmq import get_connection

logger = logging.getLogger(__name__)
EXCHANGE = "pedido_criado"
TEMPO_PROCESSAMENTO = 20  # segundos na fila antes de processar


def processar(ch, method, properties, body):
    try:
        mensagem = json.loads(body)
        pedido_id = mensagem.get("pedido_id")
        cliente_id = mensagem.get("cliente_id")
        total = mensagem.get("total")
        delivery_tag = method.delivery_tag

        # verifica quantas mensagens ainda restam na fila
        connection_check = get_connection()
        channel_check = connection_check.channel()
        fila_info = channel_check.queue_declare(
            queue="pedido_criado_email",
            durable=True,
            passive=True,
        )
        mensagens_restantes = fila_info.method.message_count
        connection_check.close()

        logger.info(f"")
        logger.info(f"[SUBSCRIBER EMAIL] ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
        logger.info(f"[SUBSCRIBER EMAIL] ✉ Mensagem consumida da fila!")
        logger.info(f"[SUBSCRIBER EMAIL] Fila          : pedido_criado_email")
        logger.info(f"[SUBSCRIBER EMAIL] Delivery Tag  : #{delivery_tag}")
        logger.info(f"[SUBSCRIBER EMAIL] Pedido ID     : {pedido_id}")
        logger.info(f"[SUBSCRIBER EMAIL] Cliente ID    : {cliente_id}")
        logger.info(f"[SUBSCRIBER EMAIL] Total         : R${total:.2f}")
        logger.info(f"[SUBSCRIBER EMAIL] Msgs restantes: {mensagens_restantes}")
        logger.info(f"[SUBSCRIBER EMAIL] ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
        logger.info(f"[SUBSCRIBER EMAIL] Email recebido — aguardando {TEMPO_PROCESSAMENTO}s para enviar...")

        # countdown
        for i in range(TEMPO_PROCESSAMENTO, 0, -5):
            logger.info(f"[SUBSCRIBER EMAIL] Enviando em {i} segundos...")
            time.sleep(5)

        logger.info(f"[SUBSCRIBER EMAIL] Preparando email de confirmação...")
        logger.info(f"[SUBSCRIBER EMAIL] Destinatário : cliente_id={cliente_id}")
        logger.info(f"[SUBSCRIBER EMAIL] Assunto      : Pedido #{pedido_id} confirmado!")
        logger.info(f"[SUBSCRIBER EMAIL] Corpo        : Seu pedido no valor de R${total:.2f} foi recebido.")
        logger.info(f"[SUBSCRIBER EMAIL] Email enviado com sucesso ✓")

        ch.basic_ack(delivery_tag=method.delivery_tag)
        logger.info(f"[SUBSCRIBER EMAIL] ACK enviado — mensagem removida da fila ✓")
        logger.info(f"")

    except Exception as e:
        logger.error(f"[SUBSCRIBER EMAIL] ✗ Erro ao enviar email — erro={e}")
        ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
        logger.error(f"[SUBSCRIBER EMAIL] NACK enviado — mensagem enviada para DLQ")


def iniciar():
    logger.info(f"[SUBSCRIBER EMAIL] Iniciando subscriber...")
    logger.info(f"[SUBSCRIBER EMAIL] Conectando ao RabbitMQ...")

    connection = get_connection()
    channel = connection.channel()

    channel.exchange_declare(
        exchange=EXCHANGE,
        exchange_type="fanout",
        durable=True,
    )

    resultado = channel.queue_declare(
        queue="pedido_criado_email",
        durable=True,
        arguments={
            "x-dead-letter-exchange": "",
            "x-dead-letter-routing-key": "pedido_criado_email_dlq",
        },
    )
    channel.queue_declare(queue="pedido_criado_email_dlq", durable=True)

    channel.queue_bind(
        exchange=EXCHANGE,
        queue=resultado.method.queue,
    )

    mensagens_pendentes = resultado.method.message_count
    logger.info(f"[SUBSCRIBER EMAIL] Fila 'pedido_criado_email' ativa")
    logger.info(f"[SUBSCRIBER EMAIL] Mensagens pendentes: {mensagens_pendentes}")
    logger.info(f"[SUBSCRIBER EMAIL] Aguardando eventos... ✓")
    logger.info(f"")

    channel.basic_qos(prefetch_count=1)
    channel.basic_consume(
        queue=resultado.method.queue,
        on_message_callback=processar,
    )

    channel.start_consuming()


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s — %(message)s",
    )
    iniciar()