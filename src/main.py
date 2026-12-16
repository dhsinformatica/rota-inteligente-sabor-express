import os
import matplotlib.pyplot as plt
import pandas as pd
from clustering import carregar_entregas, kmeans_entregas, resumir_zonas
from grafo_busca import GrafoCidade


def planejar_rota_zona(grafo: GrafoCidade, pontos_zona: list[str], algoritmo: str = "A*") -> dict:
    """Ordena as visitas dentro de uma zona (vizinho mais próximo via busca no grafo) e retorna à base N0."""
    atual = "N0"
    restantes = list(pontos_zona)
    rota_completa = ["N0"]
    distancia_total = 0.0
    tempo_total = 0.0
    nos_explorados_total = 0

    def buscar(u: str, v: str) -> dict:
        if algoritmo == "BFS":
            return grafo.bfs(u, v)
        if algoritmo == "DFS":
            return grafo.dfs(u, v)
        return grafo.a_estrela(u, v, criterio="tempo_pico_min")

    while restantes:
        melhor_res = None
        melhor_destino = None
        for candidato in restantes:
            res = buscar(atual, candidato)
            if melhor_res is None or res["tempo_min"] < melhor_res["tempo_min"]:
                melhor_res = res
                melhor_destino = candidato

        rota_completa.extend(melhor_res["caminho"][1:])
        distancia_total += melhor_res["distancia_km"]
        tempo_total += melhor_res["tempo_min"]
        nos_explorados_total += melhor_res["explorados"]
        atual = melhor_destino
        restantes.remove(melhor_destino)

    # Retorno à Base Sabor Express (N0)
    retorno = buscar(atual, "N0")
    rota_completa.extend(retorno["caminho"][1:])
    distancia_total += retorno["distancia_km"]
    tempo_total += retorno["tempo_min"]
    nos_explorados_total += retorno["explorados"]

    return {
        "algoritmo": algoritmo,
        "rota": rota_completa,
        "distancia_km": round(distancia_total, 2),
        "tempo_min": round(tempo_total, 2),
        "nos_explorados": nos_explorados_total,
    }


def gerar_mapa_visual(
    df_zonas: pd.DataFrame,
    centroides,
    grafo: GrafoCidade,
    rotas_a_estrela: dict[int, list[str]],
    caminho_saida: str = "outputs/mapa_rotas_sabor_express.png",
):
    fig, ax = plt.subplots(figsize=(10, 7))
    paleta = ["#1f77b4", "#2ca02c", "#ff7f0e", "#9467bd", "#8c564b"]

    zonas_ativas = sorted(rotas_a_estrela.keys())
    cores_por_zona = {
        zona_id: paleta[idx % len(paleta)]
        for idx, zona_id in enumerate(zonas_ativas)
    }

    # 1. Desenhar todas as ruas (arestas do grafo)
    for _, row in grafo.df_arestas.iterrows():
        x1, y1 = grafo.coordenadas[row["origem"]]
        x2, y2 = grafo.coordenadas[row["destino"]]
        ax.plot([x1, x2], [y1, y2], color="#cccccc", linestyle="--", linewidth=1.1, zorder=1)

    # 2. Desenhar as rotas otimizadas (A*) por zona, cada uma com sua cor e rótulo único
    for zona_id in zonas_ativas:
        caminho = rotas_a_estrela[zona_id]
        cor = cores_por_zona[zona_id]
        xs = [grafo.coordenadas[no][0] for no in caminho]
        ys = [grafo.coordenadas[no][1] for no in caminho]
        ax.plot(
            xs,
            ys,
            color=cor,
            linewidth=2.5,
            alpha=0.88,
            label=f"Rota A* - Zona {zona_id}",
            zorder=2,
        )

    # 3. Plotar pontos de entrega por zona usando a mesma cor da rota daquela zona
    entregas = df_zonas[df_zonas["tipo"] == "entrega"]
    for zona_id, grupo in entregas.groupby("zona"):
        cor = cores_por_zona.get(zona_id, "#555555")
        ax.scatter(
            grupo["x"],
            grupo["y"],
            color=cor,
            s=110,
            edgecolors="black",
            label=f"Pontos - Zona {zona_id}",
            zorder=3,
        )

    # 4. Plotar centroides do K-Means
    ax.scatter(
        centroides[:, 0],
        centroides[:, 1],
        color="purple",
        marker="X",
        s=150,
        label="Centroides (K-Means)",
        zorder=4,
    )

    # 5. Plotar Base Sabor Express (N0)
    base = df_zonas[df_zonas["tipo"] == "base"].iloc[0]
    ax.scatter(
        base["x"],
        base["y"],
        color="red",
        marker="s",
        s=180,
        edgecolors="black",
        label="Base Sabor Express (N0)",
        zorder=5,
    )

    # Rótulos dos nós
    for _, row in df_zonas.iterrows():
        ax.annotate(
            f"{row['id']} ({row['nome'].split('(')[0].strip()})",
            (row["x"], row["y"]),
            textcoords="offset points",
            xytext=(6, 6),
            fontsize=8,
            fontweight="bold",
        )

    ax.set_title(
        "Sabor Express — Agrupamento por Zonas (K-Means) e Rotas Otimizadas (A*)",
        fontsize=12,
        fontweight="bold",
    )
    ax.set_xlabel("Coordenada X (km)")
    ax.set_ylabel("Coordenada Y (km)")
    ax.grid(True, linestyle=":", alpha=0.5)
    ax.legend(loc="lower left", fontsize=8)
    plt.tight_layout()
    plt.savefig(caminho_saida, dpi=150)
    plt.close(fig)


