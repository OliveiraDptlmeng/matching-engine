# models.py
import uuid
from enum import Enum

class Side(Enum):
    BUY = 'buy'
    SELL = 'sell'

class OrderType(Enum):
    LIMIT = 'limit'
    MARKET = 'market'
    PEG = 'peg'

class Order:
    def __init__(self, side: Side, order_type: OrderType, qty: int, price: float = None, pegged_to: str = None):
        # Geramos um ID curto para facilitar a visualização no terminal
        self.order_id = str(uuid.uuid4())[:6] 
        self.side = side
        self.type = order_type
        self.qty = qty
        self.price = price
        self.pegged_to = pegged_to # 'bid' ou 'offer'

    def __repr__(self):
        if self.type == OrderType.PEG:
            return f"{self.qty} (peg {self.pegged_to})"
        return f"{self.qty} @ {self.price}"