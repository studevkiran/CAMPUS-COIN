import random
import time

class NetworkSimulator:
    def __init__(self):
        self.peers = []
        self.mempool_count = 0
        self.initialize_peers()

    def initialize_peers(self):
        # Simulate connecting to random IP addresses
        for _ in range(5):
            ip = f"{random.randint(1, 255)}.{random.randint(1, 255)}.{random.randint(1, 255)}.{random.randint(1, 255)}"
            self.peers.append({"ip": ip, "status": "Active", "latency": f"{random.randint(10, 150)}ms"})

    def broadcast_transaction(self, transaction):
        # Simulate network propagation delay
        print(f"Broadcasting transaction to {len(self.peers)} peers...")
        self.mempool_count += 1
        return True

    def get_network_stats(self):
        return {
            "active_peers": len(self.peers),
            "difficulty": "3 (Testnet)",
            "hash_rate": f"{random.randint(40, 60)} MH/s",
            "mempool_size": self.mempool_count
        }
