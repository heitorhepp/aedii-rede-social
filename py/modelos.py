# padrão aedlib 2.6
class Usuario:
    """[SOCIAL-26] Dados de um usuário e os contadores de seguindo, seguidores, posts e curtidas"""

    def __init__(self, id, usuario, nome, data_cadastro):
        """[SOCIAL-26] Cria o usuário com os contadores zerados"""
        self.id = id
        self.usuario = usuario
        self.nome = nome
        self.data_cadastro = data_cadastro
        self.seguindo = 0
        self.seguidores = 0
        self.posts = 0
        self.curtidas = 0  # soma das curtidas de todos os posts dele


class Post:
    """[SOCIAL-26] Dados de um post"""

    def __init__(self, id, autor, data, curtidas, texto):
        """[SOCIAL-26] Cria o post"""
        self.id = id
        self.autor = autor
        self.data = data
        self.curtidas = curtidas
        self.texto = texto