def main():
    os.makedirs("outputs", exist_ok=True)
    df_nos = carregar_entregas()
    df_zonas, centroides = kmeans_entregas(df_nos, k=3)
    grafo = GrafoCidade()

    print("=" * 68)
    print("SISTEMA ROTA INTELIGENTE — SABOR EXPRESS (K-MEANS + BUSCA EM GRAFOS)")
    print("=" * 68)

    print("\n1. AGRUPAMENTO DE ZONAS DE ENTREGA (K-MEANS):")
    print(resumir_zonas(df_zonas).to_string(index=False))

    print("\n2. ROTEIRIZAÇÃO POR ZONA E COMPARAÇÃO DE ALGORITMOS:")
    registros_comparacao = []
    rotas_a_estrela = {}

    for zona_id in sorted(df_zonas[df_zonas["tipo"] == "entrega"]["zona"].unique()):
        pontos_zona = df_zonas[(df_zonas["zona"] == zona_id) & (df_zonas["tipo"] == "entrega")]["id"].tolist()
        print(f"\n--- Zona {zona_id} | Pontos a atender: {', '.join(pontos_zona)} ---")

        for alg in ["BFS", "DFS", "A*"]:
            resultado = planejar_rota_zona(grafo, pontos_zona, algoritmo=alg)
            rota_fmt = " -> ".join(resultado["rota"])
            print(
                f"  [{alg:<3}] Tempo Pico: {resultado['tempo_min']:>5} min | "
                f"Distância: {resultado['distancia_km']:>5} km | "
                f"Nós explorados: {resultado['nos_explorados']:>2} | Rota: {rota_fmt}"
            )
            registros_comparacao.append({
                "zona": zona_id,
                "algoritmo": alg,
                "distancia_km": resultado["distancia_km"],
                "tempo_pico_min": resultado["tempo_min"],
                "nos_explorados": resultado["nos_explorados"],
                "rota": rota_fmt,
            })
            if alg == "A*":
                rotas_a_estrela[zona_id] = resultado["rota"]

    df_comp = pd.DataFrame(registros_comparacao)
    df_comp.to_csv("outputs/comparacao_algoritmos.csv", index=False)

    print("\n3. RESUMO GERAL ACUMULADO (TODAS AS 3 ZONAS):")
    resumo_geral = df_comp.groupby("algoritmo", as_index=False)[["distancia_km", "tempo_pico_min", "nos_explorados"]].sum()
    print(resumo_geral.to_string(index=False))

    caminho_mapa = "outputs/mapa_rotas_sabor_express.png"
    gerar_mapa_visual(df_zonas, centroides, grafo, rotas_a_estrela, caminho_mapa)
    print(f"\nArquivos gerados com sucesso em 'outputs/':")
    print(" - outputs/comparacao_algoritmos.csv")
    print(f" - {caminho_mapa}")


if __name__ == "__main__":
    main()