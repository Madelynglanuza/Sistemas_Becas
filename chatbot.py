# -*- coding: utf-8 -*-
"""
BecaBot: motor de coincidencia del Sistema Experto de Becas de la UTNC.
No usa IA: trabaja con palabras clave y reglas, como un sistema experto clásico.
Primero pregunta el género para adaptar el trato, luego resuelve dudas
y recuerda la carrera que mencionaste para los mensajes siguientes.
"""

import random
import re

# ===== Estado de cada conversación (en memoria) =====
sesiones = {}

# ===== Las 5 becas de carrera de la UTNC =====
BECAS_INFO = {
    "sistemas": ("Beca de Ingeniería en Sistemas", 80, 85,
                 "promedio de 85 o más y estar inscrito en la carrera"),
    "farmacia": ("Beca de Farmacia", 80, 85,
                 "promedio de 85 o más y estar inscrito en la carrera"),
    "derecho": ("Beca de Licenciatura en Derecho", 80, 85,
                "promedio de 85 o más y estar inscrito en la carrera"),
    "agropecuaria": ("Beca de Ingeniería Agropecuaria", 75, 80,
                     "promedio de 80 o más y estar inscrito en la carrera"),
    "ingles": ("Beca de Inglés", 60, 75,
               "promedio de 75 o más y estar inscrito en la carrera"),
}

# ===== Saludos según género =====
SALUDOS = {
    "mujer": ["¡Hola, bienvenida! 💜", "¡Qué gusto tenerte por aquí! 🧡"],
    "hombre": ["¡Hola, bienvenido! 🧡", "¡Qué gusto tenerte por aquí! 💪"],
    "neutral": ["¡Hola! 🧡", "¡Qué gusto tenerte por aquí! 🎓"],
}

# ===== Reglas del sistema experto =====
REGLAS_CHAT = [
    {
        "claves": ["promedio", "nota", "calificacion", "calificación", "notas"],
        "respuesta": (
            "¡Buena pregunta! 📚 El promedio mínimo depende de la beca: "
            "Sistemas, Farmacia y Derecho piden 85 o más; Agropecuaria pide 80; "
            "e Inglés pide 75. Si me dices qué carrera te interesa y tu promedio, "
            "te digo si calificas."
        ),
    },
    {
        "claves": ["documento", "papeles", "requisito", "requisitos", "entregar", "expediente"],
        "respuesta": (
            "Los documentos base son: 📄 cédula de identidad, certificado de notas, "
            "constancia de ingresos del hogar, carta de motivación y comprobante de domicilio. "
            "Según la beca se agregan: constancia de matrícula de la carrera y, "
            "en Derecho, una carta de recomendación de un docente."
        ),
    },
    {
        "claves": ["plazo", "fecha", "cuando", "cuándo", "cierre", "convocatoria", "inscribir", "inscripción"],
        "respuesta": (
            "Las convocatorias abren dos veces al año: 📅 primer semestre (enero–febrero) "
            "y segundo semestre (julio–agosto). El cierre suele ser 15 días después de la apertura. "
            "Te recomiendo tener los documentos listos antes de que abra."
        ),
    },
    {
        "claves": ["tipo", "tipos", "becas", "cuales", "cuáles", "opciones", "todas", "lista"],
        "respuesta": (
            "En la UTNC manejamos cinco becas de carrera: 🎓 Ingeniería en Sistemas (80%), "
            "Farmacia (80%), Licenciatura en Derecho (80%), Ingeniería Agropecuaria (75%) "
            "e Inglés (60%). ¿Quieres que te cuente de alguna en particular?"
        ),
    },
    {
        "claves": ["sistemas", "programacion", "programación", "software", "informatica", "informática"],
        "respuesta": (
            "La Beca de Ingeniería en Sistemas 💻 cubre el 80% de la matrícula. "
            "Pide promedio de 85 o más y estar inscrito en la carrera. "
            "Es la beca con más solicitudes de la facultad de ingeniería."
        ),
    },
    {
        "claves": ["farmacia", "medicamento", "quimica", "química", "salud"],
        "respuesta": (
            "La Beca de Farmacia 💊 cubre el 80% de la matrícula. "
            "Pide promedio de 85 o más y estar inscrito en la carrera. "
            "Es ideal si te va bien en química y biología."
        ),
    },
    {
        "claves": ["derecho", "abogacia", "abogacía", "leyes", "juridico", "jurídico", "legal"],
        "respuesta": (
            "La Beca de Licenciatura en Derecho ⚖️ cubre el 80% de la matrícula. "
            "Pide promedio de 85 o más y estar inscrito en la carrera. "
            "Es una de las carreras con más demanda en la UTNC, así que el comité "
            "revisa también tu carta de motivación."
        ),
    },
    {
        "claves": ["agropecuaria", "agro", "campo", "agricola", "agrícola"],
        "respuesta": (
            "La Beca de Ingeniería Agropecuaria 🌱 cubre el 75% de la matrícula. "
            "Pide promedio de 80 o más y estar inscrito en la carrera."
        ),
    },
    {
        "claves": ["ingles", "inglés", "idioma", "idiomas", "bilingue", "bilingüe"],
        "respuesta": (
            "La Beca de Inglés 🗣️ cubre el 60% de la matrícula. "
            "Pide promedio de 75 o más y estar inscrito en la carrera. "
            "Si tienes certificación B1 o superior, menciónalo — suma puntos."
        ),
    },
    {
        "claves": ["perder", "pierdo", "mantener", "conservar", "renovar", "renovación"],
        "respuesta": (
            "Para conservar la beca necesitas mantener el promedio exigido, aprobar todas "
            "las materias y cumplir las horas de servicio o participación que pida tu beca. "
            "Si bajas del mínimo, entras en periodo de gracia de un semestre para recuperar. ⚠️"
        ),
    },
    {
        "claves": ["hola", "buenas", "hey", "saludos", "qué tal", "que tal"],
        "respuesta": (
            "¡Holaaa! 👋 Soy BecaBot, el asistente de becas de la UTNC. Pregúntame por "
            "requisitos, promedios, documentos, plazos o las becas de cada carrera."
        ),
    },
    {
        "claves": ["gracias", "thanks", "genial", "buenisimo", "buenísimo"],
        "respuesta": "¡Con gusto! 💜 Si te surge otra duda, aquí estoy. ¡Éxitos con tu solicitud!",
    },
    {
        "claves": ["no se", "no sé", "ayuda", "ayudame", "ayúdame", "que hago", "qué hago"],
        "respuesta": (
            "Tranqui, vamos paso a paso 💪 Lo primero es saber qué carrera te interesa. "
            "Puedes preguntarme: «¿qué becas hay?», «¿qué documentos pido?» "
            "o «¿cuál es el promedio mínimo?»."
        ),
    },
]

