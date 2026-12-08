# padrão aedlib 2.6
import sys
from heap import MonteSocial
from ordenar import OrdenadorSocial
from datetime import date
from saida_json import (social_json_buscar, social_json_sugerir, social_json_comunidades,
                        social_json_posts_entre, social_json_top_seguidos, social_json_top_curtidos,
                        social_json_ranking)


def social_avisar(texto):
    """[SOCIAL-26] Mostra um erro ou aviso na saída de erro, pra não misturar com o resultado (e com o JSON)"""
    print(texto, file=sys.stderr)


def social_data_valida(texto):
    """[SOCIAL-26] True se o texto for uma data que existe, no formato AAAA-MM-DD"""
    # o len barra 20250301, que o fromisoformat aceitaria
    if len(texto) != 10:
        return False
    try:
        date.fromisoformat(texto)
    except ValueError:
        return False
    return True


def social_ler_quantidade(texto):
    """[SOCIAL-26] Converte a quantidade digitada. Mostra o erro e retorna None se não for inteiro maior que zero"""
    try:
        quantidade = int(texto)
    except ValueError:
        social_avisar("A quantidade precisa ser um número inteiro: " + texto)
        return None
    if quantidade <= 0:
        social_avisar("A quantidade precisa ser maior que zero")
        return None
    return quantidade


def social_achar_usuario(tabela, nome):
    """[SOCIAL-26] Procura o @ na hash. Se não achar, avisa e devolve None"""
    usuario = tabela.social_procurar(nome)
    if usuario is None:
        social_avisar("Usuário não encontrado: " + nome)
    return usuario


def social_maiores(pares, quantidade):
    """[SOCIAL-26] Coloca os pares [valor, id] na heap e devolve as 'quantidade' maiores, do maior pro menor. Se pedir mais que o total, devolve todos. O(n log n)"""
    heap = MonteSocial()
    for par in pares:
        heap.social_adicionar(par)
    maiores = []
    while len(maiores) < quantidade and heap.social_tamanho() > 0:
        maiores.append(heap.social_remover())
    return maiores


def social_buscar_usuario(tabela, partes, em_json=False):
    """[SOCIAL-26] BUSCAR: mostra os dados do usuário. Busca na hash, O(1) em média. Devolve True se deu certo e False se deu erro (vale pra todos os comandos)"""
    if len(partes) != 2:
        social_avisar("Uso: buscar @usuario (ex: buscar @henrique_nascimento)")
        return False
    usuario = social_achar_usuario(tabela, partes[1])
    if usuario is None:
        return False

    if em_json:
        social_json_buscar(usuario)
        return True
    print("Nome:", usuario.nome)
    print("Usuário:", usuario.usuario)
    print("Data de cadastro:", usuario.data_cadastro)
    print("Seguindo:", usuario.seguindo)
    print("Seguidores:", usuario.seguidores)
    print("Posts:", usuario.posts)
    return True


def social_sugerir(tabela, grafo, lista_usuarios, partes, em_json=False):
    """[SOCIAL-26] SUGERIR: amigos de amigos, de quem tem mais conexões em comum pra quem tem menos. Exemplo: SUGERIR @henrique_nascimento 5. Usa a heap. O(n log n)"""
    if len(partes) != 3:
        social_avisar("Uso: sugerir @usuario quantidade (ex: sugerir @henrique_nascimento 5)")
        return False
    quantidade = social_ler_quantidade(partes[2])
    if quantidade is None:
        return False
    usuario = social_achar_usuario(tabela, partes[1])
    if usuario is None:
        return False

    # em_comum[c] = quantos amigos do usuário seguem c
    em_comum = [0] * len(lista_usuarios)
    for amigo in grafo.adjacentes[usuario.id]:
        for candidato in grafo.adjacentes[amigo]:
            em_comum[candidato] += 1

    # tira o próprio usuário e quem ele já segue
    em_comum[usuario.id] = 0
    for amigo in grafo.adjacentes[usuario.id]:
        em_comum[amigo] = 0

    candidatos = []
    for id in range(1, len(em_comum)):
        if em_comum[id] > 0:
            candidatos.append([em_comum[id], id])
    sugestoes = social_maiores(candidatos, quantidade)

    if em_json:
        social_json_sugerir(usuario, sugestoes, lista_usuarios)
        return True
    if len(sugestoes) == 0:
        print("Nenhuma sugestão para", usuario.usuario)
        return True
    print("Sugestões para", usuario.usuario)
    for i in range(len(sugestoes)):
        sugerido = lista_usuarios[sugestoes[i][1]]
        print(f"{i + 1}. {sugerido.nome} ({sugerido.usuario}) - {sugestoes[i][0]} em comum")
    return True


def social_comunidades(grafo_nao_dirigido, total_usuarios, em_json=False):
    """[SOCIAL-26] COMUNIDADES: acha os grupos com BFS e mostra do maior pro menor. Quem está sozinho conta como isolado. O(n log n)"""
    visitado = [False] * (total_usuarios + 1)
    grupos = []  # [tamanho, id de quem começou a BFS]
    total_componentes = 0
    isolados = 0

    for id in range(1, total_usuarios + 1):
        if not visitado[id]:
            tamanho = grafo_nao_dirigido.social_bfs(id, visitado)
            total_componentes += 1
            if tamanho == 1:
                isolados += 1
            else:
                grupos.append([tamanho, id])

    # a heap devolve do maior pro menor
    tamanhos = []
    for grupo in social_maiores(grupos, len(grupos)):
        tamanhos.append(grupo[0])

    if em_json:
        social_json_comunidades(total_componentes, tamanhos, isolados)
        return True
    print("Componentes conexos:", total_componentes)
    print("Comunidades (2 ou mais usuários):", len(tamanhos))
    for i in range(len(tamanhos)):
        print(f"{i + 1}. {tamanhos[i]} usuários")
    print("Usuários isolados:", isolados)
    return True


