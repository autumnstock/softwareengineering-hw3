import unittest

import config_data
import global_game_data
from blockchain import Block, Blockchain, HashMap, SimpleHashTable, prh24, prh24_hex
from heap_sort import MinHeap, heapsort, sort_player_paths

class TestMinHeapandHeapsort(unittest.TestCase):
    def setUp(self):
        self._orig_graph = global_game_data.current_graph_index
        self._orig_target = global_game_data.target_node

    def tearDown(self):
        global_game_data.current_graph_index = self._orig_graph
        global_game_data.target_node = self._orig_target

    def test_insert_peek_dequeue_order(self):
        heap = MinHeap()
        for val in [42, 10, 27, 3, 19, 10]:
            heap.insert(val)

        self.assertEqual(len(heap), 6)
        self.assertEqual(heap.peek(), 3)

        extracted = [heap.dequeue() for _ in range(len(heap))]
        self.assertEqual(extracted, [3, 10, 10, 19, 27, 42])
        self.assertEqual(len(heap), 0)

    def test_empty_heap_raises_on_peek_and_dequeue(self):
        heap = MinHeap()
        with self.assertRaises(IndexError):
            heap.peek()
        with self.assertRaises(IndexError):
            heap.dequeue()

    def test_heapsort_edge_and_general_cases(self):
        self.assertEqual(heapsort([]), [])
        self.assertEqual(heapsort([1]), [1])
        self.assertEqual(heapsort([5, -2, 9, 0, 5, -2]), [-2, -2, 0, 5, 5, 9])

    def test_arbitrary_deletion_preserves_min_heap(self):
        heap = MinHeap([20, 15, 30, 5, 10, 25, 35])
        heap.remove(5)
        self.assertEqual(heap.peek(), 10)

        heap.remove(15)

        with self.assertRaises(ValueError):
            heap.remove(999)

        remaining = [heap.dequeue() for _ in range(len(heap))]
        self.assertEqual(remaining, [10, 20, 25, 30, 35])

    def test_sort_player_paths_ascending(self):
        global_game_data.target_node = 1
        sorted_paths = sort_player_paths(graph_index=0)
        self.assertEqual(len(sorted_paths), len(config_data.PLAYER_NAMES))

        keys = [(len(path), path) for _name, path in sorted_paths]
        self.assertEqual(keys, sorted(keys))


class TestHashTableAndHashMap(unittest.TestCase):
    def test_simple_hash_table_contains_and_none_values(self):
        table = SimpleHashTable(initial_capacity=8, max_density=0.5)
        table.put("present_none", None)
        table.put("count", 7)

        self.assertTrue(table.contains("present_none"))
        self.assertIsNone(table.get("present_none"))
        self.assertFalse(table.contains("missing_key"))
        self.assertIsNone(table.get("missing_key"))

    def test_hashmap_dict_syntax_and_key_errors(self):
        hm = HashMap(initial_capacity=8, max_density=0.5)
        hm["alpha"] = 100
        hm["null_val"] = None

        self.assertEqual(len(hm), 2)
        self.assertIn("alpha", hm)
        self.assertIn("null_val", hm)
        self.assertNotIn("beta", hm)

        hm["alpha"] = 250
        self.assertEqual(hm["alpha"], 250)
        self.assertEqual(len(hm), 2)

        self.assertEqual(hm.get("beta", "default_val"), "default_val")
        self.assertIsNone(hm.get("null_val", "default_val"))
        self.assertEqual(set(hm.keys()), {"alpha", "null_val"})

        del hm["alpha"]
        self.assertNotIn("alpha", hm)
        self.assertEqual(len(hm), 1)
        with self.assertRaises(KeyError):
            _ = hm["alpha"]
        with self.assertRaises(KeyError):
            del hm["alpha"]

    def test_hashmap_grows_under_max_density(self):
        hm = HashMap(initial_capacity=4, max_density=0.5)
        for i in range(40):
            hm[f"item_{i}"] = i * 3

        self.assertLessEqual(hm._table.used_slots / hm._table.capacity, 0.5)
        self.assertEqual(len(hm), 40)
        for i in range(40):
            self.assertEqual(hm[f"item_{i}"], i * 3)


class TestBlockAndBlockchain(unittest.TestCase):
    def test_prh24_hex_and_block_mining(self):
        self.assertEqual(prh24("A"), 0x41)
        self.assertEqual(prh24_hex("A"), "000041")

        block = Block(data="Alice gives Bob 10", prev_hash="000000")
        mined = block.mine()
        self.assertEqual(len(mined), 6)
        self.assertTrue(mined.startswith("00"))
        self.assertEqual(block.hash, mined)
        self.assertEqual(block.compute_hash(), mined)

    def test_blockchain_rules_and_tamper_detection(self):
        chain = Blockchain({"Alice": 50, "Bob": 50, "Carol": 50})
        self.assertEqual(chain.tail_hash, "000000")
        self.assertTrue(chain.is_valid())

        self.assertTrue(chain.add_transaction("Alice", "Bob", 10))
        self.assertTrue(chain.add_transaction("Bob", "Carol", 25))
        self.assertTrue(chain.add_transaction("Carol", "Alice", 5))

        self.assertFalse(chain.add_transaction("Alice", "Bob", 0))
        self.assertFalse(chain.add_transaction("Alice", "Bob", -15))
        self.assertFalse(chain.add_transaction("Bob", "Dave", 100))

        lines = chain.chain_lines()
        self.assertEqual(len(lines), 3)
        self.assertTrue(lines[0].startswith("Carol gives Alice 5,"))
        self.assertTrue(lines[-1].startswith("Alice gives Bob 10,000000,"))

        self.assertEqual(chain.balances["Alice"], 45)
        self.assertEqual(chain.balances["Bob"], 35)
        self.assertEqual(chain.balances["Carol"], 70)
        self.assertTrue(chain.is_valid())

        oldest_hash = chain.tail_hash
        while chain.blocks[oldest_hash].prev_hash != Blockchain.GENESIS_HASH:
            oldest_hash = chain.blocks[oldest_hash].prev_hash

        chain.blocks[oldest_hash].data = "Alice gives Bob 100"
        self.assertFalse(chain.is_valid())


if __name__ == "__main__":
    unittest.main()