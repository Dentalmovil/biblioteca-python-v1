# Biblioteca DMR4 (v1)

Aplicación de consola en Python para gestionar el catálogo de una biblioteca (libros, revistas y DVD), préstamos por usuario, búsquedas y persistencia de préstamos en JSON.

## Qué hace el programa

- Administra materiales identificados por `id` único (`Libro`, `Revista` y `DVD`).
- Permite listar el catálogo, buscar por título (insensible a mayúsculas/espacios) y consultar materiales disponibles.
- Registra préstamos y devoluciones por usuario normalizando nombres (`"Ana"` y `" ana "` apuntan a la misma instancia).
- Lanza excepciones de dominio (`MaterialNoDisponible`, `PrestamoNoEncontrado`) sin mezclar lógica con `print()`.
- Guarda y carga los préstamos en `prestamos.json` mediante `RepositorioJSON`.

## Cómo ejecutarlo

```bash
python biblioteca.py
