# padrão aedlib 2.6
from tabela_hash import TabelaDispersaSocial
from grafo import GrafoSocial
from avl import ArvoreAVLSocial
from modelos import Usuario, Post


def social_montar_estruturas(usuarios, seguidores, posts):
    """[SOCIAL-26] Monta a hash, os dois grafos, a AVL e as listas por id a partir das linhas dos CSVs. Devolve: lista_usuarios, tabela, grafo, grafo_nao_dirigido, lista_posts, arvore"""
    # os ids vão de 1 a 2000, então o id é a posição na lista
    lista_usuarios = [None] * (len(usuarios) + 1)
    tabela = TabelaDispersaSocial()
    for linha in usuarios:
        u = Usuario(int(linha[0]), linha[1], linha[2], linha[3])
        lista_usuarios[u.id] = u
        tabela.social_adicionar(u.usuario, u)

    # os contadores são calculados aqui, uma vez só
    grafo = GrafoSocial(len(usuarios))
    # nas comunidades "seguir" vale pros dois lados
    grafo_nao_dirigido = GrafoSocial(len(usuarios))
    for linha in seguidores:
        seguidor = int(linha[0])
        seguido = int(linha[1])
        grafo.social_adicionar_aresta(seguidor, seguido)
        grafo_nao_dirigido.social_adicionar_aresta(seguidor, seguido)
        grafo_nao_dirigido.social_adicionar_aresta(seguido, seguidor)
        lista_usuarios[seguidor].seguindo += 1
        lista_usuarios[seguido].seguidores += 1

    # ids dos posts também vão de 1 até o total
    lista_posts = [None] * (len(posts) + 1)
    arvore = ArvoreAVLSocial()
    for linha in posts:
        post = Post(int(linha[0]), int(linha[1]), linha[2], int(linha[3]), linha[4])
        lista_posts[post.id] = post
        lista_usuarios[post.autor].posts += 1
        lista_usuarios[post.autor].curtidas += post.curtidas
        arvore.social_adicionar(post.data, post)

    return lista_usuarios, tabela, grafo, grafo_nao_dirigido, lista_posts, arvore