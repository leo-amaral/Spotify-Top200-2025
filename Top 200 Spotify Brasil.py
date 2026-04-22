# -*- coding: utf-8 -*-
"""
Created on Mon Apr 20 21:17:58 2026

@author: leo_a
"""

# Análise do Top 200 do Spotify Brasil do ano de 2025

from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

# Configurações
Pasta_Dados = Path(r"C:\Users\leo_a\Downloads\Spotify 2025\Top 200")
Padrao_Arquivos = "regional-br-weekly-*.csv"

# Funções
def extrair_data(nome_arquivo: str) -> pd.Timestamp:
    data_str = nome_arquivo.replace("regional-br-weekly-", "").replace(".csv", "")
    return pd.to_datetime(data_str, format="%Y-%m-%d")

def carregar_e_unificar_arquivos(pasta: Path, padrao: str) -> pd.DataFrame:
    arquivos = sorted(pasta.glob(padrao))
    dfs = []
    
    for arquivo in arquivos:
        df_musicas = pd.read_csv(arquivo)
        df_musicas["week_date"] = extrair_data(arquivo.name)
        df_musicas["source_file"] = arquivo.name
        dfs.append(df_musicas)
        
    df_final_musicas = pd.concat(dfs, ignore_index=True)
    df_final_musicas["rank"] = pd.to_numeric(df_final_musicas["rank"], errors="coerce")
    df_final_musicas["streams"] = pd.to_numeric(df_final_musicas["streams"], errors="coerce")
    df_final_musicas["track_name"] = df_final_musicas["track_name"].astype(str).str.strip()
    df_final_musicas["artist_names"] = df_final_musicas["artist_names"].astype(str).str.strip()
    df_final_musicas["musica_artista"] = (df_final_musicas["track_name"] + " - " + df_final_musicas["artist_names"])
    return df_final_musicas

def separar_artistas(df: pd.DataFrame) -> pd.DataFrame:
    df_artistas = df.copy()
    df_artistas["artist_names"] = df_artistas["artist_names"].str.split(",")
    df_artistas = df_artistas.explode("artist_names")
    df_artistas["artist_names"] = df_artistas["artist_names"].astype(str).str.strip()
    return df_artistas

def analisar_top_musicas(df_musicas: pd.DataFrame, limite_rank: int) -> pd.DataFrame:
    df_filtrado = df_musicas[df_musicas["rank"] <= limite_rank].copy()
    resultado = (
        df_filtrado.groupby(
            ["musica_artista", "track_name", "artist_names"], as_index=False)
        .agg(
            semanas_no_top=("week_date", "nunique"),
            melhor_posicao=("rank", "min"),
            total_streams=("streams", "sum"),
            )
        .sort_values(["semanas_no_top", "melhor_posicao"], ascending=[False, True])
        .reset_index(drop=True)
        )
    resultado["percentual_de_presenca"] = resultado["semanas_no_top"] / df_musicas["week_date"].nunique()
    return resultado

def analisar_top_artistas(df_artistas: pd.DataFrame, limite_rank: int) -> pd.DataFrame:
    df_filtrado = df_artistas[df_artistas["rank"] <= limite_rank].copy()
    resultado = (
        df_filtrado.groupby(
            "artist_names", as_index = False)
            .agg(
                semanas_no_top=("week_date", "nunique"),
                total_de_aparicoes=("rank", "count"),
                melhor_posicao=("rank", "min"),
                )
            .sort_values(["semanas_no_top", "total_de_aparicoes"], ascending=[False, False])
            .reset_index(drop=True)
            )
    resultado["percentual_de_presenca"] = resultado["semanas_no_top"] / df_artistas["week_date"].nunique()
    return resultado

def grafico_musicas(df_resultado: pd.DataFrame, limite_rank: int, top_n: int = 50) -> None:
    dados = df_resultado.head(top_n).iloc[::-1]
    plt.figure(figsize=(16, 8))
    plt.barh(dados["track_name"], dados["semanas_no_top"])
    plt.xlabel("Quantidade de semanas")
    plt.ylabel("Músicas")
    plt.title(f"Quantidade de semanas no Top {limite_rank} por música")
    
    for i, (semana, percentual) in enumerate(zip(dados["semanas_no_top"], dados["percentual_de_presenca"])):
        label = f"{semana} ({percentual:.0%})"
        plt.text(semana + 0.5, i, label, va="center")
    
    plt.tight_layout()
    plt.show()
    
def grafico_artistas(df_resultado: pd.DataFrame, limite_rank: int, top_n: int = 50) -> None:
    dados = df_resultado.head(top_n).iloc[::-1]
    plt.figure(figsize=(16, 8))
    plt.barh(dados["artist_names"], dados["semanas_no_top"])
    plt.xlabel("Quantidade de semanas")
    plt.ylabel("Artistas")
    plt.title(f"Semanas com participação no Top {limite_rank} por artista")
    
    for i, (semana, percentual) in enumerate(zip(dados["semanas_no_top"], dados["percentual_de_presenca"])):
        label = f"{semana} ({percentual:.0%})"
        plt.text(semana + 0.5, i, label, va="center")
        
    plt.tight_layout()
    plt.show()
    
# Carregar dados
df_musicas = carregar_e_unificar_arquivos(Pasta_Dados, Padrao_Arquivos)
df_artistas = separar_artistas(df_musicas)

# Definição do limite do top do usuário e definição de quantas músicas e artistas devem aparecer no gráfico
print("Escolha um valor de 1 a 200 para analisar o Top do Spotify Brasil de 2025")
n = int(input())

if n < 1 or n > 200:
    raise ValueError("O valor deve estar entre 1 e 200")

print("Escolha quantas músicas e artistas deseja que apareçam no gráfico")
x = int(input())

if x < 1:
    raise ValueError("A quantidade deve ser maior que zero")

# Análise do top n definido pelo usuário
resultado_musicas = analisar_top_musicas(df_musicas, n)
resultado_artistas = analisar_top_artistas(df_artistas, n)

print("Top Músicas:")
print(resultado_musicas.head(x))
print("Top Artistas:")
print(resultado_artistas.head(x))

# Gráficos
grafico_musicas(resultado_musicas, n, top_n=x)
grafico_artistas(resultado_artistas, n, top_n=x)