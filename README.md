# 🛡️ Sistema Inteligente de Moderação com Multi-Agentes (LangGraph + Human in the Loop)

Este projeto implementa um sistema inteligente de moderação de comentários utilizando **arquitetura multi-agente com LangGraph** e **Human in the Loop (HITL)**.

O objetivo é auxiliar moderadores humanos a escalar a análise de comentários em uma plataforma de cursos online, garantindo conformidade com as diretrizes da comunidade.

---

## 🚀 Objetivo

Construir um fluxo de trabalho com múltiplos agentes de IA capazes de:

- Analisar automaticamente novos comentários
- Identificar possíveis violações
- Consultar diretrizes da comunidade
- Gerar recomendação de moderação
- Pausar o fluxo para intervenção humana
- Permitir edição da decisão antes da execução final

---

## 🧠 Arquitetura do Sistema

O sistema utiliza **LangGraph** para orquestração de agentes com estado compartilhado.

### 🔹 Agentes Implementados

1. **Agente Analisador**
   - Avalia o comentário
   - Classifica como adequado ou potencialmente problemático

2. **Agente Pesquisador de Políticas**
   - Consulta diretrizes da comunidade
   - Retorna políticas relevantes

3. **Agente Revisor**
   - Consolida análise + políticas
   - Gera recomendação final

4. **Executar Ação Final**
   - Registra a decisão final
   - Executa após aprovação humana

---

## 🔄 Fluxo do Grafo
Analisador
↓
(Se problema)
Pesquisador → Revisor
↓
Interrupt Before Executar Ação Final
↓
Human in the Loop
↓
Execução Final


---

## 🧑‍⚖️ Human in the Loop (HITL)

O sistema implementa intervenção humana real utilizando:

- `interrupt_before`
- `get_state(config)` para snapshot
- `update_state(config, new_values)` para modificar estado
- Persistência com SQLite (`SqliteSaver`)

O moderador pode:

- Aprovar a recomendação
- Editar a justificativa final
- Substituir a decisão do agente

---

## 💾 Persistência

Utiliza:

```python
SqliteSaver

O estado do grafo é salvo em:

moderacao.db

Isso permite:

Pausar execução

Retomar fluxos

Manter histórico por thread_id

🛠️ Tecnologias Utilizadas

Python 3.11 / 3.12

LangGraph

LangChain Core

SQLite

Pydantic

Arquitetura multi-agente

Human in the Loop

▶️ Como Executar
1️⃣ Criar ambiente virtual
py -3.12 -m venv venv
venv\Scripts\activate
2️⃣ Instalar dependências
pip install langgraph==0.0.69 langchain-core==0.1.52 pydantic==1.10.13
3️⃣ Executar o projeto
python main.py
🧪 Testando o Sistema

Exemplo de comentário problemático:

Esse curso é spam e o professor é idiota

O sistema irá:

Analisar automaticamente

Sugerir remoção

Pausar execução

Permitir que o moderador edite a justificativa

Retomar o fluxo

Executar ação final

📌 Exemplo de Intervenção Humana

Agente sugere:

Remover por Spam

Moderador pode alterar para:

Removido por conter link externo não autorizado, conforme política X.