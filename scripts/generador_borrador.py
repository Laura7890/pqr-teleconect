"""
generador_borrador.py
Modulo que selecciona la plantilla adecuada segun la categoria del correo
y la rellena con los datos del cliente.

Autor: Laura Vanegas - Proyecto PQR Teleconnect
"""

# ==================== PLANTILLAS ====================
# Diccionario con las 20 plantillas reales de Teleconnect.
# Cada plantilla usa placeholders {nombre}, {oficina}, etc. que se rellenan
# dinamicamente segun los datos del cliente.

PLANTILLAS = {

    # ========== FAMILIA 1: FALTAN DATOS ==========
    "sin_info": """Buenos dias estimado usuario,

Para proceder a ayudarle con su solicitud es necesario que nos envie: NOMBRE COMPLETO DEL TITULAR, NUMERO DE CEDULA DEL TITULAR Y NUMERO DE TELEFONO.

Quedamos atentos a su respuesta,

Equipo de Atencion al Cliente
Teleconnect""",

    "sin_info_cambio_clave": """Buenos dias estimado usuario,

Para proceder a ayudarle con su solicitud es necesario que nos envie: NOMBRE COMPLETO DEL TITULAR, NUMERO DE CEDULA DEL TITULAR Y NUMERO DE TELEFONO.

RECUERDE QUE EL CAMBIO DE CLAVE SOLO PUEDE REALIZARSE DESDE LOS NUMEROS DE TELEFONO REGISTRADOS EN SISTEMA. SI DESEA ACTUALIZAR SU TELEFONO POR FAVOR INDICARLO EN LA RESPUESTA.

Quedamos atentos a su respuesta,

Equipo de Atencion al Cliente
Teleconnect""",

    "sin_info_lineas": """Buenos dias estimado usuario,

Para proceder a ayudarle con su solicitud es necesario que nos envie: NOMBRE COMPLETO DEL TITULAR, NUMERO DE CEDULA DEL TITULAR Y NUMERO DE TELEFONO.

Recuerde que para una atencion mas rapida y oportuna puede dirigirse a nuestras lineas de atencion:
PBX 601 9191236
WhatsApp 333 6178496

Quedamos atentos a su respuesta,

Equipo de Atencion al Cliente
Teleconnect""",

    # ========== FAMILIA 2: RETIROS ==========
    "retiro_centro": """Buen dia estimado usuario,

Para proceder con su retiro es importante que: SE ENCUENTRE AL DIA CON SU SERVICIO Y ENTREGUE EL EQUIPO DIRECTAMENTE EN OFICINA, sin estos requisitos no se entregara paz y salvo, debe realizar el proceso antes del 25 para no generar facturacion del siguiente mes.

Una vez entregado el equipo podremos enviarle el paz y salvo por este medio.

POR FAVOR RECUERDE QUE UNICAMENTE EL TITULAR DEL SERVICIO PUEDE REALIZAR EL RETIRO O DEBE SUMINISTRAR UNA CARTA PODER PARA LO MISMO.

Le compartimos las oficinas mas cercanas:

Oficina Principal Soacha Centro - Cll 14 NO 10 - 11 Tequendama
Lunes: 7:00 am - 6:00 pm | Martes a Viernes: 7:15 am - 6:00 pm | Sabado: 8:00 am - 1:00 pm

Oficina Quintas - Cll 1 # 6 A 40 Via Indumil
Lunes: 8:00 am - 5:00 pm | Martes a Viernes: 8:15 am - 5:00 pm | Sabado: 8:00 am - 1:00 pm

Quedamos atentos a su respuesta,

Equipo de Atencion al Cliente
Teleconnect""",

    "retiro_fusa": """Buen dia estimado usuario,

Para proceder con su retiro es importante que: SE ENCUENTRE AL DIA CON SU SERVICIO Y ENTREGUE EL EQUIPO DIRECTAMENTE EN OFICINA, sin estos requisitos no se entregara paz y salvo, debe realizar el proceso antes del 25 para no generar facturacion del siguiente mes.

Una vez entregado el equipo podremos enviarle el paz y salvo por este medio.

POR FAVOR ENSENE ESTE CORREO EN LA OFICINA PARA QUE NO TENGA QUE GENERAR CARTA DE RETIRO.

Oficinas Fusagasuga:

Balmoral Principal - Cra 11 # 20-04 - 3203088581
Lunes a Viernes: 8:00 am - 5:00 pm | Sabado: 8:00 am - 2:00 pm

Gran Colombia - Cr 49 # 20-20 - 3016826433
LLano Grande - Multifamiliar Llano Grande Local 5, Cra 83 # 24A Bis 15 - 3222306636
San Fernando - Cra 2 # 25A-09 Barrio Macarena - 3016788813

Si requiere mayor atencion o ayuda por favor indiquenos.

Equipo de Atencion al Cliente
Teleconnect""",

    "retiro_sin_info": """Buen dia estimado usuario,

Para proceder con su retiro es importante que: SE ENCUENTRE AL DIA CON SU SERVICIO Y ENTREGUE EL EQUIPO DIRECTAMENTE EN OFICINA, sin estos requisitos no se entregara paz y salvo.

Por favor, enviemos nombre completo de titular, numero de cedula del titular y numero de telefono.

Quedamos atentos a su respuesta,

Equipo de Atencion al Cliente
Teleconnect""",

    "retiro_debe_clausula": """Buen dia estimado usuario,

Agradecemos su comunicacion, hemos revisado su caso, lamentablemente no podemos exonerarla del pago de la clausula que por contrato se genero en el mes de enero del presente ano, sin embargo, no podemos impedirle que realice la cancelacion del servicio.

Para realizar esta cancelacion es importante que: SE ENCUENTRE AL DIA CON SU SERVICIO Y ENTREGUE EL EQUIPO DIRECTAMENTE EN OFICINA, sin estos requisitos no se generara el retiro de manera correcta. Debe realizar el proceso antes del 25 para no generar facturacion del siguiente mes.

RECUERDE QUE NO SE GENERARA PAZ Y SALVO HASTA QUE EL VALOR DE LA CLAUSULA SEA PAGADO. DESPUES DEL RETIRO SERA CARGADO ESE VALOR EN SISTEMA.

Quedamos atentos a su respuesta,

Equipo de Atencion al Cliente
Teleconnect""",

    "retiro_sin_clausula": """Buen dia estimado usuario,

Lamentamos los inconvenientes presentados, le confirmamos que la informacion de lo sucedido ya fue reportada al area encargada.

SU RETIRO SE EFECTUARA SIN COBRO DE CLAUSULA.

Para proceder con su retiro es importante que: SE ENCUENTRE AL DIA CON SU SERVICIO Y ENTREGUE EL EQUIPO DIRECTAMENTE EN OFICINA, sin estos requisitos no se entregara paz y salvo. Debe realizar el proceso antes del 25 para no generar facturacion del siguiente mes.

Una vez entregado el equipo podremos enviarle el paz y salvo por este medio.

Equipo de Atencion al Cliente
Teleconnect""",

    # ========== FAMILIA 3: CAMBIO DE TITULAR ==========
    "documentos_cambio_titular": """Buen dia estimado,

Agradecemos su comunicacion, por favor para continuar con su solicitud debe enviarnos los siguientes documentos:

- FOTO DEL DOCUMENTO DE IDENTIDAD DEL NUEVO TITULAR
- RECIBO DE SERVICIO PUBLICO DONDE SE EVIDENCIE DIRECCION Y ESTRATO
- CORREO ELECTRONICO
- NOMBRE COMPLETO Y NUMEROS DE CONTACTO DEL NUEVO TITULAR

Estaremos atentos al envio de esta informacion para posteriormente realizar la firma del contrato de manera virtual.

Equipo de Atencion al Cliente
Teleconnect""",

    "enviar_foto_cambio_titular": """Buen dia estimado,

Agradecemos su comunicacion y es de nuestro agrado informarle que su solicitud ha sido aprobada. Sin embargo, se requieren los documentos en FOTO no escaneados ni en fotocopia ya que no son validos para el sistema.

Cuando nos sean enviadas las fotos podremos proseguir con el proceso.

Si lo prefiere puede comunicarse a nuestra linea de WhatsApp con captura de este correo y enviar los documentos para que sean cargados e iniciar el proceso de manera mas rapida.

Recuerde que la nueva titular debera contactarse tambien por WhatsApp cuando le sea indicado para realizar la firma del contrato de manera virtual.

Estaremos atentos a su respuesta.

Equipo de Atencion al Cliente
Teleconnect""",

    # ========== FAMILIA 4: ACTUALIZACION DE DATOS ==========
    "actualizacion_datos_sin_info": """Buen dia estimada,

Agradecemos su comunicacion, para poder ayudarle por favor enviemos la siguiente informacion:

NUMERO DE DOCUMENTO DEL TITULAR DEL SERVICIO
TELEFONO QUE DESEA ACTUALIZAR EN SISTEMA
CORREO QUE DESEA ACTUALIZAR EN SISTEMA

Recuerde que esta actualizacion solo se llevara a cabo si el email desde el cual nos escribe coincide con el email guardado en sistema, de lo contrario debera dirigirse a la oficina de su preferencia con documento original en mano para realizar este proceso.

Estaremos atentos a su respuesta.

Equipo de Atencion al Cliente
Teleconnect""",

    "actualizacion_telefono_unico": """Buen dia estimada usuaria,

Agradecemos su comunicacion y confirmamos que se realizo la actualizacion de datos dejando como unico numero de contacto el {telefono}.

Si requiere mas ayuda o asistencia no dude en contactarnos de nuevo.

Equipo de Atencion al Cliente
Teleconnect""",

    "agregar_otro_telefono": """Buen dia estimada usuaria,

Agradecemos su comunicacion y confirmamos que se realizo la actualizacion de datos agregando como otro numero de contacto el {telefono}.

Si requiere mas ayuda o asistencia no dude en contactarnos de nuevo.

Equipo de Atencion al Cliente
Teleconnect""",

    # ========== FAMILIA 5: ANTI-FRAUDE Y LEGAL ==========
    "correo_no_coincide": """Estimado usuario,

Hemos recibido su solicitud; sin embargo, le informamos que no es posible darle tramite por este medio, ya que el correo desde el cual se realiza la solicitud no coincide con el registrado en nuestro sistema.

De acuerdo con la Ley de Habeas Data y con el fin de proteger su informacion personal, es necesario que se acerque personalmente a una de nuestras oficinas para continuar con el proceso correspondiente.

Le dejamos la direccion de la oficina mas cercana a usted:

{oficina}

Equipo de Atencion al Cliente
Teleconnect""",

    # ========== FAMILIA 6: INFORMATIVAS ==========
    "comprobante_falla": """Buen dia estimado usuario,

Adjunto encontrara el comprobante de la falla actual en su zona.

Si requiere mas atencion o ayuda no dude en contactarse de nuevo.

Equipo de Atencion al Cliente
Teleconnect""",

    "lineas_atencion": """Buen dia estimado usuario,

Para esta solicitud es necesario que se ponga en contacto con nuestro centro de atencion al usuario:

PBX 601 9191236
WhatsApp 333 6178496
PAGINA WEB: https://teleconet.co

Recuerde tener a mano los datos del titular del servicio: CEDULA, TELEFONOS DE CONTACTO Y CORREO ELECTRONICO.

Esperamos que su solicitud pueda ser gestionada con prontitud.

Equipo de Atencion al Cliente
Teleconnect""",

    "respuesta_pqr": """Buen dia,

Adjunto podra encontrar la respuesta a su reclamacion.

Esperamos que la respuesta sea de su agrado.

Equipo de Atencion al Cliente
Teleconnect""",

    "paz_y_salvo": """Buen dia,

Adjunto podra encontrar el paz y salvo de su retiro.

Le deseamos un excelente resto de semana.

Equipo de Atencion al Cliente
Teleconnect""",

    "soporte_tecnico_evidencia": """Buen dia estimada,

Agradecemos su comunicacion, para poder ayudarle el equipo de soporte tecnico nos solicita la siguiente verificacion:

- Test de velocidad realizado desde un computador con conexion alambrica al modem (NO WIFI)
- Donde se evidencie fecha y hora del mismo
- Descripcion exacta del inconveniente presentado
- Captura o fotografia del mismo

Estaremos atentos a su respuesta.

Equipo de Atencion al Cliente
Teleconnect""",

    "actualizacion_caso": """Estimado(a),

TELECONET le informa que su CASO ha sido ACTUALIZADO y puede verificarlo en SU CORREO SPAM O NO DESEADO, tambien en el siguiente enlace https://user.front.pqrs.app/#/auth/login.

Si necesita mayor asistencia no dude en contactarse.

Equipo de Atencion al Cliente
Teleconnect""",

    "medios_de_pago": """Buen dia estimado usuario,

Le recordamos nuestros medios de pago:

PAGO ELECTRONICO PSE:
- Boton VERDE television: https://geus.teleconet.co/#/
- Boton ROJO internet: https://usuarios.teleconet.co/#/welcome/login

PAGO POR BANCOLOMBIA: La referencia de pago es el numero de cedula del titular del servicio.
- Corresponsal Bancolombia: Convenio 92189
- Sucursales Virtuales Bancolombia: Convenio 12431

FECHAS DE PAGO:
- Pago oportuno: hasta el dia 10 de cada mes
- Fecha limite de pago: hasta el 25 de cada mes
- Cortes del servicio: durante los primeros dias de cada mes
- Pagos entre el 25 y 30: estado en mora con aviso de pago inmediato
- Pagos despues del 30: generan cobro de reconexion

Si requiere mayor atencion o ayuda no dude en contactarse de nuevo.

Equipo de Atencion al Cliente
Teleconnect""",
}

