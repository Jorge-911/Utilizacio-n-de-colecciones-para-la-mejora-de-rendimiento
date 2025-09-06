# Biblioteca Digital - Implementación en Python
# Autor: ChatGPT
# Descripción: Sistema de gestión de biblioteca digital cumpliendo los requisitos del enunciado.
# - Clases: Libro, Usuario, Biblioteca
# - Estructuras: tuplas, listas, diccionarios y conjuntos
# - Funcionalidades: alta/baja de libros y usuarios, préstamo/devolución, búsquedas y listados

from dataclasses import dataclass, field
from typing import Dict, List, Set, Tuple, Optional

@dataclass(frozen=True)
class Libro:
    """
    Representa un libro.
    - titulo_autor: tupla (titulo, autor) inmutable
    - categoria: cadena que indica la temática
    - isbn: identificador único por edición/ejemplar lógico
    """
    titulo_autor: Tuple[str, str]
    categoria: str
    isbn: str

    @property
    def titulo(self) -> str:
        return self.titulo_autor[0]

    @property
    def autor(self) -> str:
        return self.titulo_autor[1]

    def __str__(self) -> str:
        return f"{self.titulo} — {self.autor} (#{self.isbn}, {self.categoria})"


@dataclass
class Usuario:
    """
    Representa a un usuario con ID único y libros actualmente prestados.
    - prestamos: lista de ISBNs prestados al usuario (lista -> preserva orden y permite duplicados si así se quisiera)
    """
    nombre: str
    user_id: str
    prestamos: List[str] = field(default_factory=list)

    def __str__(self) -> str:
        return f"{self.nombre} (ID: {self.user_id})"


class Biblioteca:
    """
    Gestiona colecciones de libros, usuarios y préstamos.
    - libros: diccionario {isbn -> Libro} para acceso eficiente
    - usuarios: diccionario {user_id -> Usuario}
    - user_ids: conjunto para garantizar unicidad de IDs de usuario
    - prestados: diccionario {isbn -> user_id} para saber quién tiene cada libro
    """

    def __init__(self) -> None:
        self.libros: Dict[str, Libro] = {}
        self.usuarios: Dict[str, Usuario] = {}
        self.user_ids: Set[str] = set()
        self.prestados: Dict[str, str] = {}

    # ------------- Gestión de Libros -------------
    def anadir_libro(self, libro: Libro) -> bool:
        """Añade un libro; devuelve True si se añadió, False si ya existía ese ISBN."""
        if libro.isbn in self.libros:
            return False
        self.libros[libro.isbn] = libro
        return True

    def quitar_libro(self, isbn: str) -> bool:
        """
        Quita un libro del catálogo si no está prestado actualmente.
        Devuelve True si se quitó; False si no existe o está prestado.
        """
        if isbn not in self.libros:
            return False
        if isbn in self.prestados:
            return False
        del self.libros[isbn]
        return True

    # ------------- Gestión de Usuarios -------------
    def registrar_usuario(self, usuario: Usuario) -> bool:
        """Registra un usuario si su ID es único. Usa conjunto para asegurar unicidad."""
        if usuario.user_id in self.user_ids:
            return False
        self.user_ids.add(usuario.user_id)
        self.usuarios[usuario.user_id] = usuario
        return True

    def baja_usuario(self, user_id: str) -> bool:
        """
        Da de baja a un usuario si no tiene libros prestados.
        Devuelve True si se dio de baja; False en caso contrario.
        """
        if user_id not in self.usuarios:
            return False
        if self.usuarios[user_id].prestamos:
            # No se puede dar de baja si tiene préstamos activos
            return False
        del self.usuarios[user_id]
        self.user_ids.remove(user_id)
        return True

    # ------------- Préstamos -------------
    def prestar_libro(self, user_id: str, isbn: str) -> bool:
        """
        Presta un libro a un usuario.
        Requisitos:
        - usuario existe
        - libro existe
        - libro no está ya prestado
        Devuelve True si el préstamo se efectúa; False en caso contrario.
        """
        if user_id not in self.usuarios:
            return False
        if isbn not in self.libros:
            return False
        if isbn in self.prestados:
            return False

        self.prestados[isbn] = user_id
        self.usuarios[user_id].prestamos.append(isbn)
        return True

    def devolver_libro(self, user_id: str, isbn: str) -> bool:
        """
        Devuelve un libro al catálogo.
        Devuelve True si la devolución se hace correctamente; False en caso contrario.
        """
        if user_id not in self.usuarios:
            return False
        if isbn not in self.prestados:
            return False
        if self.prestados.get(isbn) != user_id:
            return False

        # Eliminar de mapa de prestados y de la lista del usuario
        del self.prestados[isbn]
        try:
            self.usuarios[user_id].prestamos.remove(isbn)
        except ValueError:
            pass
        return True

    # ------------- Búsquedas -------------
    def buscar_por_titulo(self, titulo: str) -> List[Libro]:
        t = titulo.strip().lower()
        return [lib for lib in self.libros.values() if t in lib.titulo.lower()]

    def buscar_por_autor(self, autor: str) -> List[Libro]:
        a = autor.strip().lower()
        return [lib for lib in self.libros.values() if a in lib.autor.lower()]

    def buscar_por_categoria(self, categoria: str) -> List[Libro]:
        c = categoria.strip().lower()
        return [lib for lib in self.libros.values() if c == lib.categoria.lower()]

    # ------------- Listados -------------
    def libros_prestados_de_usuario(self, user_id: str) -> List[Libro]:
        if user_id not in self.usuarios:
            return []
        return [self.libros[isbn] for isbn in self.usuarios[user_id].prestamos if isbn in self.libros]

    def esta_disponible(self, isbn: str) -> bool:
        return isbn in self.libros and isbn not in self.prestados

    def quien_tiene(self, isbn: str) -> Optional[str]:
        return self.prestados.get(isbn)


