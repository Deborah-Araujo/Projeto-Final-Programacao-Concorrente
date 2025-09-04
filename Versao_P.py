# Versao_P.py
# Versão paralelizada, com a utilização de threads.

# Observações interessantes/importantes:
# - Muito importante observar se o nome das pastas estão iguais aos do dicionário 'metas_aplicaveis'.
# - Otimizar o método de execução sequencial para que seja eficiente é totalmente crucial, muito mais que apenas aplicar a paralelização.
# - É importante usar estruturas que evitem cópias desnecessárias (como pd.concat dentro do loop).
# - Printar coisas como listas ou os próprios dataframes também custa bastante. Não considerar o tempo de execução se estiver printando algo grande.
# - Importante evitar chamadas repetidas ao disco, como ler o mesmo arquivo mais de uma vez.
# - Aplicar as metas na mesma medida em que lê os arquivos será melhor que ler todos para depois aplicar as metas (dica do professor).

import os
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import threading as th
from pathlib import Path
from time import time

resumo_metas = {}
dataframes = []
lock = th.Lock()

def ver_denom(denominador): return denominador if denominador > 0 else np.nan

# ------------------- Generalização de metas parametrizadas -------------------
def meta_geral(df_t, multiplicador, sufixo_col):
    julgadom = 'julgm' + sufixo_col
    dism = 'distm' + sufixo_col
    susm = 'suspm' + sufixo_col

    for col in [julgadom, dism, susm]:
        if col not in df_t.columns:
            return 'NA'

    numerador = df_t[julgadom].fillna(0).sum()
    denominador = df_t[dism].fillna(0).sum() - df_t[susm].fillna(0).sum()

    if denominador <= 0:
        return "NA"

    return ((numerador / denominador) * multiplicador).round(2)


def meta_1(cols):
    denominador = cols['casos_novos_2025'].fillna(0).sum() + cols['dessobrestados_2025'].fillna(0).sum() - cols['suspensos_2025'].fillna(0).sum()
    if denominador <= 0: return "NA"

    return (cols['julgados_2025'].fillna(0).sum() / denominador) * 100

