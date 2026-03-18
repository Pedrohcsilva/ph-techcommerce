import pika
import pika.exceptions
import json
import time
import logging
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
            queue="pedido_criado_status",
            durable=True,
            passive=True,
        )
        mensagens_restantes = fila_info.method.message_count
        connection_check.close()

        logger.info(f"")
        logger.info(f"[SUBSCRIBER PEDIDO] ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
        logger.info(f"[SUBSCRIBER PEDIDO] ✉ Mensagem consumida da fila!")
        logger.info(f"[SUBSCRIBER PEDIDO] Fila          : pedido_criado_status")
        logger.info(f"[SUBSCRIBER PEDIDO] Delivery Tag  : #{delivery_tag}")
        logger.info(f"[SUBSCRIBER PEDIDO] Pedido ID     : {pedido_id}")
        logger.info(f"[SUBSCRIBER PEDIDO] Cliente ID    : {cliente_id}")
        logger.info(f"[SUBSCRIBER PEDIDO] Total         : R${total:.2f}")
        logger.info(f"[SUBSCRIBER PEDIDO] Msgs restantes: {mensagens_restantes}")
        logger.info(f"[SUBSCRIBER PEDIDO] ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
        logger.info(f"[SUBSCRIBER PEDIDO] Pedido recebido — aguardando {TEMPO_PROCESSAMENTO}s para processar...")

        # countdown para mostrar o pedido esperando na fila
        for i in range(TEMPO_PROCESSAMENTO, 0, -5):
            logger.info(f"[SUBSCRIBER PEDIDO] Processando em {i} segundos...")
            time.sleep(5)

        from app.core.database import SessionLocal
        from app.models.pedido import Pedido, PedidoStatusEnum
        from app.repositories.pedido_repository import PedidoRepository

        db = SessionLocal()
        try:
            repo = PedidoRepository(db)
            pedido = db.query(Pedido).filter_by(id=pedido_id).first()

            if pedido:
                logger.info(f"[SUBSCRIBER PEDIDO] Iniciando processamento...")
                repo.atualizar_status(pedido, PedidoStatusEnum.PROCESSANDO)
                logger.info(f"[SUBSCRIBER PEDIDO] Status → PROCESSANDO ⏳")
                time.sleep(2)
                repo.atualizar_status(pedido, PedidoStatusEnum.CONCLUIDO)
                logger.info(f"[SUBSCRIBER PEDIDO] Status → CONCLUIDO ✓")
                logger.info(f"[SUBSCRIBER PEDIDO] Pedido {pedido_id} finalizado com sucesso!")
            else:
                logger.warning(f"[SUBSCRIBER PEDIDO] Pedido {pedido_id} não encontrado no banco.")
        finally:
            db.close()

        ch.basic_ack(delivery_tag=method.delivery_tag)
        logger.info(f"[SUBSCRIBER PEDIDO] ACK enviado — mensagem removida da fila ✓")
        logger.info(f"")

    except Exception as e:
        logger.error(f"[SUBSCRIBER PEDIDO] ✗ Erro ao processar — erro={e}")
        ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
        logger.error(f"[SUBSCRIBER PEDIDO] NACK enviado — mensagem enviada para DLQ")


def iniciar():
    logger.info(f"[SUBSCRIBER PEDIDO] Iniciando subscriber...")
    logger.info(f"[SUBSCRIBER PEDIDO] Conectando ao RabbitMQ...")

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

    mensagens_pendentes = resultado.method.message_count
    logger.info(f"[SUBSCRIBER PEDIDO] Fila 'pedido_criado_status' ativa")
    logger.info(f"[SUBSCRIBER PEDIDO] Mensagens pendentes: {mensagens_pendentes}")
    logger.info(f"[SUBSCRIBER PEDIDO] Aguardando eventos... ✓")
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