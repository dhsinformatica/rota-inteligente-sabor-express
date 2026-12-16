import heapq
import math
from collections import deque
import pandas as pd


class GrafoCidade:
    def __init__(self, caminho_nos: str = "data/nos_entregas.csv", caminho_arestas: str = "data/arestas_ruas.csv"):
        self.df_nos = pd.read_csv(caminho_nos)
        self.df_arestas = pd.read_csv(caminho_arestas)
        self.coordenadas = {
            row["id"]: (float(row["x"]), float(row["y"]))
            for _, row in self.df_nos.iterrows()
        }
        self.nomes = {
            row["id"]: row["nome"]
            for _, row in self.df_nos.iterrows()
        }
        self.adjacencias: dict[str, list[dict]] = {no_id: [] for no_id in self.coordenadas}
        self._construir_grafo()

    def _construir_grafo(self):
        for _, row in self.df_arestas.iterrows():
            u, v = row["origem"], row["destino"]
            dist = float(row["distancia_km"])
            tempo = float(row["tempo_pico_min"])
            rua = row["rua"]
            # Grafo não direcionado (ruas de mão dupla)
            self.adjacencias[u].append({"destino": v, "distancia_km": dist, "tempo_pico_min": tempo, "rua": rua})
            self.adjacencias[v].append({"destino": u, "distancia_km": dist, "tempo_pico_min": tempo, "rua": rua})

    def calcular_custo_caminho(self, caminho: list[str]) -> tuple[float, float]:
        if not caminho or len(caminho) < 2:
            return 0.0, 0.0
        dist_total = 0.0
        tempo_total = 0.0
        for i in range(len(caminho) - 1):
            u, v = caminho[i], caminho[i + 1]
            for aresta in self.adjacencias[u]:
                if aresta["destino"] == v:
                    dist_total += aresta["distancia_km"]
                    tempo_total += aresta["tempo_pico_min"]
                    break
        return round(dist_total, 2), round(tempo_total, 2)

    def heuristica(self, no_atual: str, no_destino: str) -> float:
        """Distância euclidiana estimada em minutos (admissível para o A*)."""
        x1, y1 = self.coordenadas[no_atual]
        x2, y2 = self.coordenadas[no_destino]
        dist_euclidiana = math.hypot(x2 - x1, y2 - y1)
        # Fator conservador (~3.5 min/unidade) para nunca superestimar o tempo real
        return dist_euclidiana * 3.5

    def bfs(self, inicio: str, objetivo: str) -> dict:
        """Busca em Largura (não informada)."""
        fila = deque([[inicio]])
        visitados = {inicio}
        nos_explorados = 0

        while fila:
            caminho = fila.popleft()
            no = caminho[-1]
            nos_explorados += 1

            if no == objetivo:
                dist, tempo = self.calcular_custo_caminho(caminho)
                return {"algoritmo": "BFS", "caminho": caminho, "distancia_km": dist, "tempo_min": tempo, "explorados": nos_explorados}

            for vizinho in self.adjacencias[no]:
                prox = vizinho["destino"]
                if prox not in visitados:
                    visitados.add(prox)
                    fila.append(caminho + [prox])

        return {"algoritmo": "BFS", "caminho": [], "distancia_km": 0, "tempo_min": 0, "explorados": nos_explorados}

    def dfs(self, inicio: str, objetivo: str) -> dict:
        """Busca em Profundidade (não informada)."""
        pilha = [[inicio]]
        visitados = set()
        nos_explorados = 0

        while pilha:
            caminho = pilha.pop()
            no = caminho[-1]

            if no in visitados:
                continue
            visitados.add(no)
            nos_explorados += 1

            if no == objetivo:
                dist, tempo = self.calcular_custo_caminho(caminho)
                return {"algoritmo": "DFS", "caminho": caminho, "distancia_km": dist, "tempo_min": tempo, "explorados": nos_explorados}

            for vizinho in reversed(self.adjacencias[no]):
                prox = vizinho["destino"]
                if prox not in visitados:
                    pilha.append(caminho + [prox])

        return {"algoritmo": "DFS", "caminho": [], "distancia_km": 0, "tempo_min": 0, "explorados": nos_explorados}

    def a_estrela(self, inicio: str, objetivo: str, criterio: str = "tempo_pico_min") -> dict:
        """Busca Heurística A* (informada) otimizando tempo no pico ou distância."""
        fila_prioridade = [(self.heuristica(inicio, objetivo), 0.0, [inicio])]
        melhor_custo = {inicio: 0.0}
        nos_explorados = 0

        while fila_prioridade:
            _, custo_g, caminho = heapq.heappop(fila_prioridade)
            no = caminho[-1]
            nos_explorados += 1

            if no == objetivo:
                dist, tempo = self.calcular_custo_caminho(caminho)
                return {"algoritmo": "A*", "caminho": caminho, "distancia_km": dist, "tempo_min": tempo, "explorados": nos_explorados}

            for vizinho in self.adjacencias[no]:
                prox = vizinho["destino"]
                novo_g = custo_g + vizinho[criterio]
                if prox not in melhor_custo or novo_g < melhor_custo[prox]:
                    melhor_custo[prox] = novo_g
                    f = novo_g + self.heuristica(prox, objetivo)
                    heapq.heappush(fila_prioridade, (f, novo_g, caminho + [prox]))

        return {"algoritmo": "A*", "caminho": [], "distancia_km": 0, "tempo_min": 0, "explorados": nos_explorados}


if __name__ == "__main__":
    grafo = GrafoCidade()
    origem, destino = "N0", "N7"  # Base Sabor Express -> Alto da Colina
    print(f"\n--- Comparação de Busca: {origem} ({grafo.nomes[origem]}) -> {destino} ({grafo.nomes[destino]}) ---")
    for res in [grafo.bfs(origem, destino), grafo.dfs(origem, destino), grafo.a_estrela(origem, destino)]:
        rota_str = " -> ".join(res["caminho"])
        print(
            f"{res['algoritmo']:<4} | Rota: {rota_str:<22} | "
            f"Distância: {res['distancia_km']:>4} km | Tempo Pico: {res['tempo_min']:>4} min | "
            f"Nós explorados: {res['explorados']}"
        )