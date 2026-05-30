from faststream.rabbit import RabbitExchange, RabbitQueue

DEAD_LETTER_EXCHANGE = RabbitExchange(name="payments.dlx", durable=True)
DEAD_LETTER_QUEUE = RabbitQueue(name="payments.dlq", durable=True)

PAYMENTS_EXCHANGE = RabbitExchange(name="payments", durable=True)
PAYMENTS_NEW_QUEUE = RabbitQueue(
    name="payments.new",
    durable=True,
    arguments={
        "x-dead-letter-exchange": DEAD_LETTER_EXCHANGE.name,
        "x-dead-letter-routing-key": DEAD_LETTER_QUEUE.name,
    },
)
