# padrão aedlib 2.6
import json


def social_objeto_json(pares):
    """[SOCIAL-26] Monta um objeto JSON a partir de pares [nome, valor]. Texto vai entre aspas, número vai direto. Como dict é proibido, o JSON é montado como texto; o json.dumps só cuida das aspas e acentos"""
    campos = []
    for par in pares:
        valor = par[1]
        if isinstance(valor, str):
            valor = json.dumps(valor)
        else:
            valor = str(valor)
        campos.append(json.dumps(par[0]) + ": " + valor)
    return "{" + ", ".join(campos) + "}"


def social_lista_json(itens):
    """[SOCIAL-26] Monta uma lista JSON a partir de itens que já estão em JSON"""
    return "[" + ", ".join(itens) + "]"


def social_json_buscar(u):
    """[SOCIAL-26] JSON do BUSCAR"""
    print(social_objeto_json([["nome", u.nome], ["usuario", u.usuario], ["data_cadastro", u.data_cadastro],
                              ["seguindo", u.seguindo], ["seguidores", u.seguidores], ["posts", u.posts]]))


def social_json_sugerir(usuario, sugestoes, lista_usuarios):
    """[SOCIAL-26] JSON do SUGERIR. sugestoes = lista de [em comum, id]"""
    itens = []
    for i in range(len(sugestoes)):
        s = lista_usuarios[sugestoes[i][1]]
        itens.append(social_objeto_json([["posicao", i + 1], ["nome", s.nome], ["usuario", s.usuario],
                                         ["em_comum", sugestoes[i][0]]]))
    print('{"usuario": ' + json.dumps(usuario.usuario) + ', "sugestoes": ' + social_lista_json(itens) + '}')


def social_json_comunidades(total_componentes, tamanhos, isolados):
    """[SOCIAL-26] JSON do COMUNIDADES. tamanhos = tamanho de cada comunidade, do maior pro menor"""
    itens = []
    for tamanho in tamanhos:
        itens.append(str(tamanho))
    print('{"componentes": ' + str(total_componentes) + ', "comunidades": ' + social_lista_json(itens)
          + ', "isolados": ' + str(isolados) + '}')


def social_json_posts_entre(data1, data2, encontrados, lista_usuarios):
    """[SOCIAL-26] JSON do POSTS_ENTRE"""
    itens = []
    for post in encontrados:
        itens.append(social_objeto_json([["data", post.data], ["autor", lista_usuarios[post.autor].usuario],
                                         ["curtidas", post.curtidas], ["texto", post.texto]]))
    print('{"inicio": ' + json.dumps(data1) + ', "fim": ' + json.dumps(data2) + ', "total": '
          + str(len(encontrados)) + ', "posts": ' + social_lista_json(itens) + '}')


def social_json_top_seguidos(top, lista_usuarios):
    """[SOCIAL-26] JSON do TOP_SEGUIDOS. top = lista de [seguidores, id do usuário]"""
    itens = []
    for i in range(len(top)):
        u = lista_usuarios[top[i][1]]
        itens.append(social_objeto_json([["posicao", i + 1], ["nome", u.nome], ["usuario", u.usuario],
                                         ["seguidores", u.seguidores]]))
    print(social_lista_json(itens))


def social_json_top_curtidos(top, lista_posts, lista_usuarios):
    """[SOCIAL-26] JSON do TOP_CURTIDOS. top = lista de [curtidas, id do post]"""
    itens = []
    for i in range(len(top)):
        post = lista_posts[top[i][1]]
        itens.append(social_objeto_json([["posicao", i + 1], ["curtidas", post.curtidas], ["data", post.data],
                                         ["autor", lista_usuarios[post.autor].usuario], ["texto", post.texto]]))
    print(social_lista_json(itens))


def social_json_ranking(ordenados, limite, lista_usuarios, procurado, posicao):
    """[SOCIAL-26] JSON do RANKING. ordenados = lista de [engajamento, @usuario, id] já ordenada"""
    itens = []
    for i in range(min(limite, len(ordenados))):
        u = lista_usuarios[ordenados[i][2]]
        itens.append(social_objeto_json([["posicao", i + 1], ["nome", u.nome], ["usuario", u.usuario],
                                         ["engajamento", ordenados[i][0]], ["seguidores", u.seguidores],
                                         ["curtidas", u.curtidas]]))
    posicao_json = "null"
    if procurado is not None:
        posicao_json = social_objeto_json([["usuario", procurado.usuario], ["posicao", posicao],
                                           ["total", len(ordenados)], ["engajamento", ordenados[posicao - 1][0]]])
    print('{"ranking": ' + social_lista_json(itens) + ', "posicao_do_usuario": ' + posicao_json + '}')