def social_posts_entre(arvore, lista_usuarios, partes, em_json=False):
    """[SOCIAL-26] POSTS_ENTRE: lista os posts entre duas datas usando a AVL. O(log n) pra achar o intervalo + 1 passo por post encontrado"""
    if len(partes) != 3:
        social_avisar("Uso: posts-entre AAAA-MM-DD AAAA-MM-DD (ex: posts-entre 2025-03-01 2025-03-31)")
        return False

    data1 = partes[1]
    data2 = partes[2]
    if not social_data_valida(data1) or not social_data_valida(data2):
        social_avisar("Data inválida. Use o formato AAAA-MM-DD, por exemplo 2025-03-01")
        return False
    if data1 > data2:
        social_avisar("As datas estavam invertidas, então troquei a ordem.")
        data1, data2 = data2, data1

    encontrados = arvore.social_pegar_intervalo(data1, data2)

    if em_json:
        social_json_posts_entre(data1, data2, encontrados, lista_usuarios)
        return True
    for post in encontrados:
        autor = lista_usuarios[post.autor].usuario
        print(f"{post.data} | {autor} | {post.curtidas} curtidas | {post.texto}")
    print(f"Posts encontrados entre {data1} e {data2}: {len(encontrados)}")
    return True


def social_top_seguidos(lista_usuarios, partes, em_json=False):
    """[SOCIAL-26] TOP_SEGUIDOS: os usuários com mais seguidores. Exemplo: TOP_SEGUIDOS 10. Usa a heap. O(n log n)"""
    if len(partes) != 2:
        social_avisar("Uso: top-seguidos quantidade (ex: top-seguidos 10)")
        return False
    quantidade = social_ler_quantidade(partes[1])
    if quantidade is None:
        return False

    pares = []
    for id in range(1, len(lista_usuarios)):
        pares.append([lista_usuarios[id].seguidores, id])
    top = social_maiores(pares, quantidade)

    if em_json:
        social_json_top_seguidos(top, lista_usuarios)
        return True
    for i in range(len(top)):
        u = lista_usuarios[top[i][1]]
        print(f"{i + 1}. {u.nome} ({u.usuario}) - {u.seguidores} seguidores")
    return True


def social_top_curtidos(lista_posts, lista_usuarios, partes, em_json=False):
    """[SOCIAL-26] TOP_CURTIDOS: os posts com mais curtidas. Exemplo: TOP_CURTIDOS 10. Usa a heap. O(n log n)"""
    if len(partes) != 2:
        social_avisar("Uso: top-curtidos quantidade (ex: top-curtidos 10)")
        return False
    quantidade = social_ler_quantidade(partes[1])
    if quantidade is None:
        return False

    pares = []
    for id in range(1, len(lista_posts)):
        pares.append([lista_posts[id].curtidas, id])
    top = social_maiores(pares, quantidade)

    if em_json:
        social_json_top_curtidos(top, lista_posts, lista_usuarios)
        return True
    for i in range(len(top)):
        post = lista_posts[top[i][1]]
        autor = lista_usuarios[post.autor].usuario
        print(f"{i + 1}. {post.curtidas} curtidas | {post.data} | {autor} | {post.texto}")
    return True


def social_ranking(tabela, lista_usuarios, partes, em_json=False, limite=20):
    """[SOCIAL-26] RANKING: ordena todos por engajamento (seguidores x 2 + curtidas) com Merge Sort. Mostra o 'limite' primeiro (20 se não pedir outro) e, se pedir, a posição do usuário. O(n log n)"""
    if len(partes) > 2:
        social_avisar("Uso: ranking [@usuario] [--limite N] (ex: ranking @henrique_nascimento --limite 10)")
        return False
    procurado = None
    if len(partes) == 2:
        procurado = social_achar_usuario(tabela, partes[1])
        if procurado is None:
            return False

    itens = []
    for id in range(1, len(lista_usuarios)):
        u = lista_usuarios[id]
        itens.append([u.seguidores * 2 + u.curtidas, u.usuario, id])
    ordenados = OrdenadorSocial().social_merge_sort(itens)

    posicao = 0
    if procurado is not None:
        for i in range(len(ordenados)):
            if ordenados[i][2] == procurado.id:
                posicao = i + 1
                break

    if em_json:
        social_json_ranking(ordenados, limite, lista_usuarios, procurado, posicao)
        return True
    print(f"Ranking de engajamento ({limite} primeiros):")
    for i in range(min(limite, len(ordenados))):
        u = lista_usuarios[ordenados[i][2]]
        print(f"{i + 1}. {u.nome} ({u.usuario}) - engajamento {ordenados[i][0]} "
              f"({u.seguidores} seguidores, {u.curtidas} curtidas)")
    if procurado is not None:
        print(f"{procurado.usuario} está na posição {posicao} de {len(ordenados)}, "
              f"com engajamento {ordenados[posicao - 1][0]}")
    return True