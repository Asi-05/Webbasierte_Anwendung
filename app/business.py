# ==========================================
# BUSINESS SERVICE LAYER
# DTOs (Data Transfer Objects) + Business Services (Geschäftslogik)
# Kennt die Datenbank-Entitäten, aber nichts von HTTP.
# Von FastAPI wird hier nur Depends (Dependency-Injection) genutzt.
# ==========================================
from datetime import date

from pydantic import BaseModel, ConfigDict
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.persistence import Aufgabe, Kategorie, get_session


# ---------- Eigene Exceptions ----------
# Der Business Layer kennt kein HTTP. Er meldet Fehler mit diesen Klassen,
# der Service Layer übersetzt sie in Statuscodes.

class NichtGefundenError(Exception):
    """Gesuchte Aufgabe existiert nicht -> wird im Service Layer zu 404."""


class UngueltigeDatenError(Exception):
    """Daten verletzen eine Geschäftsregel -> wird im Service Layer zu 400."""


# ---------- DTOs ----------

class KategorieDTO(BaseModel):
    id: int  # Kategorien werden nur gelesen, haben also immer eine ID
    name: str


class AufgabeDTO(BaseModel):
    id: int | None = None
    titel: str
    beschreibung: str | None = None
    erledigt: bool = False
    faellig_am: date | None = None
    kategorie_id: int
    ueberfaellig: bool = False  # wird von der Business-Logik berechnet, nicht gespeichert


# ---------- Provider für die Dependency-Injection (Depends) ----------
# FastAPI ruft diese Funktionen bei jeder Anfrage auf und übergibt das Resultat
# an die REST-Endpunkte im Service Layer.

def alle_aufgaben(db: Session) -> list[AufgabeDTO]:
    # Sortierung: zuerst nach Fälligkeitsdatum, Aufgaben ohne Datum am Schluss
    aufgaben = db.scalars(
        select(Aufgabe).order_by(Aufgabe.faellig_am.is_(None), Aufgabe.faellig_am, Aufgabe.id)
    ).all()
    return [_zu_dto(a) for a in aufgaben]


def aufgabe_erstellen(db: Session, dto: AufgabeDTO) -> AufgabeDTO:
    _pruefe_aufgabe(db, dto)
    # Geschäftsregel: Eine neue Aufgabe darf nicht schon in der Vergangenheit fällig sein
    if dto.faellig_am is not None and dto.faellig_am < date.today():
        raise ValueError("Fälligkeitsdatum darf nicht in der Vergangenheit liegen")

    aufgabe = Aufgabe(
        titel=dto.titel.strip(),
        beschreibung=dto.beschreibung,
        erledigt=dto.erledigt,
        faellig_am=dto.faellig_am,
        kategorie_id=dto.kategorie_id,
    )
    db.add(aufgabe)
    db.commit()
    return _zu_dto(aufgabe)


def aufgabe_aendern(db: Session, aufgabe_id: int, dto: AufgabeDTO) -> AufgabeDTO:
    aufgabe = db.get(Aufgabe, aufgabe_id)
    if aufgabe is None:
        raise LookupError("Aufgabe nicht gefunden")
    _pruefe_aufgabe(db, dto)

    aufgabe.titel = dto.titel.strip()
    aufgabe.beschreibung = dto.beschreibung
    aufgabe.erledigt = dto.erledigt
    aufgabe.faellig_am = dto.faellig_am
    aufgabe.kategorie_id = dto.kategorie_id
    db.commit()
    return _zu_dto(aufgabe)


def aufgabe_loeschen(db: Session, aufgabe_id: int):
    aufgabe = db.get(Aufgabe, aufgabe_id)
    if aufgabe is None:
        raise LookupError("Aufgabe nicht gefunden")
    db.delete(aufgabe)
    db.commit()


def _pruefe_aufgabe(db: Session, dto: AufgabeDTO):
    """Gemeinsame Prüfungen für Erstellen und Ändern."""
    if not dto.titel.strip():
        raise ValueError("Titel darf nicht leer sein")
    if db.get(Kategorie, dto.kategorie_id) is None:
        raise ValueError("Kategorie existiert nicht")


def _zu_dto(aufgabe: Aufgabe) -> AufgabeDTO:
    """Wandelt eine Aufgabe in ein DTO um und berechnet, ob sie überfällig ist."""
    dto = AufgabeDTO.model_validate(aufgabe)
    # Geschäftsregel: überfällig = nicht erledigt und Fälligkeitsdatum ist vorbei
    dto.ueberfaellig = (
        not aufgabe.erledigt
        and aufgabe.faellig_am is not None
        and aufgabe.faellig_am < date.today()
    )
    return dto
