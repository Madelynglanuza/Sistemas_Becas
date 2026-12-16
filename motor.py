# Base de conocimiento: (nombre de la regla, condición, beca que activa)
REGLAS = [
    ("Promedio sobresaliente",
     lambda h: h["promedio"] >= 90,
     "Beca de Excelencia Académica"),

    ("Promedio alto + ingreso bajo",
     lambda h: h["promedio"] >= 80 and h["ingreso"] <= 15000,
     "Beca de Apoyo Socioeconómico"),

    ("Ingreso muy bajo",
     lambda h: h["ingreso"] <= 8000,
     "Beca de Subsistencia Estudiantil"),

    ("Discapacidad registrada",
     lambda h: h["discapacidad"],
     "Beca de Inclusión"),

    ("Pertenencia indígena o afrodescendiente",
     lambda h: h["indigena"],
     "Beca de Pueblos Originarios"),

    ("Primera generación universitaria",
     lambda h: h["primera_generacion"],
     "Beca Primera Generación"),

    ("Zona rural + ingreso bajo",
     lambda h: h["zona_rural"] and h["ingreso"] <= 12000,
     "Beca de Movilidad Rural"),

    ("Trabaja y estudia",
     lambda h: h["trabaja"] and h["promedio"] >= 75,
     "Beca de Esfuerzo Laboral"),
        ("Madre o padre soltero",
     lambda h: h["madre_soltera"],
     "Beca para Madres y Padres Solteros"),

    ("Tiene hijos a cargo",
     lambda h: h["hijos"] and h["ingreso"] <= 18000,
     "Beca de Apoyo Familiar"),

    ("Condición de salud crónica",
     lambda h: h["salud_cronica"],
     "Beca de Atención a la Salud"),

    ("Voluntariado y extracurricular",
     lambda h: h["extracurricular"] and h["promedio"] >= 80,
     "Beca de Liderazgo Estudiantil"),

    ("Vive solo/a",
     lambda h: h["vive_solo"] and h["ingreso"] <= 12000,
     "Beca de Independencia Estudiantil"),

    ("Sin internet en casa",
     lambda h: not h["internet"],
     "Beca de Conectividad Digital"),

    ("Ingreso por persona muy bajo",
     lambda h: (h["ingreso"] / max(h["personas"], 1)) <= 3000,
     "Beca de Vulnerabilidad Económica"),

    ("Ya tiene otra beca",
     lambda h: h["otra_beca"],
     "Beca Complementaria"),

]


class MotorInferencia:
    def evaluar(self, hechos):
        becas = []
        reglas_disparadas = []

        for nombre, condicion, beca in REGLAS:
            try:
                if condicion(hechos):
                    reglas_disparadas.append(nombre)
                    if beca not in becas:
                        becas.append(beca)
            except (TypeError, KeyError):
                continue

        return becas, reglas_disparadas