# ------------------- Dicionário de metas por órgão -------------------
metas_aplicaveis = {
    'TST': {
        'meta_1': meta_1,
        'meta_2A': lambda cols: meta_geral(cols, 1000 / 9.5, '2_a'),
        'meta_2B': lambda cols: meta_geral(cols, 1000 / 9.9, '2_b'), 
        'meta_2ANT': lambda cols: meta_geral(cols, 100, '2_ant') 
    },
    'STJ': {
        'meta_1': meta_1,
        'meta_2ANT': lambda cols: meta_geral(cols, 100, '2_ant'),
        'meta_4A': lambda cols: meta_geral(cols, 1000 / 9, '4_a'),
        'meta_4B': lambda cols: meta_geral(cols, 100, '4_b'),
        'meta_6': lambda cols: meta_geral(cols, 1000 / 7.5, '6'),
        'meta_7A': lambda cols: meta_geral(cols, 1000 / 7.5, '7_a'),
        'meta_7B': lambda cols: meta_geral(cols, 1000 / 7.5, '7_b'),
        'meta_8': lambda cols: meta_geral(cols, 1000 / 10, '8'),
        'meta_10': lambda cols: meta_geral(cols, 1000 / 10, '10')
    },
    'STM': {
        'meta_1': meta_1,
        'meta_2A': lambda cols: meta_geral(cols, 1000 / 9.5, '2_a'),
        'meta_2B': lambda cols: meta_geral(cols, 1000 / 9.9, '2_b'),
        'meta_2ANT': lambda cols: meta_geral(cols, 100, '2_ant'),
        'meta_4A': lambda cols: meta_geral(cols, 1000 / 9.5, '4_a'),
        'meta_4B': lambda cols: meta_geral(cols, 1000 / 9.9, '4_b')
    },
    'Justiça do Trabalho': {
        'meta_1': meta_1,
        'meta_2A': lambda cols: meta_geral(cols, 1000 / 9.4, '2_a'),
        'meta_2ANT': lambda cols: meta_geral(cols, 100, '2_ant')
    },
    'Justiça Estadual': {
        'meta_1': meta_1,
        'meta_2A': lambda cols: meta_geral(cols, 1000 / 8, '2_a'),
        'meta_2B': lambda cols: meta_geral(cols, 1000 / 9, '2_b'),
        'meta_2C': lambda cols: meta_geral(cols, 1000 / 9.5, '2_c'),
        'meta_2ANT': lambda cols: meta_geral(cols, 100, '2_ant'),
        'meta_4A': lambda cols: meta_geral(cols, 1000 / 6.5, '4_a'),
        'meta_4B': lambda cols: meta_geral(cols, 100, '4_b'),
        'meta_6': lambda cols: meta_geral(cols, 100, '6'),
        'meta_7A': lambda cols: meta_geral(cols, 200, '7_a'),
        'meta_7B': lambda cols: meta_geral(cols, 200, '7_b'),
        'meta_8A': lambda cols: meta_geral(cols, 1000 / 7.5, '8_a'),
        'meta_8B': lambda cols: meta_geral(cols, 1000 / 9, '8_b'),
        'meta_10A': lambda cols: meta_geral(cols, 1000 / 9, '10_a'),
        'meta_10B': lambda cols: meta_geral(cols, 100, '10_b')
    },
    'Justiça Federal': {
        'meta_1': meta_1,
        'meta_2A': lambda cols: meta_geral(cols, 1000 / 8.5, '2_a'),
        'meta_2B': lambda cols: meta_geral(cols, 100, '2_b'),
        'meta_2ANT': lambda cols: meta_geral(cols, 100, '2_ant'),
        'meta_4A': lambda cols: meta_geral(cols, 1000 / 7, '4_a'),
        'meta_4B': lambda cols: meta_geral(cols, 100, '4_b'),
        'meta_6': lambda cols: meta_geral(cols, 1000 / 3.5, '6'),
        'meta_7A': lambda cols: meta_geral(cols, 1000 / 3.5, '7_a'),
        'meta_7B': lambda cols: meta_geral(cols, 1000 / 3.5, '7_b'),
        'meta_8A': lambda cols: meta_geral(cols, 1000 / 7.5, '8_a'),
        'meta_8B': lambda cols: meta_geral(cols, 1000 / 9, '8_b'),
        'meta_10A': lambda cols: meta_geral(cols, 100, '10_a')
    },
    'Justiça Militar Estadual': {
        'meta_1': meta_1,
        'meta_2A': lambda cols: meta_geral(cols, 1000 / 9, '2_a'),
        'meta_2B': lambda cols: meta_geral(cols, 1000 / 9.5, '2_b'),
        'meta_2ANT': lambda cols: meta_geral(cols, 100, '2_ant'),
        'meta_4A': lambda cols: meta_geral(cols, 1000 / 9.5, '4_a'),
        'meta_4B': lambda cols: meta_geral(cols, 1000 / 9.9, '4_b')
    },
    'Tribunal Superior Eleitoral': {
        'meta_1': meta_1,
        'meta_2A': lambda cols: meta_geral(cols, 1000 / 7, '2_a'),
        'meta_2B': lambda cols: meta_geral(cols, 1000 / 9.9, '2_b'),
        'meta_2ANT': lambda cols: meta_geral(cols, 100, '2_ant'),
        'meta_4A': lambda cols: meta_geral(cols, 1000 / 9, '4_a'),
        'meta_4B': lambda cols: meta_geral(cols, 1000 / 5, '4_b')
    }
}

# ------------------- Aplicador -------------------
def aplicar_metas(nome, df_orgao):
    resultados = []

    # Agrupar por tribunal
    tribunais = df_orgao['sigla_tribunal'].dropna().unique()

    metas_do_orgao = metas_aplicaveis[nome]          # dict de {meta: função}
    for tribunal in tribunais:
        df_t = df_orgao[df_orgao['sigla_tribunal'] == tribunal]

        res = {meta: func(df_t) for meta, func in metas_do_orgao.items()}
        res["tribunal"] = tribunal
        resultados.append(res)

        with lock:
            resumo_metas[nome] = resultados # Adiciona o resultado das metas do orgão ao resumo de metas
