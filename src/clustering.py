import numpy as np
import pandas as pd


def carregar_entregas(caminho_csv: str = "data/nos_entregas.csv") -> pd.DataFrame:
    return pd.read_csv(caminho_csv)


def kmeans_entregas(
    df_entregas: pd.DataFrame,
    k: int = 3,
    max_iter: int = 100,
    seed: int = 42,
) -> tuple[pd.DataFrame, np.ndarray]:
    """Agrupa os pontos de entrega (tipo == 'entrega') em K zonas usando K-Means."""
    rng = np.random.default_rng(seed)
    df = df_entregas.copy()

    mask_entrega = df["tipo"] == "entrega"
    coords = df.loc[mask_entrega, ["x", "y"]].to_numpy(dtype=float)

    k_efetivo = min(k, len(coords))
    indices_iniciais = rng.choice(len(coords), size=k_efetivo, replace=False)
    centroides = coords[indices_iniciais].copy()

    labels = np.zeros(len(coords), dtype=int)

    for _ in range(max_iter):
        distancias = np.linalg.norm(coords[:, None, :] - centroides[None, :, :], axis=2)
        novos_labels = np.argmin(distancias, axis=1)

        if np.array_equal(novos_labels, labels):
            break
        labels = novos_labels

        for cluster_id in range(k_efetivo):
            pontos_cluster = coords[labels == cluster_id]
            if len(pontos_cluster) > 0:
                centroides[cluster_id] = pontos_cluster.mean(axis=0)

    df["zona"] = -1
    df.loc[mask_entrega, "zona"] = labels + 1
    return df, centroides


def resumir_zonas(df_com_zonas: pd.DataFrame) -> pd.DataFrame:
    entregas = df_com_zonas[df_com_zonas["tipo"] == "entrega"]
    return (
        entregas.groupby("zona", as_index=False)
        .agg(
            qtd_pontos=("id", "count"),
            total_pedidos=("demanda_pedidos", "sum"),
            bairros=("nome", lambda s: ", ".join(s)),
        )
        .sort_values("zona")
    )


if __name__ == "__main__":
    df_nos = carregar_entregas()
    df_zonas, centroides = kmeans_entregas(df_nos, k=3)
    print("\n--- Pontos de entrega por zona (K-Means) ---")
    print(df_zonas[["id", "nome", "x", "y", "demanda_pedidos", "zona"]].to_string(index=False))
    print("\n--- Resumo por zona ---")
    print(resumir_zonas(df_zonas).to_string(index=False))