from copy import deepcopy

import pytest
from fastapi.testclient import TestClient

from src import app as app_module


@pytest.fixture(autouse=True)
def restore_activities():
    """Isola o estado global das atividades entre cada teste."""
    original_activities = deepcopy(app_module.activities)
    app_module.activities.clear()
    app_module.activities.update(deepcopy(original_activities))
    yield
    app_module.activities.clear()
    app_module.activities.update(original_activities)


@pytest.fixture
def client():
    """Cria um cliente de testes sem seguir redirecionamentos automaticamente."""
    with TestClient(app_module.app, follow_redirects=False) as test_client:
        yield test_client


def test_root_redireciona_para_pagina_estatica(client):
    # Arrange: o cliente de testes não segue redirecionamentos.

    # Act
    response = client.get("/")

    # Assert
    assert response.status_code == 307
    assert response.headers["location"] == "/static/index.html"


def test_get_activities_retorna_atividades(client):
    # Arrange: o estado inicial das atividades é restaurado pela fixture.

    # Act
    response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    assert response.json() == app_module.activities


def test_signup_adiciona_aluno_a_atividade(client):
    # Arrange
    activity_name = "Time de Futebol"
    email = "novo.aluno@mergington.edu"

    # Act
    response = client.post(
        f"/activities/{activity_name}/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 200
    assert response.json() == {
        "message": f"{email} foi inscrito em {activity_name}"
    }
    assert email in app_module.activities[activity_name]["participants"]


def test_signup_rejeita_aluno_ja_inscrito(client):
    # Arrange
    activity_name = "Clube de Xadrez"
    email = app_module.activities[activity_name]["participants"][0]

    # Act
    response = client.post(
        f"/activities/{activity_name}/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 400
    assert response.json() == {
        "detail": "Aluno já está inscrito nesta atividade"
    }


def test_signup_rejeita_atividade_inexistente(client):
    # Arrange
    activity_name = "Atividade inexistente"

    # Act
    response = client.post(
        f"/activities/{activity_name}/signup",
        params={"email": "aluno@mergington.edu"},
    )

    # Assert
    assert response.status_code == 404
    assert response.json() == {"detail": "Atividade não encontrada"}


def test_cancel_signup_remove_aluno_da_atividade(client):
    # Arrange
    activity_name = "Clube de Xadrez"
    email = app_module.activities[activity_name]["participants"][0]

    # Act
    response = client.delete(
        f"/activities/{activity_name}/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 200
    assert response.json() == {
        "message": f"A inscrição de {email} em {activity_name} foi cancelada"
    }
    assert email not in app_module.activities[activity_name]["participants"]


def test_cancel_signup_rejeita_inscricao_inexistente(client):
    # Arrange
    activity_name = "Time de Futebol"
    email = "nao.inscrito@mergington.edu"

    # Act
    response = client.delete(
        f"/activities/{activity_name}/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 404
    assert response.json() == {"detail": "Inscrição não encontrada"}


def test_cancel_signup_rejeita_atividade_inexistente(client):
    # Arrange
    activity_name = "Atividade inexistente"

    # Act
    response = client.delete(
        f"/activities/{activity_name}/signup",
        params={"email": "aluno@mergington.edu"},
    )

    # Assert
    assert response.status_code == 404
    assert response.json() == {"detail": "Atividade não encontrada"}
