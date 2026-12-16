# Rota Inteligente — Sabor Express

Solução computacional em Python desenvolvida para a disciplina **Artificial Intelligence Fundamentals**, voltada à setorização geográfica de entregas e otimização de rotas nos horários de pico (almoço e jantar) da **Sabor Express**.

## 1. Descrição do Problema e Objetivos
A **Sabor Express** opera entregas rápidas e enfrenta aumento de pedidos simultaneamente ao congestionamento viário nos horários de pico. O objetivo do projeto é:
* Agrupar os pontos de entrega em zonas geográficas a partir da base (`N0`) usando **K-Means**.
* Modelar a malha viária como um grafo com distância (`km`) e tempo estimado em horário de pico (`min`).
* Comparar os algoritmos de busca **BFS**, **DFS** e **A\*** em distância, tempo de pico e nós explorados.
* Gerar tabela comparativa e visualização gráfica das rotas e zonas.

## 2. Estrutura do Projeto

```text
ROTA INTELIGENTE SABOR EXPRESS/
├── data/
│   ├── nos_entregas.csv             # Pontos de entrega, base (N0), coordenadas e demanda
│   └── arestas_ruas.csv             # Conexões viárias, distância (km) e tempo de pico (min)
├── src/
│   ├── clustering.py                # Agrupamento de pontos de entrega com K-Means
│   ├── grafo_busca.py               # Construção do grafo e algoritmos BFS, DFS e A*
│   └── main.py                      # Integração do fluxo, métricas e geração do mapa visual
├── outputs/
│   ├── comparacao_algoritmos.csv    # Tabela comparativa gerada na execução
│   └── mapa_rotas_sabor_express.png # Visualização das zonas, centroides e rotas A*
├── docs/
│   └── relatorio_tecnico.md         # Documentação técnica complementar do projeto
├── requirements.txt                 # Dependências Python do projeto
└── README.md                        # Documentação principal
## 3. Abordagem e Algoritmos Utilizados
* **K-Means (`src/clustering.py`):** agrupa os pontos de entrega em clusters a partir de suas coordenadas e demandas, definindo regiões operacionais próximas aos centroides para organizar o atendimento.
* **BFS (Busca em Largura — `src/grafo_busca.py`):** explora o grafo por níveis/camadas a partir da origem; prioriza menor número de saltos/nós, sem otimizar diretamente distância ou tempo de pico.
* **DFS (Busca em Profundidade — `src/grafo_busca.py`):** avança em profundidade por um ramo antes de retroceder, podendo produzir caminhos mais longos e menos eficientes em congestionamentos.
* **A* (A-Estrela — `src/grafo_busca.py`):** utiliza função de avaliação $f(n) = g(n) + h(n)$, combinando custo acumulado real ($g(n)$) e heurística até o destino ($h(n)$) para encontrar rotas mais eficientes explorando menos nós.

## 4. Diagrama do Modelo e Visualização
O modelo combina a setorização por clusters com a busca no grafo viário e gera a visualização consolidada em `outputs/mapa_rotas_sabor_express.png` (apresentando a base `N0`, os agrupamentos por zona, os centroides e as rotas obtidas com **A\***):

```text
[data/nos_entregas.csv + data/arestas_ruas.csv]
                      │
                      ▼
       [K-Means: clustering.py] ──► Zonas e Centroides
                      │
                      ▼
  [Grafo + BFS / DFS / A*: grafo_busca.py] ──► Métricas de Rota
                      │
                      ▼
          [Pipeline: main.py]
       ├──► outputs/comparacao_algoritmos.csv
       └──► outputs/mapa_rotas_sabor_express.png
       ## 5. Análise dos Resultados, Eficiência, Limitações e Melhorias
Na execução consolidada registada em `outputs/comparacao_algoritmos.csv` e no terminal:
* **A\*** obteve o melhor desempenho geral (`35.5 km`, `166.0 min` e `28` nós explorados no resumo acumulado).
* **BFS** apresentou resultados próximos em distância/tempo (`37.6 km` e `175.0 min`), mas explorando mais nós (`45`).
* **DFS** teve o pior desempenho acumulado (`121.8 km`, `568.0 min` e `67` nós explorados), evidenciando que a busca em profundidade sem custo/heurística é pouco eficiente para este cenário.

**Limitações encontradas:**
* Os tempos de pico e distâncias dependem dos dados estáticos registados nos ficheiros CSV.
* O modelo foca-se na comparação algorítmica de rotas e agrupamento espacial, sem considerar restrições dinâmicas de frota, capacidade de entrega ou janelas de tempo em tempo real.

**Sugestões de melhoria:**
* Integrar dados de trânsito em tempo real com atualização dinâmica dos pesos nas arestas.
* Expandir para roteirização multi-veículo com restrição de capacidade, tempo de preparo e prioridade de pedidos.

## 6. Como Executar o Projeto
1. Instale as dependências listadas em `requirements.txt`:
   ```bash
   pip install -r requirements.txt