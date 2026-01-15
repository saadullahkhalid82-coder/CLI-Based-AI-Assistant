import json
import math
import requests
from datetime import datetime, date
from dateutil.relativedelta import relativedelta

from openai import OpenAI
from pypdf import PdfReader

from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4

import config



client = OpenAI(api_key=config.OPENAI_API_KEY)


def get_weather(location: str):
    url = "https://api.openweathermap.org/data/2.5/weather"
    params = {
        "q": location,
        "appid": config.OPENWEATHER_API_KEY,
        "units": "metric"
    }
    r = requests.get(url, params=params, timeout=10)
    data = r.json()

    if r.status_code != 200:
        return "Unable to fetch weather."

    return (
        f"Weather in {location}: "
        f"{data['weather'][0]['description']}, "
        f"{data['main']['temp']}°C"
    )

def search_web(query: str):
    url = "https://api.tavily.com/search"
    payload = {
        "api_key": config.TAVILY_API_KEY,
        "query": query,
        "max_results": 5
    }
    r = requests.post(url, json=payload, timeout=10)
    data = r.json()

    results = [res["content"] for res in data.get("results", [])]
    return "\n".join(results[:3]) if results else "No results found."

def calculate_expression(expression: str):
    try:
        return str(eval(expression, {"__builtins__": {}}))
    except Exception:
        return "Invalid mathematical expression."

def get_date_info(query: str):
    today = date.today()

    if "today" in query.lower():
        return f"Today is {today.strftime('%A, %B %d, %Y')}"

    if "new year" in query.lower():
        nye = date(today.year, 12, 31)
        if today > nye:
            nye = date(today.year + 1, 12, 31)
        return f"{(nye - today).days} days until New Year's Eve."

    return "Date query not understood."

def summarize_pdf(file_path: str):
    reader = PdfReader(file_path)
    text = "".join(page.extract_text() or "" for page in reader.pages)

    summary_prompt = f"Summarize the following document:\n{text[:6000]}"

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": summary_prompt}]
    )

    summary = response.choices[0].message.content

    
    output_file = "summary.pdf"
    doc = SimpleDocTemplate(output_file, pagesize=A4)
    styles = getSampleStyleSheet()
    story = [Paragraph("PDF Summary", styles["Title"]), Spacer(1, 12)]

    for line in summary.split("\n"):
        story.append(Paragraph(line, styles["Normal"]))
        story.append(Spacer(1, 6))

    doc.build(story)

    return f"Summary created and saved as {output_file}"

# tools

tools = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "parameters": {"type": "object", "properties": {"location": {"type": "string"}}, "required": ["location"]}
        }
    },
    
    {
        "type": "function",
        "function": {
            "name": "search_web",
            "parameters": {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]}
        }
    },
    {
        "type": "function",
        "function": {
            "name": "summarize_pdf",
            "parameters": {"type": "object", "properties": {"file_path": {"type": "string"}}, "required": ["file_path"]}
        }
    },
    {
        "type": "function",
        "function": {
            "name": "calculate_expression",
            "parameters": {"type": "object", "properties": {"expression": {"type": "string"}}, "required": ["expression"]}
        }
    },
    
    {
        "type": "function",
        "function": {
            "name": "get_date_info",
            "parameters": {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]}
        }
    }
]



def main():
    print("AI CLI Assistant (type 'exit' to quit)\n")

    while True:
        user_input = input("> ")
        if user_input.lower() == "exit":
            break

        messages = [
            {"role": "system", "content": "You are a helpful assistant that uses tools."},
            {"role": "user", "content": user_input}
        ]

        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
            tools=tools,
            tool_choice="auto"
        )

        msg = response.choices[0].message

        if msg.tool_calls:
            call = msg.tool_calls[0]
            args = json.loads(call.function.arguments)
            result = globals()[call.function.name](**args)
            print(result)
        else:
            print(msg.content)

if __name__ == "__main__":
    main()
