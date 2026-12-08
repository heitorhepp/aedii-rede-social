# padrão aedlib 2.6
class MonteSocial:
    """[SOCIAL-26] Heap de máximo numa lista. Cada item é [valor, id] e o maior fica na posição 0.
    No empate ganha o menor id. Filhos de i: 2*i+1 e 2*i+2. Pai de i: (i-1)//2"""

    def __init__(self):
        """[SOCIAL-26] Cria a heap vazia"""
        self.itens = []

    def social_tamanho(self):
        """[SOCIAL-26] Quantidade de itens na heap"""
        return len(self.itens)

    def social_vem_antes(self, a, b):
        """[SOCIAL-26] True se a fica acima de b: valor maior, ou menor id no empate"""
        if a[0] != b[0]:
            return a[0] > b[0]
        return a[1] < b[1]

    def social_trocar(self, i, j):
        """[SOCIAL-26] Troca os itens das posições i e j"""
        temp = self.itens[i]
        self.itens[i] = self.itens[j]
        self.itens[j] = temp

    def social_adicionar(self, item):
        """[SOCIAL-26] Coloca o item no fim e vai subindo (sift-up). O(log n)"""
        self.itens.append(item)
        i = len(self.itens) - 1
        while i > 0:
            pai = (i - 1) // 2
            if self.social_vem_antes(self.itens[i], self.itens[pai]):
                self.social_trocar(i, pai)
                i = pai
            else:
                break

    def social_remover(self):
        """[SOCIAL-26] Tira e devolve o maior item, ou None se estiver vazia. O(log n)"""
        if len(self.itens) == 0:
            return None

        maior = self.itens[0]
        ultimo = self.itens.pop()
        if len(self.itens) > 0:
            # o último vai pra raiz e desce até o lugar certo (sift-down)
            self.itens[0] = ultimo
            i = 0
            while True:
                esquerda = 2 * i + 1
                direita = 2 * i + 2
                escolhido = i
                if esquerda < len(self.itens) and self.social_vem_antes(self.itens[esquerda], self.itens[escolhido]):
                    escolhido = esquerda
                if direita < len(self.itens) and self.social_vem_antes(self.itens[direita], self.itens[escolhido]):
                    escolhido = direita
                if escolhido == i:
                    break
                self.social_trocar(i, escolhido)
                i = escolhido
        return maior