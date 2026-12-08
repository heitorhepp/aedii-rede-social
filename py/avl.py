# padrão aedlib 2.6
class NoArvoreSocial:
    """[SOCIAL-26] Nó da AVL: uma data e todos os posts dessa data"""

    def __init__(self, data, post):
        """[SOCIAL-26] Cria uma folha com a data e o primeiro post"""
        self.data = data
        self.posts = [post]
        self.esquerda = None
        self.direita = None
        self.altura = 1


class ArvoreAVLSocial:
    """[SOCIAL-26] Árvore AVL por data. Data no formato AAAA-MM-DD pode ser comparada como texto"""

    def __init__(self):
        """[SOCIAL-26] Cria a árvore vazia"""
        self.raiz = None

    def social_altura(self, no):
        """[SOCIAL-26] Altura do nó (vai ser 0 se for None)"""
        if no is None:
            return 0
        return no.altura

    def social_atualizar_altura(self, no):
        """[SOCIAL-26] Recalcula a altura do nó pelos filhos"""
        no.altura = 1 + max(self.social_altura(no.esquerda), self.social_altura(no.direita))

    def social_fator_balanceamento(self, no):
        """[SOCIAL-26] Altura da esquerda menos a da direita. Passou de 1 ou -1, está desbalanceado"""
        return self.social_altura(no.esquerda) - self.social_altura(no.direita)

    def social_girar_direita(self, y):
        """[SOCIAL-26] Rotação à direita, pra quando a esquerda está pesada"""
        x = y.esquerda
        b = x.direita
        x.direita = y
        y.esquerda = b
        # y desceu, então atualiza ele primeiro e depois x
        self.social_atualizar_altura(y)
        self.social_atualizar_altura(x)
        return x

    def social_girar_esquerda(self, x):
        """[SOCIAL-26] Rotação à esquerda (espelho da direita)"""
        y = x.direita
        b = y.esquerda
        y.esquerda = x
        x.direita = b
        self.social_atualizar_altura(x)
        self.social_atualizar_altura(y)
        return y

    def social_adicionar(self, data, post):
        """[SOCIAL-26] Insere o post na data dele. O(log n)"""
        self.raiz = self.social_adicionar_no(self.raiz, data, post)

    def social_adicionar_no(self, no, data, post):
        """[SOCIAL-26] Insere de forma recursiva e balanceia na volta. Devolve a nova raiz desse pedaço"""
        if no is None:
            return NoArvoreSocial(data, post)
        if data < no.data:
            no.esquerda = self.social_adicionar_no(no.esquerda, data, post)
        elif data > no.data:
            no.direita = self.social_adicionar_no(no.direita, data, post)
        else:
            # data repetida: só adiciona o post no nó que já existe
            no.posts.append(post)
            return no

        self.social_atualizar_altura(no)
        fator = self.social_fator_balanceamento(no)

        # LL: rotação à direita
        if fator > 1 and data < no.esquerda.data:
            return self.social_girar_direita(no)
        # RR: rotação à esquerda
        if fator < -1 and data > no.direita.data:
            return self.social_girar_esquerda(no)
        # LR: gira o filho à esquerda, depois o nó à direita
        if fator > 1 and data > no.esquerda.data:
            no.esquerda = self.social_girar_esquerda(no.esquerda)
            return self.social_girar_direita(no)
        # RL: gira o filho à direita, depois o nó à esquerda
        if fator < -1 and data < no.direita.data:
            no.direita = self.social_girar_direita(no.direita)
            return self.social_girar_esquerda(no)

        return no

    def social_pegar_intervalo(self, data_inicio, data_fim):
        """[SOCIAL-26] Devolve os posts entre as duas datas (incluídas), em ordem. O(log n) pra achar o intervalo + 1 passo por post encontrado"""
        resultado = []
        self.social_pegar_intervalo_no(self.raiz, data_inicio, data_fim, resultado)
        return resultado

    def social_pegar_intervalo_no(self, no, data_inicio, data_fim, resultado):
        """[SOCIAL-26] Percorre em ordem, mas só desce pelos lados que podem ter datas do intervalo"""
        if no is None:
            return
        # à esquerda só tem datas menores
        if data_inicio < no.data:
            self.social_pegar_intervalo_no(no.esquerda, data_inicio, data_fim, resultado)
        if data_inicio <= no.data <= data_fim:
            for post in no.posts:
                resultado.append(post)
        # à direita só tem datas maiores
        if no.data < data_fim:
            self.social_pegar_intervalo_no(no.direita, data_inicio, data_fim, resultado)