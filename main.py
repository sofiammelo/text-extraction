from PyPDF2 import PdfReader
from PyPDF2.errors import PdfReadError
import re

pdf_recebido = "lorem-ipsum.pdf" #Guarda o pdf em uma varíavel

#Função que valida o pdf. Verifica se ta corrompido, ilegível ou de qualquer forma que impossibilita a leitura
def validar_pdf(pdf_recebido):
    try:
        leitor = PdfReader(pdf_recebido)

        numero_paginas = len(leitor.pages)
        if numero_paginas == 0:
            print("Erro: o PDF está vazio ou não possui páginas.")
            return False

    except FileNotFoundError:
        print("Erro: o arquivo PDF não foi encontrado.")
        return False

    except PdfReadError:
        print("Erro: o arquivo não é um PDF válido ou está corrompido.")
        return False

    except Exception as erro:
        print(f"Erro inesperado: {erro}")
        return False

    return True

#Função que extrai o texto do pdf. Aqui descobrimos se está vazio, se é um pdf escaneável e etc
def extrair_texto(pdf_valido):
    try:
        leitor = PdfReader(pdf_valido)
        texto_completo = ""

        for pagina in leitor.pages: #Pra cada pagina do pdf eu pego o texto dessa página, extraio e salvo em texto_pagina
            texto_pagina = pagina.extract_text()

            if texto_pagina: #Se tiver algo dentro vai ser somado no texto completo
                texto_completo += texto_pagina

        if not texto_completo.strip(): #Se depois de tirar os espaços(começo e fim) do texto completo não sobrar texto nenhum dá erro
            print("Erro: não foi possível extrair texto do PDF.")
            return None

        return texto_completo

    except Exception as erro:
        print(f"Erro ao extrair texto do PDF: {erro}")
        return None

#Função que limpa o texto
def limpar_texto(texto_extraido):
    texto = texto_extraido.replace("\t", " ") #troca tb por um espaço
    texto = re.sub(r"[ ]{2,}", " ", texto) #transforma 2/+ espaços seguidos em um só
    texto = re.sub(r"\n{3,}", "\n\n", texto) #transforma 3/+ quebras de linha em 2(preserva a indicação de parágrafos)
    texto_limpo = texto.strip() #remove espaçoes e quebras de linha(começo e fim)
    
    return texto_limpo

#Função que divide o texto já limpo em partes
def dividir_chunks(texto_limpo, max_palavras = 300):
    frases = re.split(r'(?<=[.!?])\s+', texto_limpo)
    chunks = []
    chunk_atual = ""
    chunk_atual_palavras = 0

    for frase in frases:
        palavras_frase = len(frase.split()) #Conta quantas palavras tem na frase atual.

        if chunk_atual_palavras + palavras_frase <= max_palavras:
            if chunk_atual:
                chunk_atual += " " + frase
            else:
                chunk_atual = frase
            
            chunk_atual_palavras += palavras_frase

        else:
            if chunk_atual: #Se nao cabe mais pega o chunck atual e guarda no chunks geral(no final)
                chunks.append(chunk_atual)

            chunk_atual = frase #começa um novo chunk com a frase que não coube
            chunk_atual_palavras = palavras_frase

    if chunk_atual:
        chunks.append(chunk_atual)

    return chunks

#Caso seja possível fazer a leitura prosseguimos para extração e assim por diante
if validar_pdf(pdf_recebido):
    texto_extraido = extrair_texto(pdf_recebido)

    if texto_extraido is not None:
        texto_limpo = limpar_texto(texto_extraido)
        chunks = dividir_chunks(texto_limpo)

#Imprimi os chunks(mostra cada chunk pra diferenciar)
for i, chunk in enumerate(chunks, start = 1):
    print(f"Chunk {i}:")
    print(chunk)
    print()