"""
extractor_ner.py
Extrae nombre, cédula y teléfono del cuerpo de un correo.
spaCy encuentra nombres de personas; la cédula y el teléfono se
buscan con expresiones regulares, que son más confiables para números.
"""
import re
import spacy

nlp = spacy.load("es_core_news_sm")


def extraer_datos(texto):
    texto = str(texto)

    # 1. Teléfono celular colombiano: 10 dígitos que empiezan en 3
    telefonos = re.findall(r"\b3\d{9}\b", texto)
    telefono = telefonos[0] if telefonos else None

    # 2. Cédula: de 6 a 10 dígitos, sin contar el teléfono ya encontrado
    sin_telefono = texto.replace(telefono, " ") if telefono else texto
    cedulas = re.findall(r"\b\d{6,10}\b", sin_telefono)
    cedula = cedulas[0] if cedulas else None

    # 3. Nombre de persona con spaCy (solo los primeros 5000 caracteres)
    doc = nlp(texto[:5000])
    nombres = [ent.text for ent in doc.ents if ent.label_ == "PER"]
    nombre = nombres[0] if nombres else None

    return {"nombre": nombre, "cedula": cedula, "telefono": telefono}


if __name__ == "__main__":
    ejemplo = "Hola, soy Laura Vanegas, cédula 1012345678, mi celular es 3101234567."
    print(extraer_datos(ejemplo))