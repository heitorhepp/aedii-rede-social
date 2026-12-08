# padrão aedlib 2.6
from comandos import (social_avisar, social_ler_quantidade, social_buscar_usuario, social_sugerir,
                      social_comunidades, social_posts_entre, social_top_seguidos,
                      social_top_curtidos, social_ranking)

AJUDA = """Uso: python py/main.py <comando> [parâmetros] [--json]

Comandos:
  buscar @usuario                  dados do usuário
      ex: python py/main.py buscar '@henrique_nascimento'
      
  sugerir @usuario quantidade      sugestões de quem seguir (amigos de amigos)
      ex: python py/main.py sugerir '@henrique_nascimento' 5
      
  comunidades                      grupos de usuários ligados e usuários isolados
      ex: python py/main.py comunidades
      
  posts-entre data1 data2          posts entre duas datas (AAAA-MM-DD), incluídas
      ex: python py/main.py posts-entre 2025-03-01 2025-03-31
      
  top-seguidos quantidade          usuários com mais seguidores
      ex: python py/main.py top-seguidos 10
      
  top-curtidos quantidade          posts com mais curtidas
      ex: python py/main.py top-curtidos 10
      
  ranking [@usuario] [--limite N]  ranking de engajamento (mostra 20 se não passar --limite)
      ex: python py/main.py ranking '@henrique_nascimento' --limite 10
      
  ajuda                            mostra esta ajuda

O @usuario pode ir entre aspas ('@ana') ou sem o @ (ana). No PowerShell, um @ sem aspas some.

Opção para qualquer comando:
  --json    mostra o resultado em JSON
      ex: python py/main.py top-seguidos 3 --json > saida.json

Sem nenhum comando, o programa abre o menu."""


def social_mostrar_ajuda():
    """[SOCIAL-26] Mostra a lista de comandos, os parâmetros e exemplos"""
    print(AJUDA)


def social_executar_api(argumentos, estruturas):
    """[SOCIAL-26] Roda um comando vindo da linha de comando. Devolve o código de saída: 0 se deu certo, 1 se deu erro"""
    lista_usuarios, tabela, grafo, grafo_nao_dirigido, lista_posts, arvore = estruturas

    # separa as opções (--json e --limite) do resto
    em_json = False
    limite = "20"
    resto = []
    i = 0
    while i < len(argumentos):
        if argumentos[i] == "--json":
            em_json = True
        elif argumentos[i] == "--limite":
            if i + 1 >= len(argumentos):
                social_avisar("Faltou o número depois de --limite (ex: --limite 10)")
                return 1
            limite = argumentos[i + 1]
            i += 1
        else:
            resto.append(argumentos[i])
        i += 1

    if len(resto) == 0:
        social_avisar("Nenhum comando informado.")
        social_mostrar_ajuda()
        return 1

    comando = resto[0].lower()
    # os comandos recebem uma lista tipo ["BUSCAR", "@ana"]; a posição 0 é só o nome
    partes = [comando] + resto[1:]

    # aceita o usuário sem o @, porque no PowerShell um @ sem aspas some
    if comando in ("buscar", "sugerir", "ranking") and len(partes) > 1 and not partes[1].startswith("@"):
        partes[1] = "@" + partes[1]

    if comando == "ajuda":
        social_mostrar_ajuda()
        return 0
    elif comando == "buscar":
        deu_certo = social_buscar_usuario(tabela, partes, em_json)
    elif comando == "sugerir":
        deu_certo = social_sugerir(tabela, grafo, lista_usuarios, partes, em_json)
    elif comando == "comunidades":
        if len(partes) != 1:
            social_avisar("Uso: comunidades (não tem parâmetros)")
            return 1
        deu_certo = social_comunidades(grafo_nao_dirigido, len(lista_usuarios) - 1, em_json)
    elif comando == "posts-entre":
        deu_certo = social_posts_entre(arvore, lista_usuarios, partes, em_json)
    elif comando == "top-seguidos":
        deu_certo = social_top_seguidos(lista_usuarios, partes, em_json)
    elif comando == "top-curtidos":
        deu_certo = social_top_curtidos(lista_posts, lista_usuarios, partes, em_json)
    elif comando == "ranking":
        quantidade = social_ler_quantidade(limite)
        if quantidade is None:
            return 1
        deu_certo = social_ranking(tabela, lista_usuarios, partes, em_json, quantidade)
    else:
        social_avisar("Comando inválido: " + resto[0])
        social_mostrar_ajuda()
        return 1

    if deu_certo:
        return 0
    return 1