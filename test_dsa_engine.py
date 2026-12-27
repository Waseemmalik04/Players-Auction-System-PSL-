import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from dsa_engine import BST, HashTable, MaxHeap, Queue, Stack, binary_search, merge_sort

def test_heap_highest_on_top():
    h = MaxHeap()
    for amt, team in [(100, 1), (250, 2), (180, 3)]:
        h.push(amt, team)
    assert h.peek() == (250, 2)
    assert h.pop() == (250, 2)
    assert h.peek() == (180, 3)

def test_queue_fifo():
    q = Queue()
    for name in ["Babar", "Shaheen", "Rizwan"]:
        q.enqueue(name)
    assert q.peek() == "Babar"
    assert q.dequeue() == "Babar"
    assert q.to_list() == ["Shaheen", "Rizwan"]

def test_stack_lifo_undo():
    s = Stack()
    s.push(100); s.push(150)
    assert s.pop() == 150
    assert s.peek() == 100

def test_hash_table():
    t = HashTable()
    t.put("babar azam", {"base": 200})
    assert t.get("babar azam")["base"] == 200
    assert t.get("nobody") is None

def test_bst_inorder_sorted_by_price():
    bst = BST()
    for price in [100, 200, 50, 150]:
        bst.insert(price, price)
    assert bst.inorder() == [50, 100, 150, 200]
    assert bst.range_search(90, 160) == [100, 150]

def test_merge_sort_and_binary_search():
    names = merge_sort(["Rizwan", "Babar", "Shaheen"])
    assert names == ["Babar", "Rizwan", "Shaheen"]
    assert binary_search(names, "rizwan") == 1
    assert binary_search(names, "Fakhar") == -1
