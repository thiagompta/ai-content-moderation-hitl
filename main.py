from typing import TypedDict, Optional
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.sqlite import SqliteSaver


# ======================
# Estado
# ======================
class AgentState(TypedDict):
    comentario_original: str
    analise_do_agente: Optional[str]
    politicas_relevantes: Optional[str]
    status_da_moderacao: Optional[str]
    justificativa_final: Optional[str]

# ======================
# Agentes
# ======================
def agente_analisador(state: AgentState) -> AgentState:
    comentario = state["comentario_original"].lower()
    palavras_proibidas = ["idiota", "spam", "link suspeito", "ofensivo"]

    if any(p in comentario for p in palavras_proibidas):
        state["analise_do_agente"] = "Comentário potencialmente problemático"
        state["status_da_moderacao"] = "Revisao_Necessaria"
    else:
        state["analise_do_agente"] = "Comentário adequado"
        state["status_da_moderacao"] = "Aprovado"

    return state

def agente_pesquisador_politicas(state: AgentState) -> AgentState:
    state["politicas_relevantes"] = """
    Diretrizes da Comunidade:
    1. É proibido spam ou autopromoção.
    2. Linguagem ofensiva ou ataques pessoais não são permitidos.
    3. Comentários devem ser construtivos.
    """
    return state

def agente_revisor(state: AgentState) -> AgentState:
    comentario = state["comentario_original"].lower()

    if "spam" in comentario or "link suspeito" in comentario:
        state["status_da_moderacao"] = "Remover"
        state["justificativa_final"] = "Comentário removido por violar política de spam."
    else:
        state["status_da_moderacao"] = "Editar"
        state["justificativa_final"] = (
            "Comentário contém linguagem inadequada e deve ser editado."
        )
    return state

def executar_acao_final(state: AgentState) -> AgentState:
    print("\n✅ Ação final executada:")
    print(f"Status: {state['status_da_moderacao']}")
    print(f"Justificativa: {state['justificativa_final']}")
    return state

# ======================
# Decisão condicional
# ======================
def decidir_fluxo(state: AgentState) -> str:
    if state["status_da_moderacao"] == "Revisao_Necessaria":
        return "pesquisador_politicas"
    return "final"

# ======================
# Construção do grafo
# ======================
graph = StateGraph(AgentState)

graph.add_node("analisador", agente_analisador)
graph.add_node("pesquisador_politicas", agente_pesquisador_politicas)
graph.add_node("revisor", agente_revisor)
graph.add_node("executar_acao_final", executar_acao_final)

graph.set_entry_point("analisador")

graph.add_conditional_edges(
    "analisador",
    decidir_fluxo,
    {
        "pesquisador_politicas": "pesquisador_politicas",
        "final": "executar_acao_final"
    }
)

graph.add_edge("pesquisador_politicas", "revisor")
graph.add_edge("revisor", "executar_acao_final")
graph.add_edge("executar_acao_final", END)

with SqliteSaver.from_conn_string("moderacao.db") as checkpointer:
    moderacao_graph = graph.compile(
        interrupt_before=["executar_acao_final"],
        checkpointer=checkpointer
    )

    # ======================
    # Configuração do fluxo
    # ======================
    config = {
        "configurable": {
            "thread_id": "moderacao-1"
        }
    }

    estado_inicial = {
        "comentario_original": "Gostei muito do curso, explicação clara",
        "analise_do_agente": None,
        "politicas_relevantes": None,
        "status_da_moderacao": None,
        "justificativa_final": None
}

    # ======================
    # EXECUÇÃO ATÉ PAUSAR
    # ======================
    for evento in moderacao_graph.stream(estado_inicial, config=config):
        print("\n🧩 Evento recebido:")
        print(evento)

        if "__interrupt__" in evento:
            snapshot = moderacao_graph.get_state(config)

            print("\n🔎 Recomendação do agente:")
            print("Status:", snapshot.values["status_da_moderacao"])
            print("Justificativa:", snapshot.values["justificativa_final"])

            nova_justificativa = input(
                "\nDigite nova justificativa ou ENTER para manter: "
            )

            if nova_justificativa.strip():
                moderacao_graph.update_state(
                    config,
                    {"justificativa_final": nova_justificativa}
                )

            print("\n▶️ Retomando fluxo...\n")
            break

    # ======================
    # RETOMADA DO FLUXO
    # ======================
    for evento in moderacao_graph.stream(None, config=config):
        print("\n🧩 Evento final:")
        print(evento)