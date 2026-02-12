from pathlib import Path
from pymemcache.client.base import Client
from PIL import Image
import io
import time


def show_image_from_bytes(image_data: bytes, title: str) -> None:
    img = Image.open(io.BytesIO(image_data))
    img.show(title=title)


def measure_ms(fn, *args, **kwargs):
    start = time.perf_counter()
    result = fn(*args, **kwargs)
    end = time.perf_counter()
    return result, (end - start) * 1000.0


class Mem:

    def __init__(self, host="127.0.0.1", port=11211):
        self.client = Client((host, port), connect_timeout=1, timeout=2)

    def create(self, key: str, value: bytes) -> None:
        self.client.set(key.encode("utf-8"), value)

    def read(self, key: str) -> bytes | None:
        data = self.client.get(key.encode("utf-8"))
        return data  

    def delete(self, key: str) -> None:
        self.client.delete(key.encode("utf-8"))


def main():
    here = Path(__file__).resolve().parent
    input_image = here / "input" / "image_source.png"  # I

    if not input_image.exists():
        raise FileNotFoundError(
            f"Image introuvable: {input_image}\n"
            " Mets une image dans ./input/ et nomme-la image_source.png"
        )

    mem = Mem()
    K = "img1"  # cle K 

    #  Lire I -> T + afficher
    T, read_ms = measure_ms(lambda: input_image.read_bytes())
    print(f"[TIME] Lecture I (disque): {read_ms:.2f} ms | Taille: {len(T)} bytes")
    show_image_from_bytes(T, "I (bytes T)")

    #  Stocker T dans memcached avec cle K
    _, set_ms = measure_ms(mem.create, K, T)
    print(f"[TIME] SET memcached: {set_ms:.2f} ms | K={K}")

    # Relire K -> T2 + afficher
    T2, get_ms = measure_ms(mem.read, K)
    if T2 is None:
        raise RuntimeError("GET memcached a renvoyé None (clé introuvable).")

    print(f"[TIME] GET memcached: {get_ms:.2f} ms | Taille: {len(T2)} bytes")
    show_image_from_bytes(T2, "T2 (depuis memcached)")

    # Vérifier intégrité
    print(f"[CHECK] T == T2 ? {T == T2}")

    mem.delete(K)


if __name__ == "__main__":
    main()
