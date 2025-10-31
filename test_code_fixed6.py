# FastAPI-Version
from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse
import sqlite3
import os
import uvicorn
import csv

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
        conn.commit()
        conn.close()

init_db()

HTML = """<!DOCTYPE html>
<html>
<head>
    <title>Server Management System</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
    <style>
        body { padding-top: 2rem; }
        .form-group { margin-bottom: 1rem; }
    </style>
</head>
<body>
    <div class="container">
        <div class="row justify-content-center">
            <div class="col-md-8">
                <div class="card">
                    <div class="card-header bg-primary text-white">
                        <h2 class="mb-0">Server Einträge</h2>
                    </div>
                    <div class="card-body">
                        <form method="post" class="needs-validation" novalidate>
                            <div class="row">
                                <div class="col-md-4 mb-3">
                                    <label for="feld1" class="form-label">Feld 1</label>
                                    <input type="text" class="form-control" id="feld1" name="feld1" required>
                                </div>
                                <div class="col-md-4 mb-3">
                                    <label for="feld2" class="form-label">Feld 2</label>
                                    <input type="text" class="form-control" id="feld2" name="feld2" required>
                                </div>
                                <div class="col-md-4 mb-3">
                                    <label for="feld3" class="form-label">Feld 3</label>
                                    <input type="text" class="form-control" id="feld3" name="feld3" required>
                                </div>
                            </div>
                            <div class="mb-3">
                                <label for="titel" class="form-label">Titel</label>
                                <input type="text" class="form-control" id="titel" name="titel" required>
                            </div>
                            <div class="mb-3">
                                <label for="description" class="form-label">Beschreibung</label>
                                <textarea class="form-control" id="description" name="description" rows="2" required></textarea>
                            </div>
                            <div class="row">
                                <div class="col-md-6 mb-3">
                                    <label for="SLA" class="form-label">SLA</label>
                                    <select class="form-select" id="SLA" name="SLA" required>
                                        <option value="">Bitte wählen...</option>
                                        <option value="high">High</option>
                                        <option value="medium">Medium</option>
                                        <option value="low">Low</option>
                                    </select>
                                </div>
                                <div class="col-md-6 mb-3">
                                    <label for="IP" class="form-label">IP-Adresse</label>
                                    <input type="text" class="form-control" id="IP" name="IP" pattern="^([0-9]{1,3}\.){3}[0-9]{1,3}$" required>
                                </div>
                            </div>
                            <div class="d-grid gap-2">
                                <button type="submit" class="btn btn-primary">Eintrag speichern</button>
                            </div>
                        </form>
                        <div class="d-flex gap-2 mt-3">
                            <form action="/tabelle" method="get" class="flex-grow-1">
                                <button type="submit" class="btn btn-secondary w-100">Alle Einträge anzeigen</button>
                            </form>
                            <form action="/importiere" method="post">
                                <button type="submit" class="btn btn-info">CSV Import</button>
                            </form>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </div>
    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/js/bootstrap.bundle.min.js"></script>
</body>
</html>"""

TABELLE_HTML = """<!DOCTYPE html>
<html>
<head>
    <title>Server Management System - Einträge</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
    <style>
        body { padding-top: 2rem; }
    </style>
</head>
<body>
    <div class="container">
        <div class="card">
            <div class="card-header bg-primary text-white d-flex justify-content-between align-items-center">
                <h2 class="mb-0">Alle Server Einträge</h2>
                <a href='/' class="btn btn-outline-light">Zurück zum Formular</a>
            </div>
            <div class="card-body">
                <div class="table-responsive">
                    <table class="table table-striped table-hover">
                        <thead>
                            <tr>
                                <th>ID</th>
                                <th>Feld 1</th>
                                <th>Feld 2</th>
                                <th>Feld 3</th>
                                <th>Titel</th>
                                <th>Beschreibung</th>
                                <th>SLA</th>
                                <th>IP</th>
                                <th>Aktionen</th>
                            </tr>
                        </thead>
                        <tbody>
                            {rows}
                        </tbody>
                    </table>
                </div>
            </div>
        </div>
    </div>
    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/js/bootstrap.bundle.min.js"></script>
    <script>
        function deleteEntry(id) {
            if (confirm('Möchten Sie diesen Eintrag wirklich löschen?')) {
                fetch(`/delete/${id}`, { method: 'DELETE' })
                    .then(response => {
                        if (response.ok) {
                            window.location.reload();
                        } else {
                            alert('Fehler beim Löschen des Eintrags');
                        }
                    });
            }
        }
    </script>
</body>
</html>"""

@app.delete("/delete/{id}", response_class=HTMLResponse)
async def delete_entry(id: int):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('DELETE FROM eingaben WHERE id=?', (id,))
    conn.commit()
    conn.close()
    return HTMLResponse(status_code=200)

@app.get("/tabelle", response_class=HTMLResponse)
async def show_table():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT id, feld1, feld2, feld3, titel, description, SLA, IP FROM eingaben")
    eintraege = c.fetchall()
    conn.close()
    row_html = ""
    for eintrag in eintraege:
        action_buttons = f'''<td>
            <div class="btn-group" role="group">
                <a href="/edit/{eintrag[0]}" class="btn btn-primary btn-sm">Bearbeiten</a>
                <button onclick="deleteEntry({eintrag[0]})" class="btn btn-danger btn-sm">Löschen</button>
            </div>
        </td>'''
        row_html += "<tr>" + "".join(f"<td>{str(spalte)}</td>" for spalte in eintrag) + action_buttons + "</tr>"
    return TABELLE_HTML.format(rows=row_html)

@app.get("/", response_class=HTMLResponse)
async def form_get(request: Request):
    return HTML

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
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('INSERT INTO eingaben (feld1, feld2, feld3, titel, description, SLA, IP) VALUES (?, ?, ?, ?, ?, ?, ?)', 
              (feld1, feld2, feld3, titel, description, SLA, IP))
    conn.commit()
    conn.close()
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Server Management System - Erfolg</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
        <style>
            body { padding-top: 2rem; }
        </style>
    </head>
    <body>
        <div class="container">
            <div class="alert alert-success" role="alert">
                <h4 class="alert-heading">Eintrag gespeichert!</h4>
                <p>Der Eintrag wurde erfolgreich in der Datenbank gespeichert.</p>
                <hr>
                <div class="d-flex gap-2">
                    <a href="/" class="btn btn-primary">Neuer Eintrag</a>
                    <a href="/tabelle" class="btn btn-secondary">Alle Einträge anzeigen</a>
                </div>
            </div>
        </div>
        <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/js/bootstrap.bundle.min.js"></script>
    </body>
    </html>
    """

@app.post("/importiere", response_class=HTMLResponse)
async def importiere():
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
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Server Management System - Import</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
        <style>
            body { padding-top: 2rem; }
        </style>
    </head>
    <body>
        <div class="container">
            <div class="alert alert-success" role="alert">
                <h4 class="alert-heading">Import erfolgreich!</h4>
                <p>Die CSV-Daten wurden erfolgreich in die Datenbank importiert.</p>
                <hr>
                <div class="d-flex gap-2">
                    <a href="/" class="btn btn-primary">Zurück zum Formular</a>
                    <a href="/tabelle" class="btn btn-secondary">Alle Einträge anzeigen</a>
                </div>
            </div>
        </div>
        <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/js/bootstrap.bundle.min.js"></script>
    </body>
    </html>
    """

if __name__ == "__main__":
    uvicorn.run("test_code_fixed6:app", host="127.0.0.1", port=8090, reload=True)
