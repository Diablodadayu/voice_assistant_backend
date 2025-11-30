from fastapi import APIRouter, UploadFile, File
from app.asr.vosk_engine import transcribe_audio
from app.nlp.extractor import extract_entities
from app.calendar.create_event import create_google_calendar_event
from app.nlp.date_parser import convert_to_datestr, is_valid_date_format

router = APIRouter()

@router.post("/recognize")
async def recognize(file: UploadFile = File(...)):

    # Step 1: ASR
    text = await transcribe_audio(file)
    print("#1 ASR Text: ", text)

    # Step 2: NLP extraction
    entities = extract_entities(text)
    print("#2 NLP Entities: ", entities)

    if not(isinstance(entities, dict) and all(k in entities and entities.get(k) for k in ("title", "date", "time"))):
        return {
            "text": text,
            "entities": entities,
            "status": "error",
        }

    if not is_valid_date_format(entities.get("date")):
        date_str = convert_to_datestr(entities.get("date"))
        entities["date"] = date_str
        print("#2.1 Date Parser: ", date_str)
    
    # Step 3: create calendar event if extractor returned the required fields
    
    title = entities.get("title")
    date = entities.get("date")
    time = entities.get("time")
    result = await create_google_calendar_event(title, date, time)
    print("#3 PlayWright Result: ", result)

    # The calendar helper returns a dict like {"status": "success", ...}
    status = "error"
    if isinstance(result, dict):
        status = result.get("status", "error")

    return {
        "text": text,
        "entities": entities,
        "status": status,
    }