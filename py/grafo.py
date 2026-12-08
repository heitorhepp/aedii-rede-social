# padrão aedlib 2.6
class GrafoSocial:
    """[SOCIAL-26] Grafo com lista de adjacência: adjacentes[id] tem os ids que esse usuário segue"""

    def __init__(self, quantidade):
        """[SOCIAL-26] Cria uma lista vazia pra cada usuário, de 1 até quantidade"""
        self.adjacentes = []
        # posição 0 sobra, os ids começam em 1
        for i in range(quantidade + 1):
            self.adjacentes.append([])

    def social_adicionar_aresta(self, origem, destino):
        """[SOCIAL-26] Liga origem -> destino. O(1)"""
        self.adjacentes[origem].append(destino)

    def social_bfs(self, inicio, visitado):
        """[SOCIAL-26] BFS a partir de inicio, vai marcar quem alcançar e devolve quantos foram. O(n), n = usuários + conexões"""
        # 'frente' aponta pro próximo da fila, assim não precisa do pop(0), que é O(n)
        fila = [inicio]
        visitado[inicio] = True
        frente = 0
        while frente < len(fila):
            atual = fila[frente]
            frente += 1
            for vizinho in self.adjacentes[atual]:
                if not visitado[vizinho]:
                    visitado[vizinho] = True
                    fila.append(vizinho)
        return len(fila)