def demo_biblioteca() -> None:
    b = Biblioteca()

    l1 = Libro(("Cien años de soledad", "Gabriel García Márquez"), "Novela", "9780307474728")
    l2 = Libro(("El nombre del viento", "Patrick Rothfuss"), "Fantasía", "9788401337208")
    l3 = Libro(("Introducción a Python", "Guido van Rossum"), "Tecnología", "9780134853987")
    l4 = Libro(("Crónica de una muerte anunciada", "Gabriel García Márquez"), "Novela", "9781400034710")

    print("Añadiendo libros...")
    for lib in (l1, l2, l3, l4):
        ok = b.anadir_libro(lib)
        print(f"  - {lib} -> {'OK' if ok else 'YA EXISTE'}")

    u1 = Usuario("Ana Pérez", "U001")
    u2 = Usuario("Luis Torres", "U002")
    print("\nRegistrando usuarios...")
    for u in (u1, u2):
        ok = b.registrar_usuario(u)
        print(f"  - {u} -> {'OK' if ok else 'ID DUPLICADO'}")

    print("\nRealizando préstamos...")
    print("  - Ana presta 'Cien años de soledad':", "OK" if b.prestar_libro("U001", l1.isbn) else "ERROR")
    print("  - Ana intenta prestar el mismo libro de nuevo:", "OK" if b.prestar_libro("U001", l1.isbn) else "ERROR")
    print("  - Luis presta 'El nombre del viento':", "OK" if b.prestar_libro("U002", l2.isbn) else "ERROR")

    print("\nDisponibilidad:")
    for lib in (l1, l2, l3):
        estado = "DISPONIBLE" if b.esta_disponible(lib.isbn) else f"PRESTADO a {b.quien_tiene(lib.isbn)}"
        print(f"  - {lib.titulo}: {estado}")

    print("\nLibros prestados por usuario:")
    for uid in ("U001", "U002"):
        libros_u = b.libros_prestados_de_usuario(uid)
        print(f"  - {uid}: {[str(x) for x in libros_u]}")

    print("\nBúsquedas:")
    print("  - Por título 'crónica':", [str(x) for x in b.buscar_por_titulo("crónica")])
    print("  - Por autor 'garcía':", [str(x) for x in b.buscar_por_autor("garcía")])
    print("  - Por categoría 'Tecnología':", [str(x) for x in b.buscar_por_categoria("Tecnología")])

    print("\nDevoluciones:")
    print("  - Ana devuelve 'Cien años de soledad':", "OK" if b.devolver_libro("U001", l1.isbn) else "ERROR")
    print("  - Intento de devolver libro no prestado:", "OK" if b.devolver_libro("U001", l3.isbn) else "ERROR")

    print("\nBaja de usuarios:")
    print("  - Intentar dar de baja a Luis (tiene préstamo):", "OK" if b.baja_usuario("U002") else "NO SE PUEDE")
    print("  - Luis devuelve su libro:", "OK" if b.devolver_libro("U002", l2.isbn) else "ERROR")
    print("  - Dar de baja a Luis nuevamente:", "OK" if b.baja_usuario("U002") else "ERROR")

    print("\nQuitar libros:")
    print("  - Quitar 'El nombre del viento' (ya devuelto):", "OK" if b.quitar_libro(l2.isbn) else "ERROR")
    print("  - Quitar 'Cien años de soledad' (disponible):", "OK" if b.quitar_libro(l1.isbn) else "ERROR")
    print("  - Quitar un ISBN inexistente:", "OK" if b.quitar_libro('0000') else "ERROR")

    print("\nEstado final:")
    print("  - Libros en catálogo:", [str(x) for x in b.libros.values()])
    print("  - Usuarios registrados:", [str(x) for x in b.usuarios.values()])
    print("  - Préstamos activos:", b.prestados)


if __name__ == "__main__":
    demo_biblioteca()