# ------------------- Thread -------------------
def processar_orgao(orgao: str, base_path: Path):
    arquivos = list((base_path / orgao).glob("*.csv"))
    if not arquivos:
        return
    
    frames = [pd.read_csv(arq) for arq in arquivos] # -> Usa um list comprehension para criar uma lista com os arquivos lidos.
    df = pd.concat(frames, ignore_index=True) # -> Então concatena uma única vez, criando um dicionario onde: a chave é o nome do orgão referente, e o valor é o dataframe.

    aplicar_metas(orgao, df)

    dataframes.append(df)


# ------------------- Execução -------------------
def gerar_resumo_metas():
    todos_df = []

    for orgao, lista_resultados in resumo_metas.items():
        df = pd.DataFrame(lista_resultados)
        df['orgao'] = orgao

        todos_df.append(df.round(2))

    # concatena tudo em um único dataframe
    df_final = pd.concat(todos_df, ignore_index=True)

    # reordena as colunas para colocar tribunal e orgao no início
    colunas = ['tribunal', 'orgao'] + [col for col in df_final.columns if col not in ['tribunal', 'orgao']]
    df_final = df_final[colunas]

    # salva o CSV
    df_final.to_csv("ResumoMetas.csv", index=False, encoding='utf-8', na_rep="NA")

    return df_final

def gerar_consolidado(caminho_csv='Consolidado.csv'):
    if os.path.exists(caminho_csv): # -> Por seguranca
        os.remove(caminho_csv)

    primeira_vez = not os.path.exists(caminho_csv)

    for df in dataframes:
        df.to_csv(
            caminho_csv,
            mode='a',                   # append no arquivo
            header=primeira_vez,        # escreve cabeçalho só na 1ª vez
            index=False,
            encoding='utf-8'
        )
        primeira_vez = False  # depois da 1ª escrita, desativa o cabeçalho

def processar_todos_os_orgaos():
    base_path = Path(__file__).resolve().parent

    threads = []

    for orgao in metas_aplicaveis.keys():
        thread = th.Thread(target=processar_orgao, args=(orgao, base_path))
        threads.append(thread)
        thread.start()

    for t in threads:
        t.join()

def plotar_grafico_meta1(df):
    if 'meta_1' not in df.columns or 'tribunal' not in df.columns:
        print("Colunas esperadas não estão presentes.")
        print("Colunas disponíveis:", df.columns.tolist())
        return

    df_filtrado = df[df['meta_1'].apply(lambda x: isinstance(x, (int, float)))]
    df_filtrado = df_filtrado.sort_values(by='meta_1', ascending=False)

    plt.figure(figsize=(16, 6))
    plt.bar(df_filtrado['tribunal'], df_filtrado['meta_1'], color='skyblue')
    plt.axhline(100, color='red', linestyle='--', label='Meta (100%)')
    plt.xticks(rotation=45, ha='right', fontsize=6)
    plt.xlabel('Tribunal')
    plt.ylabel('Cumprimento da Meta 1 (%)')
    plt.title('Desempenho por Tribunal - Meta 1')
    plt.legend()
    plt.tight_layout()
    plt.savefig('resultadosMeta1.png')

if __name__ == '__main__':
    t0 = time()
    processar_todos_os_orgaos()
    df_resumo = gerar_resumo_metas()
    plotar_grafico_meta1(df_resumo)

    gerar_consolidado() # -> 
    t1 = time()

    print(f"Tempo: {t1 - t0:.4f}s") 
    # -> Em um PC com 16GB de RAM e 8 núcleos/16 threads o tempo médio, gerando todos os arquivos (resumoMetas e Consolidado), foi de mais ou menos 2 minutos (111s).