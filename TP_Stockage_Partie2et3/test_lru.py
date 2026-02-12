from lru import LRU

lru = LRU(N=3, M=1)

print("create A -> evicted", lru.create("A"), "| order", lru.keys())
print("create B -> evicted", lru.create("B"), "| order", lru.keys())
print("create C -> evicted", lru.create("C"), "| order", lru.keys())

# read A => A devient MRU
print("read A =", lru.read("A"), "| order", lru.keys())

# create D => dépasse N=3 => évince 1 clé (LRU)
print("create D -> evicted", lru.create("D"), "| order", lru.keys())

# delete A
print("delete A =", lru.delete("A"), "| order", lru.keys())
