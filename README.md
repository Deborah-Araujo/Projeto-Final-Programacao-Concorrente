# Projeto Final - Processando CSVs 💾

**Disciplina:** Programação Concorrente e Distribuída  
**Avaliação:** Semestral  
**Orientador:** Marcelo Eustáquio Soares De Lima Junior

## Introdução 📊

Este projeto tem como objetivo desenvolver, em Python🐍, um sistema capaz de processar e comparar dados estatísticos dos tribunais brasileiros, utilizando abordagens **sequenciais e paralelas**
O trabalho visa avaliar o desempenho das versões paralela e não paralela do código e gerar resultados consolidados em arquivos `.csv` e gráficos

## Tecnologias utilizadas 💡
- **Python 3**🐍– linguagem de programação principal  
- **Pandas**🐼– manipulação e análise de dados em CSV  
- **NumPy**🔢– operações numéricas e matrizes  
- **Matplotlib**📊– criação de gráficos e visualizações  
- **Threads**⚡– paralelização do código para melhoria de desempenho

## Estrutura do Projeto 📂

- `Versao_NP.py` – Código não paralelizado
- `Versao_P.py` – Código paralelizado utilizando **Threads** 
- `ResumoMetas.csv` – Contém o desempenho de cada tribunal  
- `Consolidado.csv` – Concatenação de todos os arquivos de entrada 
- Arquivos de gráficos (`ResultadosMeta1.png`, etc.) gerados ao executar os códigos

## Execução do Programa 🚀

1. Baixe o repositório e faça a descompactação
2. Instale as dependências necessárias:
   ```bash
   pip install pandas numpy matplotlib
   ```
3. Execute os códigos:
   - Versão não paralela
     ```bash
     python Versao_NP.py
     ```
   - Versão paralela
     ```bash
     python Versao_P.py
     ```
4. Após a execução, os seguintes arquivos serão gerados automaticamente:
   - ResumoMetas.csv
   - Consolidado.csv
5. O tempo de execução de cada versão será exibido no terminal.

## Observações 📝

A versão paralelizada utiliza Threads para otimização, mas outras abordagens como Multiprocessing ou ProcessPoolExecutor poderiam gerar melhor desempenho.
O projeto atende aos objetivos propostos, permitindo comparar o desempenho dos tribunais brasileiros de forma eficiente.