# ==================== REGLAS DE SELECCION ====================
# Mapeo de (categoria, sub_caso) -> clave de plantilla
# Si el sub_caso no aplica, usa (categoria, None)

REGLAS_SELECCION = {
    # Sin informacion
    ("sin_info", None): "sin_info",
    ("sin_info", "cambio_clave"): "sin_info_cambio_clave",
    ("sin_info", "lineas_atencion"): "sin_info_lineas",
    
    # Retiros
    ("retiro", None): "retiro_centro",
    ("retiro", "centro"): "retiro_centro",
    ("retiro", "fusa"): "retiro_fusa",
    ("retiro", "sin_info"): "retiro_sin_info",
    ("retiro", "debe_clausula"): "retiro_debe_clausula",
    ("retiro", "sin_clausula"): "retiro_sin_clausula",
    
    # Cambio de titular
    ("cambio_titular", None): "documentos_cambio_titular",
    ("cambio_titular", "documentos"): "documentos_cambio_titular",
    ("cambio_titular", "foto"): "enviar_foto_cambio_titular",
    
    # Actualizacion de datos
    ("actualizacion_datos", None): "actualizacion_datos_sin_info",
    ("actualizacion_datos", "sin_info"): "actualizacion_datos_sin_info",
    ("actualizacion_datos", "telefono_unico"): "actualizacion_telefono_unico",
    ("actualizacion_datos", "otro_telefono"): "agregar_otro_telefono",
    
    # Validacion anti-fraude
    ("correo_no_coincide", None): "correo_no_coincide",
    
    # Soporte tecnico
    ("soporte_tecnico", None): "soporte_tecnico_evidencia",
    
    # Facturacion
    ("facturacion", None): "medios_de_pago",
    
    # Informativas
    ("informativo", None): "lineas_atencion",
    ("informativo", "comprobante_falla"): "comprobante_falla",
    ("informativo", "paz_y_salvo"): "paz_y_salvo",
    ("informativo", "actualizacion_caso"): "actualizacion_caso",
    ("informativo", "respuesta_pqr"): "respuesta_pqr",
    
    # Default
    ("otro", None): "lineas_atencion",
}

