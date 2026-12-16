# -*- coding: utf-8 -*-
"""
Sistema Experto de Becas — UTNC
Página de inicio + chatbot BecaBot (sin formulario).
"""

from flask import Flask, render_template, request, jsonify, session
import chatbot

app = Flask(__name__)
app.secret_key = "utnc-becas-2026"


# ===== Página de inicio =====
@app.route("/")
def inicio():
    return render_template("index.html")


# ===== Chatbot =====
@app.route("/chat", methods=["POST"])
def chat():
    datos = request.get_json(silent=True) or {}
    mensaje = datos.get("mensaje", "")
    sid = session.get("sid", "default")
    resultado = chatbot.responder(mensaje, sid)
    return jsonify(resultado)


@app.route("/chat/sugerencias")
def chat_sugerencias():
    return jsonify({"sugerencias": chatbot.sugerencias_iniciales()})


if __name__ == "__main__":
    app.run(debug=True)
