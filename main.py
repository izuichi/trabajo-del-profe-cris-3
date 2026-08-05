from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session

from database import engine, Base, get_db
import models
import schemas


Base.metadata.create_all(bind=engine)

app = FastAPI()


def calcular_horas_y_dificultad(creditos: int, horas_presenciales: int):

    horas_autonomas = (creditos * 48) - horas_presenciales

  
    if horas_autonomas < 10:
        raise HTTPException(
            status_code=400,
            detail="Las horas presenciales superan el límite permitido para el número de créditos.",
        )

    if creditos >= 5 or horas_autonomas > 120:
        nivel_dificultad = "Avanzado"
    elif 3 <= creditos <= 4:
        nivel_dificultad = "Intermedio"
    else:
        nivel_dificultad = "Básico"

    return horas_autonomas, nivel_dificultad


@app.post(
    "/asignaturas",
    response_model=schemas.AsignaturaRespuesta,
    status_code=201,
)
def crear_asignatura(
    datos: schemas.AsignaturaCrear, db: Session = Depends(get_db)
):
    horas_autonomas, nivel_dificultad = calcular_horas_y_dificultad(
        datos.creditos, datos.horas_presenciales
    )

    nueva_asignatura = models.Asignatura(
        nombre=datos.nombre,
        creditos=datos.creditos,
        horas_presenciales=datos.horas_presenciales,
        horas_autonomas=horas_autonomas,
        nivel_dificultad=nivel_dificultad,
    )

    db.add(nueva_asignatura)
    db.commit()
    db.refresh(nueva_asignatura) 
    return nueva_asignatura


@app.get("/asignaturas/resumen", response_model=list[schemas.AsignaturaResumen])
def resumen_asignaturas(db: Session = Depends(get_db)):
    asignaturas = db.query(models.Asignatura).all()

    resultado = []
    for asignatura in asignaturas:
        total_horas_semanales = round(
            (asignatura.horas_presenciales + asignatura.horas_autonomas) / 16, 1
        )

        item = schemas.AsignaturaResumen(
            id=asignatura.id,
            nombre=asignatura.nombre,
            creditos=asignatura.creditos,
            horas_presenciales=asignatura.horas_presenciales,
            horas_autonomas=asignatura.horas_autonomas,
            nivel_dificultad=asignatura.nivel_dificultad,
            total_horas_semanales=total_horas_semanales,
        )
        resultado.append(item)

    return resultado


@app.get("/asignaturas", response_model=list[schemas.AsignaturaRespuesta])
def listar_asignaturas(db: Session = Depends(get_db)):
    return db.query(models.Asignatura).all()
