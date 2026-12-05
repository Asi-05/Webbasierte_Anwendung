# ==========================================
# WEB/REST SERVICE LAYER (REST-Endpunkte mit FastAPI)
# Nimmt HTTP-Anfragen entgegen, ruft die Business Services auf
# und übersetzt Fehler in HTTP-Statuscodes.
#
# URL-Schema (Liste im Plural, einzelnes Objekt im Singular):
#   GET    /api/kategorien          Liste aller Kategorien
#   POST   /api/kategorie           neue Kategorie erstellen
#   PUT    /api/kategorie/{id}      Kategorie ändern
#   DELETE /api/kategorie/{id}      Kategorie löschen
#   GET    /api/aufgaben            Liste aller Aufgaben (optional ?kategorie_id=...&nur_offene=true)
#   GET    /api/aufgabe/{id}        eine Aufgabe abfragen
#   POST   /api/aufgabe             neue Aufgabe erstellen
#   PUT    /api/aufgabe/{id}        Aufgabe ändern
#   DELETE /api/aufgabe/{id}        Aufgabe löschen
# ==========================================
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException

from app.business import (
    AufgabeDTO,
    AufgabeService,
    KategorieDTO,
    KategorieService,
    NichtGefundenError,
    UngueltigeDatenError,
    get_aufgabe_service,
    get_kategorie_service,
)

router = APIRouter(prefix="/api")


# ---------- Kategorien ----------

@router.get("/kategorien")
def get_kategorien(
    service: Annotated[KategorieService, Depends(get_kategorie_service)],
) -> list[KategorieDTO]:
    return service.alle_kategorien()


@router.post("/kategorie", status_code=201)  # 201 Created
def create_kategorie(
    dto: KategorieDTO,
    service: Annotated[KategorieService, Depends(get_kategorie_service)],
) -> KategorieDTO:
    try:
        return service.kategorie_erstellen(dto)
    except UngueltigeDatenError as e:  # z.B. Name schon vorhanden -> 400 Bad Request
        raise HTTPException(status_code=400, detail=str(e))


@router.put("/kategorie/{kategorie_id}")
def update_kategorie(
    kategorie_id: int,
    dto: KategorieDTO,
    service: Annotated[KategorieService, Depends(get_kategorie_service)],
) -> KategorieDTO:
    try:
        return service.kategorie_aendern(kategorie_id, dto)
    except NichtGefundenError as e:  # Kategorie gibt es nicht -> 404 Not Found
        raise HTTPException(status_code=404, detail=str(e))
    except UngueltigeDatenError as e:  # z.B. Name schon vorhanden -> 400 Bad Request
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/kategorie/{kategorie_id}")
def delete_kategorie(
    kategorie_id: int,
    service: Annotated[KategorieService, Depends(get_kategorie_service)],
):
    try:
        service.kategorie_loeschen(kategorie_id)
    except NichtGefundenError as e:  # Kategorie gibt es nicht -> 404 Not Found
        raise HTTPException(status_code=404, detail=str(e))
    except UngueltigeDatenError as e:  # Kategorie hat noch Aufgaben -> 400 Bad Request
        raise HTTPException(status_code=400, detail=str(e))


# ---------- Aufgaben ----------

# Optionale Query-Parameter zum Filtern, z.B. /api/aufgaben?kategorie_id=2&nur_offene=true
# (Parameter, die nicht im Pfad stehen, liest FastAPI automatisch aus der URL nach dem "?")
@router.get("/aufgaben")
def get_aufgaben(
    service: Annotated[AufgabeService, Depends(get_aufgabe_service)],
    kategorie_id: int | None = None,
    nur_offene: bool = False,
) -> list[AufgabeDTO]:
    return service.alle_aufgaben(kategorie_id, nur_offene)


@router.get("/aufgabe/{aufgabe_id}")
def get_aufgabe(
    aufgabe_id: int,
    service: Annotated[AufgabeService, Depends(get_aufgabe_service)],
) -> AufgabeDTO:
    try:
        return service.aufgabe_lesen(aufgabe_id)
    except NichtGefundenError as e:  # Aufgabe gibt es nicht -> 404 Not Found
        raise HTTPException(status_code=404, detail=str(e))


@router.post("/aufgabe", status_code=201)  # 201 Created
def create_aufgabe(
    dto: AufgabeDTO,
    service: Annotated[AufgabeService, Depends(get_aufgabe_service)],
) -> AufgabeDTO:
    try:
        return service.aufgabe_erstellen(dto)
    except UngueltigeDatenError as e:  # z.B. leerer Titel -> 400 Bad Request
        raise HTTPException(status_code=400, detail=str(e))


@router.put("/aufgabe/{aufgabe_id}")
def update_aufgabe(
    aufgabe_id: int,
    dto: AufgabeDTO,
    service: Annotated[AufgabeService, Depends(get_aufgabe_service)],
) -> AufgabeDTO:
    try:
        return service.aufgabe_aendern(aufgabe_id, dto)
    except NichtGefundenError as e:  # Aufgabe gibt es nicht -> 404 Not Found
        raise HTTPException(status_code=404, detail=str(e))
    except UngueltigeDatenError as e:  # z.B. leerer Titel -> 400 Bad Request
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/aufgabe/{aufgabe_id}")
def delete_aufgabe(
    aufgabe_id: int,
    service: Annotated[AufgabeService, Depends(get_aufgabe_service)],
):
    try:
        service.aufgabe_loeschen(aufgabe_id)
    except NichtGefundenError as e:  # Aufgabe gibt es nicht -> 404 Not Found
        raise HTTPException(status_code=404, detail=str(e))
