import hashlib
import time

class Transaction: 
    def __init__(self, from_addr, to_addr, amount):
        self.from_addr = from_addr
        self.to_addr = to_addr
        self.amount = amount
        
class Block: 
    def __init__(self, index, timestamp, transactions, data, previous_hash=''): 
        self.index = index 
        self.timestamp = timestamp 
        self.transactions = transactions
        self.data = data 
        self.previous_hash = previous_hash 
        self.nonce = 0      
        self.hash = self.create_hash() 

    def create_hash(self):
        block_string = (str(self.previous_hash) + str(self.timestamp)  
                        + str([t.__dict__ for t in self.transactions])  
                        + str(self.nonce)).encode() 
        return hashlib.sha256(block_string).hexdigest() 
    
    def mine_block(self, difficulty):
        target = '0' * difficulty
        while self.hash[:difficulty] != target:
            self.nonce += 1
            self.hash = self.create_hash()
            print(f"Essai nonce: {self.nonce}, Hash: {self.hash}")

        print(f"Block miné ! Nonce final : {self.nonce}, Hash: {self.hash}")

class Blockchain:
    def __init__(self):
        self.chain = [self.create_genesis_block()]
        self.difficulty = 2  # Nombre de zéros requis
        self.pending_transactions = [] # Transactions en attente de minage
        self.mining_reward = 10  # Récompense pour le mineur

    def create_genesis_block(self):
        # transactions = [], data = "Bloc de genèse"
        return Block(index=0, timestamp="2025-10-12", transactions=[], data="Bloc de genèse", previous_hash="0")

    def get_last_block(self):
        return self.chain[-1]

    def create_transaction(self, transaction):
        self.pending_transactions.append(transaction)

    def mine_pending_transactions(self, mining_reward_address):
        # Créer un nouveau bloc avec toutes les transactions en attente
        block = Block(
            index=len(self.chain),
            timestamp=time.time(),
            transactions=self.pending_transactions,
            data="Bloc avec transactions en attente",
            previous_hash=self.get_last_block().hash
        )
        block.mine_block(self.difficulty)
        print("Bloc miné avec succès et ajouté à la chaine !")
        self.chain.append(block)

        # Après le minage, on crée une transaction de récompense pour le mineur
        self.pending_transactions = [Transaction(None, mining_reward_address, self.mining_reward)]

    def get_balance_of_address(self, address):
        balance = 0
        for block in self.chain:
            for transaction in block.transactions:
                if transaction.from_addr == address:
                    balance -= transaction.amount
                if transaction.to_addr == address:
                    balance += transaction.amount
        return balance

    def add_block(self, new_block):
        new_block.previous_hash = self.get_last_block().hash
        new_block.mine_block(self.difficulty)
        self.chain.append(new_block)

    def display_chain(self):
        for block in self.chain:
            print(f"\nBloc {block.index}")
            print(f"  hash: {block.hash}")
            print(f"  previous_hash: {block.previous_hash}")
            print(f"  nonce: {block.nonce}")

    def is_chain_valid(self):
        for i in range(1, len(self.chain)):
            current = self.chain[i]
            prev = self.chain[i - 1]

            if current.hash != current.create_hash():
                print(f"Bloc {current.index} invalide : hash modifié !")
                return False

            if current.previous_hash != prev.hash:
                print(f"Bloc {current.index} invalide : previous_hash incorrect !")
                return False

        return True


# --- TESTS FINAUX ---
my_coin = Blockchain()

# Ajouter des transactions
my_coin.create_transaction(Transaction("Alice", "Bob", 50))
my_coin.create_transaction(Transaction("Bob", "Charlie", 25))

# Miner les transactions en attente
print("\n-- Minage du premier bloc --")
my_coin.mine_pending_transactions("Miner1")
print(f"Solde du mineur après premier minage: {my_coin.get_balance_of_address('Miner1')}")  # Devrait être 10

# Miner une deuxième fois pour inclure la récompense précédente
print("\n-- Minage du deuxième bloc --")
my_coin.mine_pending_transactions("Miner1")
print(f"Solde du mineur après deuxième minage: {my_coin.get_balance_of_address('Miner1')}")  # Devrait être 20

# Vérification de la validité de la chaîne
print("\nChaîne valide ?", my_coin.is_chain_valid())

# Affichage complet de la blockchain
my_coin.display_chain()
