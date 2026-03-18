import pytest
from unittest.mock import MagicMock
from app.services.produto_service import ProdutoService
from app.schemas.produto import ProdutoCreate
from app.models.produto import CategoriaEnum
from fastapi import HTTPException


class TestProdutoService:

    def setup_method(self):
        """
        Executado antes de cada teste.
        Cria um db mockado para não precisar de banco real.
        """
        self.db_mock = MagicMock()
        self.service = ProdutoService(self.db_mock)

    def test_buscar_produto_inexistente_lanca_404(self):
        """
        Deve lançar HTTPException 404 ao buscar produto que não existe.
        """
        # Arrange — simula que o repository não encontrou nada
        self.service.repository.buscar_por_id = MagicMock(return_value=None)

        # Act & Assert
        with pytest.raises(HTTPException) as exc:
            self.service.buscar_produto(999)

        assert exc.value.status_code == 404

    def test_buscar_produto_existente_retorna_produto(self):
        """
        Deve retornar o produto quando ele existe.
        """
        # Arrange — simula que o repository encontrou um produto
        produto_mock = MagicMock()
        produto_mock.id = 1
        produto_mock.nome = "RTX 4070"
        self.service.repository.buscar_por_id = MagicMock(
            return_value=produto_mock
        )

        # Act
        resultado = self.service.buscar_produto(1)

        # Assert
        assert resultado.nome == "RTX 4070"

    def test_deletar_produto_inexistente_lanca_404(self):
        """
        Deve lançar HTTPException 404 ao tentar deletar produto inexistente.
        """
        # Arrange
        self.service.repository.buscar_por_id = MagicMock(return_value=None)

        # Act & Assert
        with pytest.raises(HTTPException) as exc:
            self.service.deletar_produto(999)

        assert exc.value.status_code == 404