import hashlib
import json
import time

class Block:
    def __init__(self, index, timestamp, transactions, previous_hash, nonce=0):
        self.index = index
        self.timestamp = timestamp
        self.transactions = transactions
        self.previous_hash = previous_hash
        self.nonce = nonce
        self.hash = self.calculate_hash()

    def calculate_hash(self):
        block_string = json.dumps({
            "index": self.index,
            "timestamp": self.timestamp,
            "transactions": self.transactions,
            "previous_hash": self.previous_hash,
            "nonce": self.nonce
        }, sort_keys=True).encode()
        return hashlib.sha256(block_string).hexdigest()

    def mine_block(self, difficulty):
        target = "0" * difficulty
        while self.hash[:difficulty] != target:
            self.nonce += 1
            self.hash = self.calculate_hash()
        print(f"Block Mined: {self.hash}")

    def to_dict(self):
        """Return a plain JSON-serialisable dict representation of this block."""
        return {
            "index":         self.index,
            "timestamp":     self.timestamp,
            "transactions":  self.transactions,
            "previous_hash": self.previous_hash,
            "nonce":         self.nonce,
            "hash":          self.hash,
        }

class Blockchain:
    def __init__(self, db=None):
        self.db = db  # Database connection for persistence
        self.chain = [self.create_genesis_block()]
        self.difficulty = 3
        self.pending_transactions = []
        self.mining_reward = 10
        self._loaded_from_db = False

    def create_genesis_block(self):
        return Block(0, time.time(), [], "0")
    
    def ensure_loaded(self):
        """Lazy load blockchain from database on first access within request context"""
        if not self._loaded_from_db and self.db:
            try:
                self._load_from_database()
                self._loaded_from_db = True
            except Exception as e:
                print(f"Blockchain DB load failed (using genesis): {e}")
                self._loaded_from_db = True  # Don't retry forever
    
    def _load_from_database(self):
        """Load blockchain from database - only called within request context"""
        try:
            from models import BlockchainTransaction
            
            # Get all saved blocks from database
            saved_blocks = BlockchainTransaction.query.order_by(BlockchainTransaction.block_index).all()
            
            if not saved_blocks:
                # No blockchain in database, keep genesis block
                print("No blockchain data in database, starting fresh")
                return
            
            print(f"Loading {len(saved_blocks)} blockchain transactions from database...")
            
            # Reconstruct blockchain from database
            blocks_dict = {}
            for saved_block in saved_blocks:
                if saved_block.block_index not in blocks_dict:
                    blocks_dict[saved_block.block_index] = {
                        'transactions': [],
                        'hash': saved_block.block_hash,
                        'previous_hash': saved_block.previous_hash,
                        'timestamp': saved_block.timestamp
                    }
                blocks_dict[saved_block.block_index]['transactions'].append(saved_block.to_dict())
            
            # Create Block objects
            self.chain = []
            for index in sorted(blocks_dict.keys()):
                if index == 0:
                    self.chain.append(self.create_genesis_block())
                else:
                    block_data = blocks_dict[index]
                    block = Block(
                        index=index,
                        timestamp=block_data['timestamp'],
                        transactions=block_data['transactions'],
                        previous_hash=block_data['previous_hash']
                    )
                    block.hash = block_data['hash']
                    self.chain.append(block)
                    
            if not self.chain:
                self.chain = [self.create_genesis_block()]
            
            print(f"Successfully loaded {len(self.chain)} blocks from database")
        except Exception as e:
            print(f"Error loading blockchain from database: {e}")
            import traceback
            traceback.print_exc()
            # Keep genesis block on any error
    
    def _save_block_to_database(self, block):
        """Save a mined block to the database"""
        if not self.db:
            return
        
        try:
            from models import BlockchainTransaction
            
            # Save each transaction in the block
            for tx in block.transactions:
                db_tx = BlockchainTransaction(
                    block_index=block.index,
                    transaction_data=json.dumps(tx),
                    block_hash=block.hash,
                    previous_hash=block.previous_hash,
                    timestamp=block.timestamp
                )
                self.db.session.add(db_tx)
            
            self.db.session.commit()
            print(f"Block {block.index} saved to database successfully")
        except Exception as e:
            print(f"Error saving block to database: {e}")
            try:
                self.db.session.rollback()
            except:
                pass

    def get_latest_block(self):
        return self.chain[-1]

    def mine_pending_transactions(self, mining_reward_address):
        # Ensure blockchain is loaded from database first
        self.ensure_loaded()
        
        # In a real crypto, miners select transactions. Here we take all.
        # Add a reward transaction for the miner
        reward_tx = {
            "from": "System (Mining Reward)",
            "to": mining_reward_address,
            "amount": self.mining_reward,
            "type": "MINING_REWARD"
        }
        self.pending_transactions.append(reward_tx)

        block = Block(
            index=len(self.chain),
            timestamp=time.time(),
            transactions=self.pending_transactions,
            previous_hash=self.get_latest_block().hash
        )
        
        # This is the "Proof of Work" part that takes time
        block.mine_block(self.difficulty)

        print("Block successfully mined!")
        self.chain.append(block)
        
        # Save block to database for persistence
        self._save_block_to_database(block)
        
        # Reset pending transactions
        self.pending_transactions = []
        return block

    def create_transaction(self, transaction):
        self.pending_transactions.append(transaction)

    def is_chain_valid(self):
        for i in range(1, len(self.chain)):
            current_block = self.chain[i]
            previous_block = self.chain[i-1]

            if current_block.hash != current_block.calculate_hash():
                return False

            if current_block.previous_hash != previous_block.hash:
                return False
        return True