# ==================== FUNCION PRINCIPAL ====================

def generar_borrador(categoria, sub_caso=None, datos_cliente=None):
    """
    Genera el texto del borrador de respuesta segun categoria y datos.
    
    Args:
        categoria (str): categoria del correo (retiro, sin_info, facturacion, etc.)
        sub_caso (str, opcional): sub-categoria (fusa, centro, debe_clausula, etc.)
        datos_cliente (dict, opcional): diccionario con datos para rellenar
                                        (nombre, telefono, oficina, etc.)
    
    Returns:
        dict con 'clave_plantilla' y 'texto' del borrador
    """
    if datos_cliente is None:
        datos_cliente = {}
    
    # 1. Seleccionar plantilla segun reglas
    clave = REGLAS_SELECCION.get((categoria, sub_caso))
    if clave is None:
        clave = REGLAS_SELECCION.get((categoria, None))
    if clave is None:
        clave = "lineas_atencion"  # fallback universal
    
    # 2. Obtener plantilla
    plantilla = PLANTILLAS.get(clave, PLANTILLAS["lineas_atencion"])
    
    # 3. Rellenar placeholders con datos del cliente
    datos_default = {
        "nombre": "Estimado usuario",
        "telefono": "XXX XXX XXXX",
        "oficina": "Oficina Principal Soacha Centro - Cll 14 NO 10 - 11 Tequendama",
    }
    datos_merged = {**datos_default, **datos_cliente}
    
    try:
        texto_final = plantilla.format(**datos_merged)
    except KeyError:
        texto_final = plantilla  # si falta un placeholder, dejamos el texto tal cual
    
    return {
        "clave_plantilla": clave,
        "categoria": categoria,
        "sub_caso": sub_caso,
        "texto": texto_final
    }