SUGERENCIAS = (
    "Puedes preguntarme por: requisitos, promedio mínimo, documentos, "
    "plazos, becas por carrera o cómo mantenerla."
)

RESPUESTA_DEFECTO = (
    "Mmm, esa no la tengo en mi base de conocimiento 🤔 "
    "Soy un sistema experto de reglas, así que solo sé de becas. " + SUGERENCIAS
)


# ===== Utilidades =====
def _normalizar(texto: str) -> str:
    """Pasa a minúsculas y quita tildes para comparar mejor."""
    reemplazos = {"á": "a", "é": "e", "í": "i", "ó": "o", "ú": "u", "ü": "u", "ñ": "n"}
    texto = (texto or "").lower().strip()
    for a, b in reemplazos.items():
        texto = texto.replace(a, b)
    return texto


def _detectar_genero(texto):
    t = _normalizar(texto)
    if any(p in t for p in ["mujer", "femenino", "chica", "soy ella"]):
        return "mujer"
    if any(p in t for p in ["hombre", "masculino", "chico", "soy el"]):
        return "hombre"
    if any(p in t for p in ["prefiero no", "no decirlo", "no decir", "otro"]):
        return "neutral"
    return None


def _detectar_carrera(texto):
    """Devuelve la clave de la carrera mencionada, o None."""
    mapa = {
        "sistemas": ["sistemas", "sistema", "informatica", "informática", "software",
                     "computacion", "computación", "ingenieria de sistema"],
        "farmacia": ["farmacia", "farmaceutica", "farmacéutica"],
        "derecho": ["derecho", "leyes", "abogacia", "abogacía", "juridico", "jurídico"],
        "agropecuaria": ["agropecuaria", "agro", "agricola", "agrícola"],
        "ingles": ["ingles", "inglés", "idioma", "idiomas"],
    }
    for clave, palabras in mapa.items():
        if any(p in texto for p in palabras):
            return clave
    return None


def _detectar_promedio(texto):
    """Busca un número tipo '78', '85.5' o '90%' en el mensaje."""
    candidatos = re.findall(r"\b(\d{1,3}(?:[.,]\d{1,2})?)\b", texto or "")
    for c in candidatos:
        try:
            valor = float(c.replace(",", "."))
        except ValueError:
            continue
        if 0 <= valor <= 100:
            return valor
    return None


def sugerencias_iniciales():
    """Botones rápidos que se muestran al abrir el chat."""
    return [
        "¿Qué becas hay?",
        "¿Qué documentos necesito?",
        "¿Cuál es el promedio mínimo?",
        "¿Cuándo son las convocatorias?",
    ]


