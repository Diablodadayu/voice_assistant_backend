import requests
from app.config import *

def extract_entities(transcript: str):
    payload = {
        "model": OLLAMA_MODEL,
        "messages": [
            {
                "role": "system",
                "content": "你是一个事件信息抽取器，只负责从用户输入中提取字段并调用工具，不进行解释，不生成自然语言。"
            },
            {
                "role": "user",
                "content": f"从这句话抽取事件信息：{transcript}"
            }
        ],
        "tools": [
            {
                "type": "function",
                "function": {
                    "name": "add_calendar_event",
                    "description": "从用户输入中提取 Google Calendar 所需的事件信息",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "title": {"type": "string", "description": "日历事件的标题"},
                            "date": {"type": "string", "description": "事件的日期，请把’tomorrow‘，‘明天’，‘下周五’等日期转换成标准的date string，如'2025-11-27'，需要基于当前的时间来生成。"},
                            "time": {"type": "string", "description": "事件的时间，请把中文的‘10点’和‘下午三点半’转化成24小时格式的时间形式如'10:00'，'15:30'。"},
                            "location": {"type": "string", "description": "事件的地点"},
                        },
                        "required": ["title", "date", "time"]
                    }
                }
            }
        ],
        "stream": False
    }

    res = requests.post(OLLAMA_URL, json=payload)

    if res.status_code != 200:
        return {"error": res.text}

    data = res.json()

    # Ollama puts tool call result here
    if "message" in data and "tool_calls" in data["message"]:
        args_str = data["message"]["tool_calls"][0]["function"]["arguments"]

        try:
            args = args_str
        except Exception as e:
            print("Invalid JSON: ", e)
            return {"error": "Invalid JSON", "raw": args_str}

        # Ensure fields exist
        return {
            "title": args.get("title", ""),
            "date": args.get("date", ""),
            "time": args.get("time", ""),
            "location": args.get("location", ""),
        }

    return {"error": "No tool call returned", "raw": data}


# ---------------------------------------------------------------------
# Local test
# ---------------------------------------------------------------------
if __name__ == "__main__":
    texts = [
        # "帮我添加一个google日程，明天上午10点和团队开会",
        # "帮我添加一个google日程，明早10点订一张飞温哥华的机票。"
        "帮我添加一个google日程，明天十点和老板开会一个小时",
    ]
    for text in texts:
        print(extract_entities(text))