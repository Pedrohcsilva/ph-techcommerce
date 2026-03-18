import pytest
from tests.conftest import registrar_e_logar


class TestRegistro:

    def test_registro_sucesso(self, client, usuario_cliente_payload):
        """
        Deve registrar um novo usuário e retornar os tokens.
        """
        # Act
        resposta = client.post(
            "/api/v1/auth/register",
            json=usuario_cliente_payload,
        )

        # Assert
        assert resposta.status_code == 201
        assert "access_token" in resposta.json()
        assert "refresh_token" in resposta.json()

    def test_registro_email_duplicado(self, client, usuario_cliente_payload):
        """
        Deve retornar 400 ao tentar registrar com email já cadastrado.
        """
        # Arrange — registra o usuário uma primeira vez
        client.post("/api/v1/auth/register", json=usuario_cliente_payload)

        # Act — tenta registrar de novo com o mesmo email
        resposta = client.post(
            "/api/v1/auth/register",
            json=usuario_cliente_payload,
        )

        # Assert
        assert resposta.status_code == 400
        assert "Email já cadastrado" in resposta.json()["detail"]

    def test_registro_email_invalido(self, client):
        """
        Deve retornar 422 ao enviar email com formato inválido.
        """
        resposta = client.post("/api/v1/auth/register", json={
            "nome": "Teste",
            "email": "nao_e_um_email",
            "senha": "senha123",
        })

        assert resposta.status_code == 422


class TestLogin:

    def test_login_sucesso(self, client, usuario_cliente_payload):
        """
        Deve logar com credenciais corretas e retornar os tokens.
        """
        # Arrange
        client.post("/api/v1/auth/register", json=usuario_cliente_payload)

        # Act
        resposta = client.post("/api/v1/auth/login", json={
            "email": usuario_cliente_payload["email"],
            "senha": usuario_cliente_payload["senha"],
        })

        # Assert
        assert resposta.status_code == 200
        assert "access_token" in resposta.json()

    def test_login_senha_errada(self, client, usuario_cliente_payload):
        """
        Deve retornar 401 ao tentar logar com senha incorreta.
        """
        # Arrange
        client.post("/api/v1/auth/register", json=usuario_cliente_payload)

        # Act
        resposta = client.post("/api/v1/auth/login", json={
            "email": usuario_cliente_payload["email"],
            "senha": "senha_errada",
        })

        # Assert
        assert resposta.status_code == 401

    def test_login_email_nao_cadastrado(self, client):
        """
        Deve retornar 401 ao tentar logar com email inexistente.
        """
        resposta = client.post("/api/v1/auth/login", json={
            "email": "naoexiste@teste.com",
            "senha": "senha123",
        })

        assert resposta.status_code == 401


class TestMe:

    def test_meu_perfil_autenticado(self, client, usuario_cliente_payload):
        """
        Deve retornar os dados do usuário logado.
        """
        # Arrange
        token = registrar_e_logar(client, usuario_cliente_payload)

        # Act
        resposta = client.get(
            "/api/v1/auth/me",
            headers={"Authorization": f"Bearer {token}"},
        )

        # Assert
        assert resposta.status_code == 200
        assert resposta.json()["email"] == usuario_cliente_payload["email"]

    def test_meu_perfil_sem_token(self, client):
        """
        Deve retornar 401 ao acessar sem token.
        """
        resposta = client.get("/api/v1/auth/me")
        assert resposta.status_code == 401