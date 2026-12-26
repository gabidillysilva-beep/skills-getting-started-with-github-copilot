"""
High School Management System API

A super simple FastAPI application that allows students to view and sign up
for extracurricular activities at Mergington High School.
"""

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse
import os
from pathlib import Path

app = FastAPI(title="API da Mergington High School",
              description="API para consultar e se inscrever em atividades extracurriculares")

# Mount the static files directory
current_dir = Path(__file__).parent
app.mount("/static", StaticFiles(directory=os.path.join(Path(__file__).parent,
          "static")), name="static")

# In-memory activity database
activities = {
    "Clube de Xadrez": {
        "description": "Aprenda estratégias e participe de torneios de xadrez",
        "schedule": "Sextas-feiras, 15h30 às 17h",
        "max_participants": 12,
        "participants": ["michael@mergington.edu", "daniel@mergington.edu"]
    },
    "Aula de Programação": {
        "description": "Aprenda fundamentos de programação e desenvolva projetos de software",
        "schedule": "Terças e quintas, 15h30 às 16h30",
        "max_participants": 20,
        "participants": ["emma@mergington.edu", "sophia@mergington.edu"]
    },
    "Educação Física": {
        "description": "Atividades de educação física e esportes",
        "schedule": "Segundas, quartas e sextas, 14h às 15h",
        "max_participants": 30,
        "participants": ["john@mergington.edu", "olivia@mergington.edu"]
    },
    "Time de Futebol": {
        "description": "Treinos e partidas para desenvolver habilidades de futebol",
        "schedule": "Segundas e quartas, 15h30 às 17h",
        "max_participants": 22,
        "participants": []
    },
    "Basquete": {
        "description": "Prática de basquete, trabalho em equipe e jogos competitivos",
        "schedule": "Terças e quintas, 16h às 17h30",
        "max_participants": 15,
        "participants": []
    },
    "Teatro": {
        "description": "Aulas de atuação, expressão artística e apresentações teatrais",
        "schedule": "Quartas, 15h30 às 17h",
        "max_participants": 18,
        "participants": []
    },
    "Coral": {
        "description": "Prática vocal e apresentações musicais em grupo",
        "schedule": "Sextas, 15h30 às 17h",
        "max_participants": 25,
        "participants": []
    },
    "Clube de Ciências": {
        "description": "Experimentos científicos e preparação para feiras de ciência",
        "schedule": "Terças, 15h30 às 17h",
        "max_participants": 16,
        "participants": []
    },
    "Clube de Debate": {
        "description": "Discussão de temas atuais e desenvolvimento de argumentação",
        "schedule": "Sextas, 16h às 17h30",
        "max_participants": 20,
        "participants": []
    }
}


@app.get("/")
def root():
    return RedirectResponse(url="/static/index.html")


@app.get("/activities")
def get_activities():
    return activities


@app.post("/activities/{activity_name}/signup")
def signup_for_activity(activity_name: str, email: str):
    """Inscreve um aluno em uma atividade"""
    # Validate activity exists
    if activity_name not in activities:
        raise HTTPException(status_code=404, detail="Atividade não encontrada")

    # Get the specific activity
    activity = activities[activity_name]
    # Validar se o aluno já está inscrito
    if email in activity["participants"]:
        raise HTTPException(status_code=400, detail="Aluno já está inscrito nesta atividade")

    # Add student
    activity["participants"].append(email)
    return {"message": f"{email} foi inscrito em {activity_name}"}


@app.delete("/activities/{activity_name}/signup")
def cancel_activity_signup(activity_name: str, email: str):
    """Cancela a inscrição de um aluno em uma atividade"""
    if activity_name not in activities:
        raise HTTPException(status_code=404, detail="Atividade não encontrada")

    activity = activities[activity_name]
    if email not in activity["participants"]:
        raise HTTPException(status_code=404, detail="Inscrição não encontrada")

    activity["participants"].remove(email)
    return {"message": f"A inscrição de {email} em {activity_name} foi cancelada"}
