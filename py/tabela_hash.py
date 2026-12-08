# padrão aedlib 2.6
class TabelaDispersaSocial:
    """[SOCIAL-26] Tabela hash com encadeamento: cada posição é uma lista de pares [chave, valor]"""

    def __init__(self, tamanho=4001):
        """[SOCIAL-26] Cria a tabela com todas as posições vazias"""
        # 4001: primo e quase o dobro de usuários
        self.tamanho = tamanho
        self.tabela = []
        for i in range(tamanho):
            self.tabela.append([])

    def social_funcao_hash(self, chave):
        """[SOCIAL-26] Calcula a posição da chave na tabela. O(n), n = letras da chave"""
        valor = 0
        for letra in chave:
            # multiplica por 31 pra "@ab" e "@ba" não darem a mesma posição
            valor = (valor * 31 + ord(letra)) % self.tamanho
        return valor

    def social_adicionar(self, chave, valor):
        """[SOCIAL-26] Guarda o valor da chave. Se a chave já existe, troca o valor. O(1) em média"""
        posicao = self.social_funcao_hash(chave)
        lista = self.tabela[posicao]
        for par in lista:
            if par[0] == chave:
                par[1] = valor
                return
        lista.append([chave, valor])

    def social_procurar(self, chave):
        """[SOCIAL-26] Devolve o valor da chave, ou None se não achar. O(1) em média"""
        posicao = self.social_funcao_hash(chave)
        # colisão: pode ter mais de uma chave na mesma posição
        for par in self.tabela[posicao]:
            if par[0] == chave:
                return par[1]
        return None