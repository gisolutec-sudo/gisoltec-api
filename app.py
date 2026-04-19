from flask import Flask, jsonify, request
from flask_cors import CORS
import os, datetime, json
from pathlib import Path

app = Flask(__name__)
CORS(app)

BASE = Path(r"C:\Users\GABRIELXAVIER\assitente")
AGENTES = BASE / "agentes"

# Carregar variaveis de ambiente
_env = BASE / ".env"
if _env.exists():
    for line in _env.read_text().splitlines():
        if "=" in line and not line.startswith("#"):
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip())

@app.route("/", methods=["GET"])
def health():
    return jsonify({"status": "ok", "servico": "GiSoltec API", "versao": "1.0"})

@app.route("/licitacoes/responder", methods=["POST"])
def responder_licitacao():
    data = request.json or {}
    pendente = {
        "orgao": data.get("orgao", ""),
        "assunto": data.get("assunto", ""),
        "email": data.get("email_contato", ""),
        "data": datetime.datetime.now().isoformat(),
        "origem": "licitaflow"
    }
    arq = AGENTES / "cotacao_gov_pendente.json"
    lst = json.loads(arq.read_text()) if arq.exists() else []
    lst.append(pendente)
    arq.write_text(json.dumps(lst, ensure_ascii=False, indent=2))
    return jsonify({"sucesso": True, "mensagem": f"Licitacao de {pendente['orgao']} registrada"})

@app.route("/alertas/prazo", methods=["POST"])
def alerta_prazo():
    data = request.json or {}
    alerta = {
        "tipo": "prazo_licitacao",
        "mensagem": f"PRAZO: Edital {data.get('numero_edital','')} - {data.get('orgao','')} vence em {data.get('dias_restantes',0)} dias",
        "data": datetime.datetime.now().isoformat()
    }
    arq = AGENTES / "alertas_licitaflow.json"
    lst = json.loads(arq.read_text()) if arq.exists() else []
    lst.append(alerta)
    arq.write_text(json.dumps(lst, ensure_ascii=False, indent=2))
    return jsonify({"sucesso": True, "mensagem": alerta["mensagem"]})

@app.route("/propostas/gerar", methods=["POST"])
def gerar_proposta():
    data = request.json or {}
    pendente = {
        "orgao": data.get("orgao", ""),
        "itens": data.get("itens", []),
        "email_destino": data.get("email_destino", ""),
        "data": datetime.datetime.now().isoformat(),
        "origem": "licitaflow"
    }
    arq = AGENTES / "propostas_licitaflow.json"
    lst = json.loads(arq.read_text()) if arq.exists() else []
    lst.append(pendente)
    arq.write_text(json.dumps(lst, ensure_ascii=False, indent=2))
    return jsonify({"sucesso": True, "mensagem": f"Proposta para {pendente['orgao']} enfileirada", "previsao": "15 minutos"})

@app.route("/dashboard/stats", methods=["GET"])
def dashboard_stats():
    def contar(nome):
        f = AGENTES / f"{nome}_log.json"
        try: return len(json.loads(f.read_text())) if f.exists() else 0
        except: return 0
    return jsonify({
        "propostas_enviadas": contar("proposta"),
        "cotacoes_gov": contar("cotacao_gov"),
        "cotacoes_suporte": contar("cotacao"),
        "followups": contar("followup"),
        "ultima_atualizacao": datetime.datetime.now().isoformat()
    })

@app.route("/openapi.json", methods=["GET"])
def openapi_spec():
    return jsonify({
        "openapi": "3.0.0",
        "info": {"title": "GiSoltec Agents API", "version": "1.0.0", "description": "API dos agentes IA da GiSoltec para integracao com LicitaFlow"},
        "paths": {
            "/licitacoes/responder": {"post": {"summary": "Responder licitacao automaticamente com planilha de precos",
                "requestBody": {"content": {"application/json": {"schema": {"type": "object", "properties": {
                    "orgao": {"type": "string", "description": "Nome do orgao publico"},
                    "assunto": {"type": "string", "description": "Assunto do edital"},
                    "email_contato": {"type": "string", "description": "Email para enviar proposta"}
                }}}}}, "responses": {"200": {"description": "Licitacao registrada para resposta automatica"}}}},
            "/alertas/prazo": {"post": {"summary": "Enviar alerta de prazo via WhatsApp",
                "requestBody": {"content": {"application/json": {"schema": {"type": "object", "properties": {
                    "orgao": {"type": "string"}, "prazo": {"type": "string"},
                    "numero_edital": {"type": "string"}, "dias_restantes": {"type": "integer"}
                }}}}}, "responses": {"200": {"description": "Alerta enviado"}}}},
            "/propostas/gerar": {"post": {"summary": "Gerar proposta PDF e enviar por email",
                "requestBody": {"content": {"application/json": {"schema": {"type": "object", "properties": {
                    "orgao": {"type": "string"}, "email_destino": {"type": "string"},
                    "itens": {"type": "array", "items": {"type": "object"}}
                }}}}}, "responses": {"200": {"description": "Proposta enfileirada"}}}},
            "/dashboard/stats": {"get": {"summary": "Estatisticas dos agentes", "responses": {"200": {"description": "Stats"}}}}
        }
    })

if __name__ == "__main__":
    print("=" * 50)
    print("GiSoltec API rodando em http://localhost:8080")
    print("OpenAPI spec: http://localhost:8080/openapi.json")
    print("=" * 50)
    app.run(host="0.0.0.0", port=5000, debug=False)

