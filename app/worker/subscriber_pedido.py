import pika
import json
import time
import logging
from app.worker.rabbitmq import get_connection

logger = logging.getLogger(__name__)
EXCHANGE = "pedido_criado"


def processar(ch, method, properties, body):
    """Recebe o evento de pedido criado e atualiza o status no banco."""
    try:
        mensagem = json.loads(body)
        pedido_id = mensagem.get("pedido_id")
        logger.info(f"Evento recebido — pedido_id={pedido_id}")

        from app.core.database import SessionLocal
        from app.models.pedido import Pedido, PedidoStatusEnum
        from app.repositories.pedido_repository import PedidoRepository

        db = SessionLocal()
        try:
            repo = PedidoRepository(db)
            pedido = db.query(Pedido).filter_by(id=pedido_id).first()

            if pedido:
                repo.atualizar_status(pedido, PedidoStatusEnum.PROCESSANDO)
                logger.info(f"Status atualizado para PROCESSANDO — pedido_id={pedido_id}")

                time.sleep(2)

                repo.atualizar_status(pedido, PedidoStatusEnum.CONCLUIDO)
                logger.info(f"Status atualizado para CONCLUIDO — pedido_id={pedido_id}")
            else:
                logger.warning(f"Pedido não encontrado no banco — pedido_id={pedido_id}")
        finally:
            db.close()

        ch.basic_ack(delivery_tag=method.delivery_tag)

    except Exception as e:
        logger.error(f"Falha ao processar pedido — erro={e}")
        ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)


def iniciar():
    logger.info("Subscriber de pedido iniciado — aguardando eventos...")
    connection = get_connection()
    channel = connection.channel()

    channel.exchange_declare(
        exchange=EXCHANGE,
        exchange_type="fanout",
        durable=True,
    )

    resultado = channel.queue_declare(
        queue="pedido_criado_status",
        durable=True,
        arguments={
            "x-dead-letter-exchange": "",
            "x-dead-letter-routing-key": "pedido_criado_status_dlq",
        },
    )
    channel.queue_declare(queue="pedido_criado_status_dlq", durable=True)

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