from pathlib import Path
from pymemcache.client.base import Client
from PIL import Image
import io
import time

from lru import LRU


def show_image_from_bytes(image_data: bytes, title: str) -> None:
    img = Image.open(io.BytesIO(image_data))
    img.show(title=title)


def measure_ms(fn, *args, **kwargs):
    start = time.perf_counter()
    result = fn(*args, **kwargs)
    end = time.perf_counter()
    return result, (end - start) * 1000.0


class Mem:
    """
    Stockage en RAM via memcached + politique LRU pour gerer l'eviction
    """
    def __init__(self, lru: LRU, host="127.0.0.1", port=11211):
        self.client = Client((host, port), connect_timeout=1, timeout=2)
        self.lru = lru

    def create(self, key: str, value: bytes) -> list[str]:
        #  ecrire la valeur
        self.client.set(key.encode("utf-8"), value)

        # mettre à jour LRU et recuperer evictions
        evicted = self.lru.create(key)

        # supprimer les cles evincees dans memcached
        for k in evicted:
            self.client.delete(k.encode("utf-8"))

        return evicted

    def read(self, key: str) -> bytes | None:
        """
        lit depuis memcached
        si la cle existe, appelle LRU.read(key) pour la mettre en tête
        """
        data = self.client.get(key.encode("utf-8"))
        if data is not None:
            self.lru.read(key)
        return data

    def delete(self, key: str) -> None:
        """
        supprime dans memcached
        supprime dans LRU
        """
        self.client.delete(key.encode("utf-8"))
        self.lru.delete(key)


def main():
    here = Path(__file__).resolve().parent
    input_image = here / "input" / "image_source.png"

    if not input_image.exists():
        raise FileNotFoundError(f"Image introuvable: {input_image}")

    # Capacite cache: N cles max, et on evince M cles quand on depasse
    lru = LRU(N=3, M=1)
    mem = Mem(lru=lru)

    # On prepare 4 cles pour forcer l'eviction (N=3)
    keys = ["img1", "img2", "img3", "img4"]

    # Lire l'image source une fois (bytes)
    T = input_image.read_bytes()
    print(f"[INFO] Taille image: {len(T)} bytes")

    # On ecrit 4 fois la même image sous 4 cles differentes
    for k in keys:
        evicted, ms = measure_ms(mem.create, k, T)
        print(f"[SET] {k} | evicted={evicted} | LRU order={lru.keys()} | {ms:.2f} ms")

    # À ce moment, img1 doit avoir ete evincee (car la plus ancienne)
    # Test: essayer de lire img1
    data1 = mem.read("img1")
    print(f"[GET] img1 -> {'HIT' if data1 else 'MISS'} | LRU order={lru.keys()}")

    # Lire img4 (doit exister)
    data4 = mem.read("img4")
    print(f"[GET] img4 -> {'HIT' if data4 else 'MISS'} | LRU order={lru.keys()}")
    if data4:
        show_image_from_bytes(data4, "img4 (depuis memcached + LRU)")

    for k in keys:
        mem.delete(k)


if __name__ == "__main__":
    main()
