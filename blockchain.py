_EMPTY = object()
_TOMBSTONE = object()

def prh24(s):
    p = 137
    m = 2**24 - 1
    hash_value = 0
    power = 1

    for ch in str(s):
        hash_value = (hash_value + ord(ch) * power) % m
        power = (power * p) % m

    return hash_value

def prh24_hex(s):
    return f"{prh24(s):06x}"

class SimpleHashTable:
    def __init__(self, initial_capacity=16, max_density=0.5):
        self.capacity = max(4, initial_capacity)
        self.max_density = max_density
        self.keys = [_EMPTY] * self.capacity
        self.values = [None] * self.capacity
        self.size = 0
        self.used_slots = 0

    def __len__(self):
        return self.size

    def _hash(self, key, capacity=None):
        cap = capacity if capacity is not None else self.capacity
        return prh24(str(key)) % cap

    def _probe_slot(self, key, for_insert=False):
        first_tombstone = -1
        base = self._hash(key)

        for step in range(self.capacity):
            idx = (base + step * (step + 1) // 2) % self.capacity
            slot_key = self.keys[idx]

            if slot_key is _EMPTY:
                if for_insert and first_tombstone != -1:
                    return first_tombstone
                return idx
            
            if slot_key is _TOMBSTONE:
                if for_insert and first_tombstone == -1:
                    first_tombstone = idx

            elif slot_key == key:
                return idx

        return first_tombstone if (for_insert and first_tombstone != -1) else -1

    def __grow__(self):
        old_keys = self.keys
        old_values = self.values
        self.capacity *= 2
        self.keys = [_EMPTY] * self.capacity
        self.values = [None] * self.capacity
        self.size = 0
        self.used_slots = 0

        for k, v in zip(old_keys, old_values):
            if k is not _EMPTY and k is not _TOMBSTONE:
                self.put(k, v)

    def put(self, key, value):
        idx = self._probe_slot(key, for_insert=True)
        
        if idx != -1 and self.keys[idx] == key:
            self.values[idx] = value
            return

        if (self.used_slots + 1) / self.capacity > self.max_density:
            self.__grow__()

        idx = self._probe_slot(key, for_insert=True)

        if idx == -1:
            self.__grow__()
            idx = self._probe_slot(key, for_insert=True)

        if self.keys[idx] is _EMPTY:
            self.used_slots += 1

        self.keys[idx] = key
        self.values[idx] = value
        self.size += 1


    def get(self, key, default=None):
        idx = self._probe_slot(key, for_insert=False)
        
        if idx != -1 and self.keys[idx] is not _EMPTY and self.keys[idx] is not _TOMBSTONE and self.keys[idx] == key:
            return self.values[idx]
        
        return default

    def contains(self, key):
        idx = self._probe_slot(key, for_insert=False)
        
        return idx != -1 and self.keys[idx] is not _EMPTY and self.keys[idx] is not _TOMBSTONE and self.keys[idx] == key

    def delete(self, key):
        idx = self._probe_slot(key, for_insert=False)
        
        if idx == -1 or self.keys[idx] is _EMPTY or self.keys[idx] is _TOMBSTONE or self.keys[idx] != key:
            raise KeyError(key)
        
        self.keys[idx] = _TOMBSTONE
        self.values[idx] = None
        self.size -= 1

    def all_keys(self):
        return [k for k in self.keys if k is not _EMPTY and k is not _TOMBSTONE]

class HashMap:

    def __init__(self, initial_capacity=16):
        self._table = SimpleHashTable(initial_capacity=initial_capacity, max_density=0.5)

    def __setitem__(self, key, value):
        self._table.put(key, value)

    def __getitem__(self, key):
        if not self._table.contains(key):
            raise KeyError(key) 
        return self._table.get(key)

    def __delitem__(self, key):
        self._table.delete(key)

    def __contains__(self, key):
        return self._table.contains(key)

    def __len__(self):
        return len(self._table)

    def get(self, key, default=None):
        return self._table.get(key, default)

    def keys(self):
        return self._table.all_keys()

class Block:
    def __init__(self, data, prev_hash, nonce=0):
        self.data = data
        self.prev_hash = prev_hash
        self.nonce = nonce
        self.hash = self.compute_hash()

    def compute_hash(self):
        return prh24_hex(f"{self.data}{self.prev_hash}{self.nonce}")
    
    def mine(self):
        self.nonce = 0
        self.hash = self.compute_hash()
        while not self.hash.startswith("00"):
            self.nonce += 1
            self.hash = self.compute_hash()
        return self.hash

class Blockchain:
    GENESIS_HASH = "000000"

    def __init__(self, initial_balances=None):
        self.blocks = HashMap()
        self.tail_hash = self.GENESIS_HASH
        self.balances = HashMap()
        if initial_balances:
            for account, balance in initial_balances.items():
                self.balances[account] = balance
    
    def add_transaction(self, sender, receiver, amount):
        if amount <= 0:
            return False
        if sender not in self.balances or self.balances[sender] < amount:
            return False

        data = f"{sender} gives {receiver} {amount}"
        block = Block(data=data, prev_hash=self.tail_hash)
        block.mine()

        self.blocks[block.hash] = block
        self.tail_hash = block.hash

        self.balances[sender] = self.balances[sender] - amount
        self.balances[receiver] = self.balances.get(receiver, 0) + amount
        return True

    def is_valid(self):
        current_hash = self.tail_hash

        while current_hash != self.GENESIS_HASH:
            if current_hash not in self.blocks:
                return False

            block = self.blocks[current_hash]

            if not current_hash.startswith("00"):
                return False

            if block.compute_hash() != current_hash:
                return False

            current_hash = block.prev_hash

        return True

    def chain_lines(self):
        lines = []
        current_hash = self.tail_hash
        while current_hash != self.GENESIS_HASH:
            block = self.blocks[current_hash]
            lines.append(f"{block.data},{block.prev_hash},{block.nonce},{block.hash}")
            current_hash = block.prev_hash
        return lines

    def print_chain(self):
        for line in self.chain_lines():
            print(line)

def run_demo():
    chain = Blockchain({"Alice": 50, "Bob": 50, "Carol": 50})
    txs = [
        ("Alice", "Bob", 10),
        ("Bob", "Carol", 25),
        ("Carol", "Alice", 5),
        ("Bob", "Dave", 100),
        ("Carol", "Dave", 20),
    ]

    for sender, receiver, amount in txs:
        accepted = chain.add_transaction(sender, receiver, amount)
        
        if accepted:
            print(f"{sender} gives {receiver} {amount}: ACCEPTED")
        else:
            print(f"{sender} gives {receiver} {amount}: REJECTED")

    chain.print_chain()
    bal_str = ", ".join(
        f"{acct} {chain.balances[acct]}"
        for acct in ["Alice", "Bob", "Carol", "Dave"]
    )
    print(f"Balances: {bal_str}")
    print(f"Valid: {chain.is_valid()}")

    oldest_hash = chain.tail_hash
    while oldest_hash in chain.blocks and chain.blocks[oldest_hash].prev_hash != Blockchain.GENESIS_HASH:
        oldest_hash = chain.blocks[oldest_hash].prev_hash
    if oldest_hash in chain.blocks:
        chain.blocks[oldest_hash].data = "Alice gives Bob 100"
    print(f"Valid after tampering oldest block: {chain.is_valid()}")


if __name__ == "__main__":
    run_demo()


