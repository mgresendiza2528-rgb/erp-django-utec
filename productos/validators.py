import filetype
from PIL import Image
from django.core.exceptions import ValidationError

MAX_IMAGE_SIZE = 5 * 1024 * 1024
FORMATOS_MIME_PERMITIDOS = {'image/jpeg', 'image/png', 'image/webp'}


def validar_imagen_producto(archivo) -> None:
    # Si el archivo ya no existe en el disco (Render borra /media/ al desplegar),
    # no hay nada que validar: se omite en lugar de dar error 500.
    try:
        tamano = archivo.size
    except (FileNotFoundError, OSError):
        return

    if tamano > MAX_IMAGE_SIZE:
        raise ValidationError(
            f'La imagen supera el tamaño máximo permitido de 5 MB. '
            f'Tamaño recibido: {tamano / (1024 * 1024):.1f} MB.'
        )

    archivo.seek(0)
    cabecera = archivo.read(512)
    archivo.seek(0)

    tipo = filetype.guess(cabecera)
    if tipo is None or tipo.mime not in FORMATOS_MIME_PERMITIDOS:
        mime = tipo.mime if tipo else 'desconocido'
        raise ValidationError(
            f'Tipo de archivo no permitido: {mime}. '
            f'Solo se aceptan: JPEG, PNG, WEBP.'
        )

    archivo.seek(0)
    try:
        img = Image.open(archivo)
        img.verify()
    except Exception as exc:
        raise ValidationError(
            f'El archivo no es una imagen válida o está corrupto: {exc}'
        )
    finally:
        archivo.seek(0)
