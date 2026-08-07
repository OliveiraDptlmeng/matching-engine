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
        
        # Tenta executar a ordem (cruzar) e gerar trades
        self._match_order(order)
        
        # Se sobrou quantidade e não for MARKET, vai para o livro
        if order.qty > 0 and order.type == OrderType.LIMIT:
            if order.side == Side.BUY:
                self.bids[order.price].append(order)
            else:
                self.asks[order.price].append(order)
            print(f"Order created: {order.side.value} {order.qty} @ {order.price} {order.order_id}")

    def _match_order(self, aggressive_order: Order):
        if aggressive_order.side == Side.BUY:
            book_side = self.asks
            get_best_price = self.get_best_ask
            can_match = lambda best_p: aggressive_order.type == OrderType.MARKET or aggressive_order.price >= best_p
        else:
            book_side = self.bids
            get_best_price = self.get_best_bid
            can_match = lambda best_p: aggressive_order.type == OrderType.MARKET or aggressive_order.price <= best_p

        while aggressive_order.qty > 0:
            best_price = get_best_price()
            if best_price is None or not can_match(best_price):
                break # Faltou liquidez ou limite não atingiu

            queue = book_side[best_price]
            while queue and aggressive_order.qty > 0:
                passive_order = queue[0] # FIFO: Pega o primeiro da fila
                
                trade_qty = min(aggressive_order.qty, passive_order.qty)
                
                # Executa o trade
                print(f"Trade, price: {best_price}, qty: {trade_qty}")
                
                # Atualiza quantidades
                aggressive_order.qty -= trade_qty
                passive_order.qty -= trade_qty
                
                # Se a ordem passiva foi toda preenchida, tira da fila e do registro
                if passive_order.qty == 0:
                    queue.popleft()
                    if passive_order.order_id in self.orders:
                        del self.orders[passive_order.order_id]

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