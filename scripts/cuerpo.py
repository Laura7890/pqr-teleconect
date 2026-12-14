import html
import re


def obtener_cuerpo(datos):
    """Devuelve el texto del correo, sin importar cómo venga guardado el body."""
    body = datos.get("body", "")

    if isinstance(body, str):
        return body

    if isinstance(body, dict):
        for clave in ("text", "plain", "content", "html"):
            valor = body.get(clave)
            if isinstance(valor, str) and valor.strip():
                if clave == "html":
                    return re.sub(r"<[^>]+>", " ", html.unescape(valor))
                return valor
        # Si no encontró ninguna clave conocida, junta todos los textos
        return " ".join(v for v in body.values() if isinstance(v, str))

    if isinstance(body, list):
        return " ".join(str(x) for x in body)

    return ""