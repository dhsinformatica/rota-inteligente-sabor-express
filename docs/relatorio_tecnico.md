# Relatório Técnico — Rota Inteligente (Sabor Express)

## 1. Contexto Operacional
A **Sabor Express** atua com entregas rápidas e enfrenta picos de demanda no **almoço** e no **jantar**. Nesses horários, o volume de pedidos aumenta ao mesmo tempo em que o trânsito fica mais lento, exigindo setorização geográfica e rotas eficientes a partir da base (`N0`).

## 2. Metodologia de Inteligência Artificial

### 2.1 Agrupamento Espacial com K-Means (`src/clustering.py`)
* **Entrada:** coordenadas `(x, y)` e demandas dos pontos de entrega extraídas de `data/nos_entregas.csv` (excluindo a base `N0`).
* **Processamento:** particiona os pontos em clusters (`K = 3`) agrupando regiões próximas ao mesmo centroide.
* **Saída operacional:** permite distribuir os pedidos por zona geográfica e identificar bairros atendidos, número de entregas e demanda total por região.

### 2.2 Busca em Grafos: BFS, DFS e A* (`src/grafo_busca.py`)
A malha viária (`data/arestas_ruas.csv`) é representada como um grafo onde as arestas possuem distância (`km`) e tempo estimado em horário de pico (`min`).

* **BFS (Busca em Largura):** percorre por camadas/níveis a partir da origem; prioriza menor quantidade de saltos/nós, sem considerar custo de distância ou tempo de pico.
* **DFS (Busca em Profundidade):** aprofunda por um caminho antes de testar alternativas; pode gerar rotas extensas e pouco eficientes em horários de congestionamento.
* **A* (A-Estrela):** busca informada com função de avaliação $f(n) = g(n) + h(n)$, combinando custo acumulado real ($g(n)$) com estimativa heurística até o destino ($h(n)$), alcançando rotas mais eficientes com menor exploração de nós.

## 3. Resultados e Visualização (`src/main.py` e `outputs/`)
Na execução consolidada do pipeline (`python src/main.py`), o sistema gera:

* **`outputs/comparacao_algoritmos.csv`:** compara **A\***, **BFS** e **DFS** nas métricas acumuladas de distância (`km`), tempo em horário de pico (`min`) e nós explorados (`A*` com `35.5 km`, `166.0 min` e `28` nós explorados no resumo acumulado).
* **`outputs/mapa_rotas_sabor_express.png`:** exibe a base `N0`, os pontos agrupados por zona, os centroides do K-Means e as rotas otimizadas via **A\***.

## 4. Conclusão
A combinação de **K-Means** para setorização por zonas com **A\*** para roteirização oferece uma solução clara e prática para reduzir tempo de deslocamento e esforço computacional nos horários de pico da **Sabor Express**.