# ==================== PRUEBA ====================
# Si ejecutas este script directamente, corre algunos ejemplos

if __name__ == "__main__":
    print("=" * 60)
    print("PRUEBAS DEL GENERADOR DE BORRADORES")
    print("=" * 60)
    
    casos_prueba = [
        ("retiro", "centro", {"nombre": "Juan Perez"}),
        ("sin_info", None, {}),
        ("cambio_titular", "documentos", {}),
        ("actualizacion_datos", "telefono_unico", {"telefono": "3001234567"}),
        ("correo_no_coincide", None, {"oficina": "Oficina Soacha Centro"}),
        ("facturacion", None, {}),
        ("soporte_tecnico", None, {}),
    ]
    
    for i, (cat, sub, datos) in enumerate(casos_prueba, 1):
        print(f"\n{'='*60}")
        print(f"CASO {i}: categoria='{cat}', sub_caso='{sub}'")
        print('='*60)
        resultado = generar_borrador(cat, sub, datos)
        print(f"Plantilla seleccionada: {resultado['clave_plantilla']}")
        print(f"\nBORRADOR:\n{resultado['texto']}")
    
    print("\n" + "=" * 60)
    print(f"Total de plantillas disponibles: {len(PLANTILLAS)}")
    print(f"Total de reglas de seleccion: {len(REGLAS_SELECCION)}")
    print("=" * 60)