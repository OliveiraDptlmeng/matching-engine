# engine.py
from collections import defaultdict, deque
from models import Order, Side, OrderType

class MatchingEngine:
    def __init__(self):
        # Livro de ofertas: dicionários mapeando price -> deque de Orders
        self.bids = defaultdict(deque) # Compra
        self.asks = defaultdict(deque) # Venda
        
        # Mapeamento rápido order_id -> Order para O(1) lookup
        self.orders = {}
        
        # Rastreamento das ordens pegged
        self.pegged_bids = []
        self.pegged_asks = []

    def get_best_bid(self):
        """Retorna o maior preço de compra atual."""
        valid_bids = [p for p, q in self.bids.items() if q]
        return max(valid_bids) if valid_bids else None

    def get_best_ask(self):
        """Retorna o menor preço de venda atual."""
        valid_asks = [p for p, q in self.asks.items() if q]
        return min(valid_asks) if valid_asks else None

    def add_order(self, order: Order):
        self.orders[order.order_id] = order
        
        # Por enquanto, apenas adicionamos ao livro se for LIMIT
        # Trataremos o cruzamento de ordens (Trades) no próximo commit
        if order.type == OrderType.LIMIT:
            if order.side == Side.BUY:
                self.bids[order.price].append(order)
            else:
                self.asks[order.price].append(order)
            
            print(f"Order created: {order.side.value} {order.qty} @ {order.price} {order.order_id}")

    def print_book(self):
        """Imprime o livro de ofertas (Requisito 1)"""
        print(f"{'Ordens de Compra':<25} | {'Ordens de Venda'}")
        print("-" * 26 + "|" + "-" * 20)
        
        # Ordenamos Bids do maior para o menor, e Asks do menor para o maior
        sorted_bids = sorted([p for p, q in self.bids.items() if q], reverse=True)
        sorted_asks = sorted([p for p, q in self.asks.items() if q])
        
        max_levels = max(len(sorted_bids), len(sorted_asks))
        
        for i in range(max_levels):
            bid_str = ""
            ask_str = ""
            
            if i < len(sorted_bids):
                price = sorted_bids[i]
                qty = sum(o.qty for o in self.bids[price])
                bid_str = f"{qty} @ {price}"
                
            if i < len(sorted_asks):
                price = sorted_asks[i]
                qty = sum(o.qty for o in self.asks[price])
                ask_str = f"{qty} @ {price}"
                
            print(f"{bid_str:<25} | {ask_str}")
        print()