# ===== Motor =====
def responder(pregunta: str, session_id: str = "default") -> dict:
    """
    Devuelve {'respuesta': str, 'sugerencias': list, 'encontrado': bool, 'coincidencias': list}
    """
    sesion = sesiones.setdefault(
        session_id, {"genero": None, "etapa": "genero", "carrera": None}
    )
    limpio = _normalizar(pregunta)

    # ===== Etapa 1: preguntar el género =====
    if sesion["etapa"] == "genero":
        genero = _detectar_genero(pregunta)
        if genero is None:
            return {
                "respuesta": (
                    "Antes de empezar, cuéntame: ¿te identificas como mujer, "
                    "hombre, o prefieres no decirlo? Así te trato como corresponde. 😊"
                ),
                "sugerencias": ["Mujer", "Hombre", "Prefiero no decirlo"],
                "encontrado": False,
                "coincidencias": [],
            }
        sesion["genero"] = genero
        sesion["etapa"] = "chat"
        saludo = random.choice(SALUDOS[genero])
        return {
            "respuesta": (
                f"{saludo} Soy BecaBot, el asistente de becas de la UTNC. "
                "Puedo contarte qué becas existen por carrera, qué necesitas para "
                "calificar y cómo aplicar. ¿Qué carrera te interesa estudiar?"
            ),
            "sugerencias": ["Ingeniería en Sistemas", "Farmacia",
                            "Licenciatura en Derecho", "Ingeniería Agropecuaria",
                            "Inglés", "Ver todas las becas"],
            "encontrado": True,
            "coincidencias": [],
        }

    # ===== Etapa 2: chat normal =====
    if not limpio:
        return {
            "respuesta": "Escríbeme algo y te ayudo 😊 " + SUGERENCIAS,
            "sugerencias": sugerencias_iniciales(),
            "encontrado": False,
            "coincidencias": [],
        }

    # 0) Detectar carrera y promedio en este mensaje
    carrera_nueva = _detectar_carrera(limpio)
    promedio = _detectar_promedio(limpio)

    # Si mencionó carrera, la recordamos para los siguientes mensajes
    if carrera_nueva:
        sesion["carrera"] = carrera_nueva

    carrera = sesion.get("carrera")

    # Si hay carrera (nueva o recordada) y hay promedio -> veredicto
    if carrera and promedio is not None:
        nombre, cobertura, minimo, requisito = BECAS_INFO[carrera]
        if promedio >= minimo:
            respuesta = (
                f"¡Sí calificas! 🎉 Con {promedio:g} de promedio cumples el mínimo "
                f"de {minimo} que pide la {nombre}, que cubre el {cobertura}% de la matrícula. "
                "El siguiente paso es llevar tus documentos a la oficina de becas."
            )
        else:
            respuesta = (
                f"Casi, pero no del todo 😕 La {nombre} pide {minimo} de promedio "
                f"y tú tienes {promedio:g}. Te faltan {minimo - promedio:g} puntos. "
                f"La beca cubre el {cobertura}% de la matrícula, así que vale la pena "
                "intentar el próximo semestre."
            )
        return {
            "respuesta": respuesta,
            "sugerencias": sugerencias_iniciales(),
            "encontrado": True,
            "coincidencias": [carrera],
        }

    # Si hay carrera pero todavía no hay promedio -> pedirlo
    if carrera and carrera_nueva:
        nombre, cobertura, minimo, requisito = BECAS_INFO[carrera]
        return {
            "respuesta": (
                f"La {nombre} 🎓 cubre el {cobertura}% de la matrícula. "
                f"Pide {requisito}. Si me dices tu promedio, te digo si calificas."
            ),
            "sugerencias": sugerencias_iniciales(),
            "encontrado": True,
            "coincidencias": [carrera],
        }

    # 1) Buscar reglas cuyas claves aparezcan en la pregunta
    encontradas = []
    for regla in REGLAS_CHAT:
        for clave in regla["claves"]:
            if _normalizar(clave) in limpio:
                encontradas.append(regla)
                break

    if encontradas:
        encontradas.sort(key=lambda r: len(r["claves"]), reverse=True)
        regla = encontradas[0]
        return {
            "respuesta": regla["respuesta"],
            "sugerencias": sugerencias_iniciales(),
            "encontrado": True,
            "coincidencias": [c for c in regla["claves"] if _normalizar(c) in limpio],
        }

    # 2) Sin coincidencia -> respuesta amable con sugerencias
    return {
        "respuesta": RESPUESTA_DEFECTO,
        "sugerencias": sugerencias_iniciales(),
        "encontrado": False,
        "coincidencias": [],
    }
