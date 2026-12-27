"""Data Structures implemented from scratch for the PSL Players Auction System.

Heap   -> highest bid always on top (live bidding)
Queue  -> players come to the auction table in FIFO order
Stack  -> bid history / undo last action (LIFO)
Hash   -> O(1) player lookup by ID
BST    -> players ordered by base price
Sorting/Searching -> merge sort + binary search
"""

class MaxHeap:
    """Binary max-heap of bids: the highest bid is always at the top."""
    def __init__(self):
        self.items = []  # list used as the heap array

    def push(self, amount, team_id):
        self.items.append((amount, team_id))
        i = len(self.items) - 1
        while i > 0:
            parent = (i - 1) // 2
            if self.items[parent][0] >= self.items[i][0]:
                break
            self.items[parent], self.items[i] = self.items[i], self.items[parent]
            i = parent

    def peek(self):
        return self.items[0] if self.items else None

    def pop(self):
        if not self.items:
            return None
        top = self.items[0]
        last = self.items.pop()
        if self.items:
            self.items[0] = last
            i = 0
            while True:
                left, right, largest = 2 * i + 1, 2 * i + 2, i
                if left < len(self.items) and self.items[left][0] > self.items[largest][0]:
                    largest = left
                if right < len(self.items) and self.items[right][0] > self.items[largest][0]:
                    largest = right
                if largest == i:
                    break
                self.items[i], self.items[largest] = self.items[largest], self.items[i]
                i = largest
        return top

    def __len__(self):
        return len(self.items)


class Queue:
    """FIFO queue (linked nodes) for the auction order of players."""
    class _Node:
        __slots__ = ("value", "next")
        def __init__(self, value):
            self.value, self.next = value, None

    def __init__(self):
        self.front = self.rear = None
        self.size = 0

    def enqueue(self, value):
        node = self._Node(value)
        if self.rear:
            self.rear.next = node
        else:
            self.front = node
        self.rear = node
        self.size += 1

    def dequeue(self):
        if not self.front:
            return None
        value = self.front.value
        self.front = self.front.next
        if not self.front:
            self.rear = None
        self.size -= 1
        return value

    def peek(self):
        return self.front.value if self.front else None

    def to_list(self):
        out, node = [], self.front
        while node:
            out.append(node.value)
            node = node.next
        return out


class Stack:
    """LIFO stack for bid history and undo."""
    def __init__(self):
        self.items = []

    def push(self, value):
        self.items.append(value)

    def pop(self):
        return self.items.pop() if self.items else None

    def peek(self):
        return self.items[-1] if self.items else None

    def __len__(self):
        return len(self.items)


class HashTable:
    """Hash table with separate chaining: player ID -> player, average O(1)."""
    def __init__(self, capacity=64):
        self.capacity = capacity
        self.buckets = [[] for _ in range(capacity)]

    def _index(self, key):
        h = 5381  # djb2 hash
        for ch in str(key):
            h = ((h * 33) + ord(ch)) % (2 ** 32)
        return h % self.capacity

    def put(self, key, value):
        bucket = self.buckets[self._index(key)]
        for pair in bucket:
            if pair[0] == key:
                pair[1] = value
                return
        bucket.append([key, value])

    def get(self, key):
        for k, v in self.buckets[self._index(key)]:
            if k == key:
                return v
        return None


class BSTNode:
    __slots__ = ("key", "value", "left", "right")
    def __init__(self, key, value):
        self.key, self.value, self.left, self.right = key, value, None, None


class BST:
    """Binary Search Tree keyed by base price (in-order = sorted by price)."""
    def __init__(self):
        self.root = None

    def insert(self, key, value):
        def rec(node):
            if node is None:
                return BSTNode(key, value)
            if key < node.key:
                node.left = rec(node.left)
            else:
                node.right = rec(node.right)
            return node
        self.root = rec(self.root)

    def inorder(self):
        out = []
        def rec(node):
            if node:
                rec(node.left)
                out.append(node.value)
                rec(node.right)
        rec(self.root)
        return out

    def range_search(self, low, high):
        out = []
        def rec(node):
            if node is None:
                return
            if node.key >= low:
                rec(node.left)
            if low <= node.key <= high:
                out.append(node.value)
            if node.key <= high:
                rec(node.right)
        rec(self.root)
        return out


def merge_sort(items, key=lambda x: x):
    """Merge sort O(n log n), stable."""
    if len(items) <= 1:
        return list(items)
    mid = len(items) // 2
    left = merge_sort(items[:mid], key)
    right = merge_sort(items[mid:], key)
    merged, i, j = [], 0, 0
    while i < len(left) and j < len(right):
        if key(left[i]) <= key(right[j]):
            merged.append(left[i]); i += 1
        else:
            merged.append(right[j]); j += 1
    return merged + left[i:] + right[j:]


def binary_search(sorted_names, target):
    """Binary search over a sorted list of names, O(log n). Returns index or -1."""
    low, high = 0, len(sorted_names) - 1
    target = target.lower()
    while low <= high:
        mid = (low + high) // 2
        name = sorted_names[mid].lower()
        if name == target:
            return mid
        if name < target:
            low = mid + 1
        else:
            high = mid - 1
    return -1
