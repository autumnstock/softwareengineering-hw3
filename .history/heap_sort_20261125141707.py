import config_data
import global_game_data
import pathing

class MinHeap:
    def __init__(self, items=None):
        self.data = []
        if items:
            for items in items:
                self.insert(item)

    def __len__(self):
        return len (self.data)

    def _parent(self, idx):
        return (idx - 1) // 2

    def _left(self, idx):
        return 2 * idx + 1

    def _right(self, idx):
        return 2 * idx + 2

    def _swap(self, i, j):
        self.data[i], self.data[j] = self.data[j], self.data[i]

    def _bubble_up(self, idx):
        while idx > 0:
            parent = self._parent(idx)
            if self.data[idx] < self.data[parent]:
                self._swap(idx, parent)
                idx = parent
            else:
                break

    def _bubble_down(self, idx):
        n = len(self.data)
        while True:
            smallest = idx
            left = self._left(idx)
            right = self._right(idx)

            if left < n and self.data[left] < self.data[smallest]:
                smallest = left
            if right < n and self.data[right] < self.data[smallest]:
                smallest = right

            if smallest != idx:
                self._swap(idx, smallest)
                idx = smallest
            else: 
                break

    def insert(self, value):
        self.data.append(value)
        self._bubble_up(len(self.data) - 1)

    def peek(self):
        if not self.data:
            raise IndexError("peek from above empty heap")
        return self.data[0]

    def dequeue(self):
        if not self.data:
            raise IndexError("dequeue from empty heap")
        root = self.data[0]
        last = self.data.pop()
        if self.data:
            self.data[0] = last
            self._bubble_down(0)
        return root

    def remove(self, target):
        """Extra credit: remove first occurence of 'target' while preserving heap invariant """
        idx = -1
        for i, item in enumerate(self.data):
            if item == target:
                idx = i
                break
        if idx == -1:
            raise ValueError(f"{target!r} not in heap")
        
        last = self.data.pop()
        if idx < len(self.data):
            self.data[idx] = last
            parent = self.parent(idx)
            if idx > 0 and self.data[idx] < self.data[parent]:
                self._bubble_up(idx)
            else:
                self._bubble_down(idx)

    def heapsort(iterable):
        heap = MinHeap(iterable)
        return [heap.dequeue() for _ in range (len(heap))]

    def _path_sort_key(path):
        return (len(path), path)

    def sort_player_paths(graph_index=None):
        if graph_index is not None:
            global_game_data.current_graph_index = graph_index

            pathing.set_current_graph_paths()
            wrapped = [
                (_path_sort_key(path), config_data.PLAYER_NAMES[i], path)
                for i, path in enumerate(global_game_data.graph_paths)
            ]
            sorted_entries = heapsort(wrapped)
            return [(name, path) for _key, name, path in sorted_entries]

    if __name__ == "__main__":
        for name, path in sort_player_paths():
            print(f"{name} (len={len(path)}): {path}")