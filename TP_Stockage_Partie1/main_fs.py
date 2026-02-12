import os
import time
from pathlib import Path
from PIL import Image
import io


class FS:
    def __init__(self, base_dir: Path):
        self.base_dir = Path(base_dir)

    #Cree un repertoire 
    def create_dir(self, dir_path: Path) -> None:
        dir_path.mkdir(parents=True, exist_ok=True)

    #Liste le contenu d’un repertoire 
    def list_dir(self, dir_path: Path) -> list[str]:
        if not dir_path.exists():
            return []
        return [p.name for p in dir_path.iterdir()]
    
    #Lit les donnees d’un fichier en bytes
    def read_bytes(self, file_path: Path) -> bytes:
        with open(file_path, "rb") as f:
            return f.read()
        
    #ecrit des donnees en bytes dans un fichier
    def write_bytes(self, file_path: Path, data: bytes) -> None:
        file_path.parent.mkdir(parents=True, exist_ok=True)
        with open(file_path, "wb") as f:
            f.write(data)

    #Supprime un fichier ou un repertoire vide
    def delete(self, path: Path) -> None:
        if path.is_dir():
            path.rmdir()
        elif path.is_file():
            path.unlink()


def show_image_from_bytes(image_data: bytes, title: str = "image") -> None:
    img = Image.open(io.BytesIO(image_data))
    img.show(title=title)


def measure_ms(fn, *args, **kwargs):
    start = time.perf_counter()
    result = fn(*args, **kwargs)
    end = time.perf_counter()
    return result, (end - start) * 1000.0


def main():
    here = Path(__file__).resolve().parent

    input_image = here / "input" / "image_source.png"  # I
    R_dir = here / "R"                                  # R
    output_file = R_dir / "image_copy.bin"              # F 

    fs = FS(here)

    # Creer le repertoire R
    fs.create_dir(R_dir)
    print(f"[OK] Repertoire cree/existant : {R_dir}")

    # Lister contenu de R
    content = fs.list_dir(R_dir)
    print(f"[INFO] Contenu de R : {content}")

    # Lire I -> T et afficher
    if not input_image.exists():
        raise FileNotFoundError(
            f"Fichier image introuvable: {input_image}\n"
            f" Mets une image dans {here / 'input'} et renomme-la image_source.png"
        )

    T, read_ms = measure_ms(fs.read_bytes, input_image)
    print(f"[TIME] Lecture de I: {read_ms:.2f} ms | Taille: {len(T)} bytes")
    show_image_from_bytes(T, title="I (depuis bytes T)")

    # ecrire T -> F
    _, write_ms = measure_ms(fs.write_bytes, output_file, T)
    print(f"[TIME] ecriture vers F: {write_ms:.2f} ms | F = {output_file}")

    # Relire F -> T2 et afficher
    T2, read2_ms = measure_ms(fs.read_bytes, output_file)
    print(f"[TIME] Lecture de F: {read2_ms:.2f} ms | Taille: {len(T2)} bytes")
    show_image_from_bytes(T2, title="F (depuis bytes T2)")

    # Verification simple d’integrite
    print(f"[CHECK] T == T2 ? {T == T2}")


if __name__ == "__main__":
    main()
