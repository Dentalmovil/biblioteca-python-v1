from abc import ABC, abstractmethod
import json


class MaterialNoDisponible(Exception):
    pass


class PrestamoNoEncontrado(Exception):
    pass


class Material(ABC):
    def __init__(self, id, titulo):
        self.id = id
        self.titulo = titulo
        self._disponible = True

    @property
    def disponible(self):
        return self._disponible

    def prestar(self):
        if not self._disponible:
            raise MaterialNoDisponible(f'"{self.titulo}" ya está prestado.')
        self._disponible = False

    def devolver(self):
        if self._disponible:
            raise PrestamoNoEncontrado(f'"{self.titulo}" ya estaba disponible.')
        self._disponible = True

    @abstractmethod
    def descripcion(self):
        pass

    def __str__(self):
        estado = "disponible" if self.disponible else "prestado"
        return f"[{self.id}] {self.descripcion()} ({estado})"


class Libro(Material):
    def __init__(self, id, titulo, autor):
        super().__init__(id, titulo)
        self.autor = autor

    def descripcion(self):
        return f"{self.titulo} - {self.autor}"


class Revista(Material):
    def __init__(self, id, titulo, numero):
        super().__init__(id, titulo)
        self.numero = numero

    def descripcion(self):
        return f"{self.titulo} (N.º {self.numero})"


class DVD(Material):
    def __init__(self, id, titulo, duracion):
        super().__init__(id, titulo)
        self.duracion = duracion

    def descripcion(self):
        return f"{self.titulo} ({self.duracion} min)"


class Usuario:
    def __init__(self, nombre):
        self.nombre = nombre
        self.materiales = []

    def tomar_prestado(self, material):
        material.prestar()
        self.materiales.append(material)

    def devolver_material(self, material):
        if material not in self.materiales:
            raise PrestamoNoEncontrado(
                f'{self.nombre} no tiene prestado "{material.titulo}".'
            )
        material.devolver()
        self.materiales.remove(material)


class Biblioteca:
    def __init__(self):
        self.materiales = []
        self.usuarios = {}  # clave normalizada -> Usuario

    def agregar(self, material):
        self.materiales.append(material)

    def obtener_usuario(self, nombre):
        limpio = nombre.strip()
        clave = limpio.lower()
        if clave not in self.usuarios:
            self.usuarios[clave] = Usuario(limpio)
        return self.usuarios[clave]

    def buscar_por_titulo(self, texto):
        termino = texto.strip().lower()
        return [
            m for m in self.materiales
            if termino in m.titulo.lower()
        ]

    def disponibles(self):
        return [material for material in self.materiales if material.disponible]


class RepositorioJSON:
    def __init__(self, ruta):
        self.ruta = ruta

    def guardar(self, biblioteca):
        datos = {
            u.nombre: [m.id for m in u.materiales]
            for u in biblioteca.usuarios.values()
        }
        with open(self.ruta, "w", encoding="utf-8") as archivo:
            json.dump(datos, archivo, ensure_ascii=False, indent=2)

    def cargar(self, biblioteca):
        try:
            with open(self.ruta, "r", encoding="utf-8") as archivo:
                datos = json.load(archivo)
        except FileNotFoundError:
            return False

        if not isinstance(datos, dict):
            return False

        indice_materiales = {
            m.id.strip().lower(): m
            for m in biblioteca.materiales
        }

        for nombre, ids in datos.items():
            usuario = biblioteca.obtener_usuario(nombre)
            if not isinstance(ids, list):
                continue
            for mat_id in ids:
                material = indice_materiales.get(str(mat_id).strip().lower())
                if material is not None:
                    try:
                        usuario.tomar_prestado(material)
                    except MaterialNoDisponible:
                        continue
        return True


def imprimir_lista(materiales, mensaje_vacio="No hay materiales para mostrar."):
    if not materiales:
        print(mensaje_vacio)
        return
    for material in materiales:
        print(material)


def _seleccionar_material_por_titulo(biblioteca, texto_prompt):
    titulo = input(texto_prompt).strip()
    if not titulo:
        print("Debes escribir un título.")
        return None

    resultados = biblioteca.buscar_por_titulo(titulo)
    if not resultados:
        print(f'No se encontraron materiales con "{titulo}".')
        return None

    for i, material in enumerate(resultados, start=1):
        print(f"{i}. [{material.id}] {material.descripcion()}")

    eleccion = input("Elige el número: ").strip()
    if not eleccion.isdigit():
        print("Debes ingresar un número válido.")
        return None

    numero = int(eleccion)
    if numero < 1 or numero > len(resultados):
        print(f"El número debe estar entre 1 y {len(resultados)}.")
        return None

    return resultados[numero - 1]


def _pedir_usuario(biblioteca):
    nombre = input("Nombre del usuario: ").strip()
    if not nombre:
        print("Debes escribir un nombre de usuario.")
        return None
    return biblioteca.obtener_usuario(nombre)


RUTA_PRESTAMOS = "prestamos.json"


def menu():
    biblioteca = Biblioteca()
    biblioteca.agregar(Libro("L1", "El principito", "Antoine de Saint-Exupéry"))
    biblioteca.agregar(Revista("R1", "National Geographic", 204))
    biblioteca.agregar(DVD("D1", "Interestelar", 169))

    repositorio = RepositorioJSON(RUTA_PRESTAMOS)
    repositorio.cargar(biblioteca)

    while True:
        print("\n1. Catálogo  2. Buscar  3. Disponibles  4. Prestar  5. Devolver  0. Salir")
        opcion = input("Elige: ").strip()

        if opcion == "1":
            imprimir_lista(biblioteca.materiales, "El catálogo está vacío.")
        elif opcion == "2":
            texto = input("Título a buscar: ").strip()
            if not texto:
                print("Debes escribir un texto para buscar.")
            else:
                resultados = biblioteca.buscar_por_titulo(texto)
                imprimir_lista(resultados, f'No se encontraron materiales con "{texto}".')
        elif opcion == "3":
            imprimir_lista(
                biblioteca.disponibles(),
                "No hay materiales disponibles en este momento.",
            )
        elif opcion == "4":
            usuario = _pedir_usuario(biblioteca)
            if usuario is not None:
                material = _seleccionar_material_por_titulo(biblioteca, "Título a prestar: ")
                if material is not None:
                    try:
                        usuario.tomar_prestado(material)
                        repositorio.guardar(biblioteca)
                        print("Préstamo registrado.")
                    except MaterialNoDisponible as error:
                        print(error)
        elif opcion == "5":
            usuario = _pedir_usuario(biblioteca)
            if usuario is not None:
                material = _seleccionar_material_por_titulo(biblioteca, "Título a devolver: ")
                if material is not None:
                    try:
                        usuario.devolver_material(material)
                        repositorio.guardar(biblioteca)
                        print("Devolución registrada.")
                    except PrestamoNoEncontrado as error:
                        print(error)
        elif opcion == "0":
            repositorio.guardar(biblioteca)
            break
        else:
            print("Opción no válida.")


if __name__ == "__main__":
    menu()
EOF
