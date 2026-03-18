import pytest
from tests.conftest import registrar_e_logar, promover_admin


class TestProdutos:

    def test_listar_produtos_publico(self, client):
        """
        Deve listar produtos sem precisar de autenticação.
        """
        resposta = client.get("/api/v1/produtos/")
        assert resposta.status_code == 200
        assert isinstance(resposta.json(), list)

    def test_criar_produto_admin(
        self, client, db, usuario_admin_payload, produto_payload
    ):
        """
        Admin deve conseguir criar produto com sucesso.
        """
        # Arrange — registra e promove para admin
        token = registrar_e_logar(client, usuario_admin_payload)
        promover_admin(db, usuario_admin_payload["email"])
        token = registrar_e_logar(client, usuario_admin_payload)

        # Act
        resposta = client.post(
            "/api/v1/produtos/",
            json=produto_payload,
            headers={"Authorization": f"Bearer {token}"},
        )

        # Assert
        assert resposta.status_code == 201
        assert resposta.json()["nome"] == produto_payload["nome"]
        assert resposta.json()["estoque"] == produto_payload["estoque"]

    def test_criar_produto_cliente_negado(
        self, client, usuario_cliente_payload, produto_payload
    ):
        """
        Cliente comum não deve conseguir criar produto — deve retornar 403.
        """
        # Arrange
        token = registrar_e_logar(client, usuario_cliente_payload)

        # Act
        resposta = client.post(
            "/api/v1/produtos/",
            json=produto_payload,
            headers={"Authorization": f"Bearer {token}"},
        )

        # Assert
        assert resposta.status_code == 403

    def test_criar_produto_preco_negativo(
        self, client, db, usuario_admin_payload
    ):
        """
        Deve retornar 422 ao tentar criar produto com preço negativo.
        """
        # Arrange
        token = registrar_e_logar(client, usuario_admin_payload)
        promover_admin(db, usuario_admin_payload["email"])
        token = registrar_e_logar(client, usuario_admin_payload)

        # Act
        resposta = client.post(
            "/api/v1/produtos/",
            json={
                "nome": "Produto Inválido",
                "preco": -100,
                "estoque": 10,
                "categoria": "GPU",
            },
            headers={"Authorization": f"Bearer {token}"},
        )

        # Assert
        assert resposta.status_code == 422

    def test_buscar_produto_inexistente(self, client):
        """
        Deve retornar 404 ao buscar produto que não existe.
        """
        resposta = client.get("/api/v1/produtos/999")
        assert resposta.status_code == 404