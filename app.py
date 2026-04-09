from flask import Flask, render_template, request
import json
from datetime import datetime, timedelta

app = Flask(__name__)

# =========================
# GOLD TRACKER
# =========================

farm_data = {
    "Dragonfall": {"tipo": "hora", "gold": 30},
    "Drizzlewood Coast": {"tipo": "hora", "gold": 32},
    "Fractals T4": {"tipo": "hora", "gold": 25},
    "Strikes": {"tipo": "hora", "gold": 20},
    "Silverwastes": {"tipo": "hora", "gold": 18},
    "Dragonstorm": {"tipo": "hora", "gold": 15},
    "Convergences": {"tipo": "hora", "gold": 18},
    "Battle for Jade Sea": {"tipo": "hora", "gold": 22},
    "Dragon's End": {"tipo": "hora", "gold": 28},
    "Gyala Delve": {"tipo": "hora", "gold": 16},
    "Raids": {"tipo": "semana", "gold": 60}
}

hour_options = [x / 2 for x in range(1, 49)]
day_options = list(range(1, 8))


# =========================
# FUNÇÕES AUXILIARES
# =========================

def carregar_metas():
    with open("data/metas.json", "r", encoding="utf-8") as arquivo:
        return json.load(arquivo)


def formatar_horario(dt):
    return dt.strftime("%H:%M")


def gerar_rota(horario_inicio_str, tempo_disponivel, metas):
    inicio = datetime.strptime(horario_inicio_str, "%H:%M")
    tempo_restante = tempo_disponivel
    horario_atual = inicio

    rota = []
    gold_total = 0

    # prioridade manual para rota simples e útil
    prioridades = [
        "Fractals T4",
        "Dragonstorm",
        "Dragonfall",
        "Drizzlewood Coast",
        "Strikes",
        "Dragon's End",
        "Battle for Jade Sea",
        "Silverwastes",
        "Convergences",
        "Gyala Delve",
        "Raids"
    ]

    metas_ordenadas = sorted(
        metas,
        key=lambda meta: prioridades.index(meta["nome"]) if meta["nome"] in prioridades else 999
    )

    for meta in metas_ordenadas:
        duracao = meta["duracao_minutos"]

        if duracao <= tempo_restante:
            rota.append({
                "nome": meta["nome"],
                "tipo": meta["tipo"],
                "inicio": formatar_horario(horario_atual),
                "fim": formatar_horario(horario_atual + timedelta(minutes=duracao)),
                "duracao": duracao,
                "gold": meta["gold"]
            })

            horario_atual += timedelta(minutes=duracao)
            tempo_restante -= duracao
            gold_total += meta["gold"]

    return rota, gold_total, tempo_restante


# =========================
# ROTAS
# =========================

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/gold-tracker", methods=["GET", "POST"])
def gold_tracker():
    resultado = None
    comparacao = []

    if request.method == "POST":
        horas_por_dia = float(request.form["horas_por_dia"])
        dias_por_semana = int(request.form["dias_por_semana"])
        conteudo = request.form["conteudo"]

        dados_conteudo = farm_data[conteudo]
        tipo = dados_conteudo["tipo"]
        gold_base = dados_conteudo["gold"]

        if tipo == "hora":
            gold_diario = int(horas_por_dia * gold_base)
            gold_semanal = int(gold_diario * dias_por_semana)
        else:
            gold_diario = 0
            gold_semanal = gold_base

        resultado = {
            "conteudo": conteudo,
            "tipo": tipo,
            "horas_por_dia": horas_por_dia,
            "dias_por_semana": dias_por_semana,
            "gold_por_hora": gold_base if tipo == "hora" else None,
            "gold_diario": gold_diario,
            "gold_semanal": gold_semanal
        }

        for nome_conteudo, dados in farm_data.items():
            if dados["tipo"] == "hora":
                gold_diario_item = int(horas_por_dia * dados["gold"])
                gold_semanal_item = int(gold_diario_item * dias_por_semana)
                comparacao.append({
                    "conteudo": nome_conteudo,
                    "tipo": "Por hora",
                    "gold_base": f'{dados["gold"]}g/h',
                    "gold_diario": gold_diario_item,
                    "gold_semanal": gold_semanal_item
                })
            else:
                comparacao.append({
                    "conteudo": nome_conteudo,
                    "tipo": "Semanal",
                    "gold_base": f'{dados["gold"]}g/semana',
                    "gold_diario": "-",
                    "gold_semanal": dados["gold"]
                })

    return render_template(
        "gold_tracker.html",
        resultado=resultado,
        comparacao=comparacao,
        farm_data=farm_data,
        hour_options=hour_options,
        day_options=day_options
    )


@app.route("/route-planner", methods=["GET", "POST"])
def route_planner():
    metas = carregar_metas()
    resultado = None
    rota_sugerida = []
    gold_total = 0
    tempo_restante = 0

    if request.method == "POST":
        horario_inicio = request.form["horario_inicio"]
        tempo_disponivel = int(request.form["tempo_disponivel"])

        rota_sugerida, gold_total, tempo_restante = gerar_rota(
            horario_inicio,
            tempo_disponivel,
            metas
        )

        resultado = {
            "horario_inicio": horario_inicio,
            "tempo_disponivel": tempo_disponivel
        }

    return render_template(
        "route_planner.html",
        metas=metas,
        resultado=resultado,
        rota_sugerida=rota_sugerida,
        gold_total=gold_total,
        tempo_restante=tempo_restante
    )


if __name__ == "__main__":
    app.run(debug=True)