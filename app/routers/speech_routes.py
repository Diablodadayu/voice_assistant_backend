from fastapi import APIRouter, UploadFile, File
from app.asr.vosk_engine import transcribe_audio
from app.nlp.extractor import extract_entities
from app.calendar.create_event import create_google_calendar_event

router = APIRouter()

@router.post("/recognize")
async def recognize(file: UploadFile = File(...)):

    # Step 1: ASR
    text = await transcribe_audio(file)
    print("#1 ASR Text: ", text)

    # Step 2: NLP extraction
    entities = extract_entities(text)
    print("#2 NLP Entities: ", entities)
    
    # Step 3: create calendar event if extractor returned the required fields
    # extractor returns a dict; use dict access and await the async function
    result = None
    if isinstance(entities, dict) and all(k in entities and entities.get(k) for k in ("title", "date", "time")):
        title = entities.get("title")
        date = entities.get("date")
        time = entities.get("time")
        # create_google_calendar_event is async — await it
        result = await create_google_calendar_event(title, date, time)
        print("#3 PlayWright Result: ", result)

    # The calendar helper returns a dict like {"status": "success", ...}
    status = None
    if isinstance(result, dict):
        status = result.get("status", "error")
    else:
        status = "error"

    return {
        "text": text,
        "entities": entities,
        "status": status,
    }