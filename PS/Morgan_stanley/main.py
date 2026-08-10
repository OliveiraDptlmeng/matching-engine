import sys
from models import Order, Side, OrderType
from engine import MatchingEngine

def main():
    engine = MatchingEngine()
    print("Matching Engine iniciada. Digite seus comandos (ou 'exit' para sair):")
    
    while True:
        try:
            command = input(">>> ").strip().split()
            if not command:
                continue
            
            action = command[0].lower()
            
            if action == 'exit':
                break
                
            elif action == 'print' and command[1].lower() == 'book':
                engine.print_book()
                
            elif action == 'cancel' and command[1].lower() == 'order':
                order_id = command[2]
                engine.cancel_order(order_id)
                
            elif action == 'modify':
                # Exemplo: modify <order_id> <new_price> <new_qty>
                order_id = command[1]
                new_price = float(command[2])
                new_qty = int(command[3])
                engine.modify_order(order_id, new_price, new_qty)
                
            elif action == 'limit':
                # limit <side> <price> <qty>
                side = Side.BUY if command[1].lower() == 'buy' else Side.SELL
                price = float(command[2])
                qty = int(command[3])
                engine.add_order(Order(side, OrderType.LIMIT, qty, price=price))
                
            elif action == 'market':
                # market <side> <qty>
                side = Side.BUY if command[1].lower() == 'buy' else Side.SELL
                qty = int(command[2])
                engine.add_order(Order(side, OrderType.MARKET, qty))
                
            elif action == 'peg':
                # peg <bid/offer> <side> <qty>
                pegged_to = command[1].lower()
                side = Side.BUY if command[2].lower() == 'buy' else Side.SELL
                qty = int(command[3])
                engine.add_order(Order(side, OrderType.PEG, qty, pegged_to=pegged_to))
                
            else:
                print("Comando não reconhecido.")
                # try-except basico só pra CLI não crashar na cara do usuário se ele digitar um comando pela metade
        
        except IndexError:
            print("Erro de sintaxe no comando. Verifique os argumentos.")
        except Exception as e:
            print(f"Erro: {e}")

if __name__ == "__main__":
    main()