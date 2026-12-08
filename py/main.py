"""
Atividade Final - AED II - Rede Social
Arquivo principal: carrega os dados e abre o menu, ou roda a API se vier um comando.

modelos.py  -> classes Usuario e Post
dados.py    -> monta as estruturas (hash, grafos, AVL) a partir dos CSVs
comandos.py -> uma função para cada comando
saida_json.py -> monta a saída em JSON (usada pela API com --json)
api.py      -> comandos pela linha de comando (python py/main.py ajuda)
"""
import sys
import aedlib  # biblioteca base do projeto (obrigatória - não remova)
from dados import social_montar_estruturas
from api import social_executar_api
from comandos import (social_buscar_usuario, social_sugerir, social_comunidades, social_posts_entre,
                      social_top_seguidos, social_top_curtidos, social_ranking)


def social_menu(estruturas):
    """[SOCIAL-26] Mostra o menu e roda as opções até escolher 0 para sair"""
    lista_usuarios, tabela, grafo, grafo_nao_dirigido, lista_posts, arvore = estruturas
    total_usuarios = len(lista_usuarios) - 1  # a posição 0 não é usada

    while True:
        print()
        print("1 - Buscar usuário")
        print("2 - Sugerir quem seguir")
        print("3 - Comunidades")
        print("4 - Posts entre duas datas")
        print("5 - Top seguidos")
        print("6 - Top curtidos")
        print("7 - Ranking de engajamento")
        print("0 - Sair")

        # os comandos recebem uma lista tipo ["BUSCAR", "@ana"]
        try:
            opcao = input("Opção: ").strip()
            if opcao == "0":
                break
            elif opcao == "1":
                social_buscar_usuario(tabela, ["BUSCAR", input("Usuário (ex: @henrique_nascimento): ").strip()])
            elif opcao == "2":
                usuario = input("Usuário (ex: @henrique_nascimento): ").strip()
                quantidade = input("Quantas sugestões quer ver: ").strip()
                social_sugerir(tabela, grafo, lista_usuarios, ["SUGERIR", usuario, quantidade])
            elif opcao == "3":
                social_comunidades(grafo_nao_dirigido, total_usuarios)
            elif opcao == "4":
                partes = ["POSTS_ENTRE", input("Data inicial (AAAA-MM-DD): ").strip(),
                          input("Data final (AAAA-MM-DD): ").strip()]
                social_posts_entre(arvore, lista_usuarios, partes)
            elif opcao == "5":
                quantidade = input("Quantos usuários quer ver: ").strip()
                social_top_seguidos(lista_usuarios, ["TOP_SEGUIDOS", quantidade])
            elif opcao == "6":
                quantidade = input("Quantos posts quer ver: ").strip()
                social_top_curtidos(lista_posts, lista_usuarios, ["TOP_CURTIDOS", quantidade])
            elif opcao == "7":
                partes = ["RANKING"]
                usuario = input("Usuário para ver a posição (ou só Enter para pular): ").strip()
                if usuario != "":
                    partes.append(usuario)
                social_ranking(tabela, lista_usuarios, partes)
            else:
                print("Opção inválida. Digite um número de 0 a 7.")
        except EOFError:
            break


def social_main():
    """[SOCIAL-26] Carrega os dados e monta as estruturas. Com argumentos roda a API, sem argumentos abre o menu"""
    usuarios, seguidores, posts = aedlib.social_carregar_dados()
    estruturas = social_montar_estruturas(usuarios, seguidores, posts)

    if len(sys.argv) > 1:
        sys.exit(social_executar_api(sys.argv[1:], estruturas))

    print(f"Usuários carregados:  {len(usuarios)}")
    print(f"Conexões carregadas:  {len(seguidores)}")
    print(f"Posts carregados:     {len(posts)}")
    social_menu(estruturas)


if __name__ == "__main__":
    social_main()