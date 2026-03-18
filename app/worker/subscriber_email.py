import json
import logging
from app.worker.rabbitmq import get_connection

logger = logging.getLogger(__name__)
EXCHANGE = "pedido_criado"


def processar(ch, method, properties, body):
    """Recebe o evento de pedido criado e simula o envio de email."""
    try:
        mensagem = json.loads(body)
        pedido_id = mensagem.get("pedido_id")
        cliente_id = mensagem.get("cliente_id")
        total = mensagem.get("total")

        logger.info(f"Evento recebido — pedido_id={pedido_id} cliente_id={cliente_id}")
        logger.info(f"Enviando email — assunto: Pedido #{pedido_id} confirmado — total=R${total:.2f}")
        logger.info(f"Email enviado com sucesso — cliente_id={cliente_id}")

        ch.basic_ack(delivery_tag=method.delivery_tag)

    except Exception as e:
        logger.error(f"Falha ao enviar email — erro={e}")
        ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)


def iniciar():
    logger.info("Subscriber de email iniciado — aguardando eventos...")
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