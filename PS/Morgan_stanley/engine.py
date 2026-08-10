import pandas as pd
from collections import defaultdict, deque
from models import Order, Side, OrderType

class MatchingEngine:
    def __init__(self):
        # Livro de ofertas: dicionários mapeando price -> deque de Orders
        # Usando defaultdict pra tirar do começo da fila  é O(1). 
        # Se fosse uma lista normal do Python seria O(N) e mataria a performance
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
        
        #incluindo Peg orders na lógica
        if order.type == OrderType.PEG:
            if order.pegged_to == 'bid' and self.get_best_bid() is not None:
                order.price = self.get_best_bid()
            elif order.pegged_to == 'offer' and self.get_best_ask() is not None:
                order.price = self.get_best_ask()
        

        self.orders[order.order_id] = order
        
        # Tenta executar a ordem (cruzar)
        self._match_order(order)
        
        # Se sobrou quantidade e não for MARKET, vai para o livro
        if order.qty > 0 and (order.type == OrderType.LIMIT or order.type == OrderType.PEG):
            if order.side == Side.BUY:
                self.bids[order.price].append(order)
            else:
                self.asks[order.price].append(order)
            print(f"Order created: {order.side.value} {order.qty} @ {order.price} {order.order_id}")
            
        # Atualiza as ordens pegged sempre que o livro muda
        self.update_pegged_orders()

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
        """Imprime o livro de ofertas usando Pandas para uma visualização estruturada"""
        # filtro para pegar apenas preços que tenham quantidade > 0
        valid_bids = {p: q for p, q in self.bids.items() if sum(o.qty for o in q) > 0}
        valid_asks = {p: q for p, q in self.asks.items() if sum(o.qty for o in q) > 0}
        
        # ordenação de Bids (maior pro menor) e Asks (menor pro maior)
        sorted_bids = sorted(valid_bids.keys(), reverse=True)
        sorted_asks = sorted(valid_asks.keys())
        
        # montar as strings no formato "Qty @ Price"
        bids_data = [f"{sum(o.qty for o in valid_bids[p])} @ {p}" for p in sorted_bids]
        asks_data = [f"{sum(o.qty for o in valid_asks[p])} @ {p}" for p in sorted_asks]
        
        # arrumando tamanho das colunas 
        #  preencher a coluna mais curta com espaços vazios 
        max_levels = max(len(bids_data), len(asks_data))
        bids_data.extend([""] * (max_levels - len(bids_data)))
        asks_data.extend([""] * (max_levels - len(asks_data)))
        
        # DataFrame
        df = pd.DataFrame({
            'Ordens de Compra': bids_data,
            'Ordens de Venda': asks_data
        })
        
        print("\n")
        if df.empty:
            print("Livro de ofertas vazio.")
        else:
            print(df.to_string(index=False))
        print("\n")

    def update_pegged_orders(self):
        """Atualiza o preço das ordens pegged quando o livro muda, isso garante cumprir"""
        best_bid = self.get_best_bid()
        best_ask = self.get_best_ask()
        
        for order_id, order in list(self.orders.items()):
            if order.type == OrderType.PEG and order.qty > 0:
                target_price = best_bid if order.pegged_to == 'bid' else best_ask
                
                # Se o preço alvo existe e a ordem está no preço errado, ela precisa se mover
                if target_price is not None and order.price != target_price:
                    # Marca a velha como cancelada 
                    old_qty = order.qty
                    order.qty = 0 
                    
                    # Cria a nova no preço certo, mas mantém o mesmo order_id para o usuário não se perder
                    new_order = Order(order.side, order.type, old_qty, target_price, order.pegged_to)
                    new_order.order_id = order_id
                    
                    self.orders[order_id] = new_order
                    if new_order.side == Side.BUY:
                        self.bids[target_price].append(new_order)
                    else:
                        self.asks[target_price].append(new_order)