
# FastAPI-Version
from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
import sqlite3
import os
import uvicorn

app = FastAPI()
DB_PATH = 'eingaben.db'

def init_db():
    if not os.path.exists(DB_PATH):
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute('''
            CREATE TABLE IF NOT EXISTS eingaben (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                feld1 TEXT,
                feld2 TEXT,
                feld3 TEXT,
                titel TEXT,
                description TEXT,
                SLA TEXT,
                IP TEXT
            )
        ''')

init_db()

templates = Jinja2Templates(directory="templates")

HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Einfache Weboberfläche</title>
</head>
<body>
    <h2>Formular mit 7 Eingabefeldern</h2>
    <form method="post">
        Feld 1: <input type="text" name="feld1"><br><br>
        Feld 2: <input type="text" name="feld2"><br><br>
        Feld 3: <input type="text" name="feld3"><br><br>
        Titel: <input type="text" name="titel"><br><br>
        Beschreibung: <input type="text" name="description"><br><br>
        SLA: <input type="text" name="SLA"><br><br>
        IP: <input type="text" name="IP"><br><br>
        <input type="submit" value="Absenden">
    </form>
    <form action="/tabelle" method="get" style="margin-top:20px;">
        <button type="submit">Eingaben anzeigen</button>
    </form>
    <form action="/importiere" method="post" style="margin-top:10px;">
        <button type="submit">Import</button>
    </form>
import csv

@app.post("/importiere", response_class=HTMLResponse)
async def importiere():
    # CSV einlesen und in die Datenbank schreiben
    with open("import.csv", newline='', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile, delimiter=';')
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        for row in reader:
            c.execute('''
                INSERT INTO eingaben (feld1, feld2, feld3, titel, description, SLA, IP)
                VALUES (?, ?, ?, ?, ?, ?, ?)''',
                ("", "", "", row.get('titel', ''), row.get('description', ''), row.get('SLA', ''), row.get('IP', '')))
        conn.commit()
        conn.close()
    return "<html><body><h2>Import abgeschlossen.</h2><a href='/'>Zurück</a></body></html>"
"""

TABELLE_HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Eingaben Tabelle</title>
</head>
<body>
    <h2>Alle gespeicherten Eingaben</h2>
    <table border='1' cellpadding='5' cellspacing='0'>
        <tr>
            <th>ID</th>
            <th>Feld 1</th>
            <th>Feld 2</th>
            <th>Feld 3</th>
            <th>Titel</th>
            <th>Beschreibung</th>
            <th>SLA</th>
            <th>IP</th>
        </tr>
        {rows}
    </table>
    <br>
    <a href='/'>Zurück zum Formular</a>
</body>
</html>
"""
@app.get("/tabelle", response_class=HTMLResponse)
async def show_table():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT id, feld1, feld2, feld3, titel, description, SLA, IP FROM eingaben")
    eintraege = c.fetchall()
    conn.close()
    row_html = ""
    for eintrag in eintraege:
        row_html += "<tr>" + "".join(f"<td>{str(spalte)}</td>" for spalte in eintrag) + "</tr>"
    return TABELLE_HTML.format(rows=row_html)

@app.get("/", response_class=HTMLResponse)
async def form_get(request: Request):
    html = HTML
    for key in ["feld1", "feld2", "feld3", "titel", "description", "SLA", "IP"]:
        html = html.replace(f"{{{{ {key} }}}}", "")
    html = html.replace("{% if submitted %}", "{% if False %}")
    return html

@app.post("/", response_class=HTMLResponse)
async def form_post(
    request: Request,
    feld1: str = Form(...),
    feld2: str = Form(...),
    feld3: str = Form(...),
    titel: str = Form(...),
    description: str = Form(...),
    SLA: str = Form(...),
    IP: str = Form(...)
):
    # In die Datenbank schreiben
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('INSERT INTO eingaben (feld1, feld2, feld3, titel, description, SLA, IP) VALUES (?, ?, ?, ?, ?, ?, ?)', (feld1, feld2, feld3, titel, description, SLA, IP))
    conn.commit()
    conn.close()
    html = HTML.replace("{% if submitted %}", "{% if True %}")
    html = html.replace("{{ feld1 }}", feld1).replace("{{ feld2 }}", feld2).replace("{{ feld3 }}", feld3)
    html = html.replace("{{ titel }}", titel).replace("{{ description }}", description).replace("{{ SLA }}", SLA).replace("{{ IP }}", IP)
    return html

if __name__ == "__main__":
    uvicorn.run("test_code:app", host="127.0.0.1", port=8090, reload=True)