# padrão aedlib 2.6
class OrdenadorSocial:
    """[SOCIAL-26] Merge Sort do ranking. Cada item é [engajamento, @usuario, id]"""

    def social_vem_antes(self, a, b):
        """[SOCIAL-26] True se a vem antes de b: maior engajamento e, no empate, ordem alfabética do @"""
        if a[0] != b[0]:
            return a[0] > b[0]
        return a[1] < b[1]

    def social_merge_sort(self, lista):
        """[SOCIAL-26] Divide no meio, ordena cada metade e junta as duas. O(n log n)"""
        if len(lista) <= 1:
            return lista

        meio = len(lista) // 2
        esquerda = self.social_merge_sort(lista[:meio])
        direita = self.social_merge_sort(lista[meio:])
        return self.social_intercalar(esquerda, direita)

    def social_intercalar(self, esquerda, direita):
        """[SOCIAL-26] Junta duas listas já ordenadas em uma só. O(n)"""
        resultado = []
        i = 0
        j = 0
        # compara o primeiro de cada lado e pega o que vem antes no ranking
        while i < len(esquerda) and j < len(direita):
            if self.social_vem_antes(direita[j], esquerda[i]):
                resultado.append(direita[j])
                j += 1
            else:
                resultado.append(esquerda[i])
                i += 1

        # o que sobrou já está em ordem
        while i < len(esquerda):
            resultado.append(esquerda[i])
            i += 1
        while j < len(direita):
            resultado.append(direita[j])
            j += 1
        return resultado