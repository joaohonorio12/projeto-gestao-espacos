# 🏢 Sistema Inteligente de Gestão de Espaços (MVP)

Protótipo desenvolvido para alocação inteligente de equipes em espaços corporativos, aplicando conceitos de **Qualidade e Testes para Sistemas Baseados em IA (ISTQB CT-AI)**.

## 🚀 Como funciona o Motor de Alocação?
O sistema utiliza uma **Heurística de Score** para evitar o problema da "Caixa Preta". A alocação é feita em duas etapas:
1. **Hard Constraints (Filtros Rígidos):** Elimina salas que não possuem capacidade física ou acessibilidade (quando exigido pela equipe).
2. **Soft Constraints (Score):** Pontua as salas restantes priorizando a taxa de ocupação (evitando ociosidade) e preferências de andar.

## 🧪 Testes Metamórficos (Lidando com o Problema do Oráculo)
Como não existe um "gabarito" fixo para a alocação perfeita, validamos o sistema matematicamente usando testes metamórficos no `Pytest`:
- **Teste de Capacidade:** Nenhuma equipe pode exceder a capacidade física da sala.
- **Teste de Expansão (Metamórfico):** Adicionar uma nova sala ao prédio nunca pode diminuir a quantidade de equipes alocadas.
- **Teste de Remoção de Restrição (Metamórfico):** Remover a exigência de acessibilidade de uma equipe deve aumentar ou manter o número de opções de alocação.

## ⚙️ CI/CD e Qualidade Contínua
Este repositório possui Integração Contínua via **GitHub Actions**. A cada novo commit, um servidor limpo (Ubuntu) é criado, as dependências são instaladas e a suíte de testes do Pytest é executada automaticamente. Se os testes metamórficos falharem, a alteração é bloqueada.

## 📊 Governança e Explicabilidade
- **Explicabilidade:** O motor gera texto explicando exatamente por que uma sala foi escolhida (Ex: *"Ocupação prevista de 92%, melhor equilíbrio contra ociosidade"*).
- **Human-in-the-Loop:** O sistema atua como recomendador. Exceções não são mascaradas; se uma equipe é maior que a maior sala disponível, o sistema aborta a operação daquela equipe e gera um alerta para intervenção do Coordenador Geral.

## 🛠️ Stack Tecnológico
- **Back-end & Algoritmo:** Python.
- **Testes Automatizados:** Pytest (Testes Metamórficos).
- **Front-end / Dashboard:** Next.js, React e Recharts (Componente UI `dashboard.tsx`).
- **CI/CD:** GitHub Actions (`ci.yml`).