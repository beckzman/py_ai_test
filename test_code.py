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

def generate_table_rows(eintraege):
    if not eintraege:
        return '<tr><td colspan="9" class="text-center">Keine Einträge vorhanden</td></tr>'
    
    rows = []
    for eintrag in eintraege:
        safe_values = [str(val).replace("<", "&lt;").replace(">", "&gt;") for val in eintrag]
        cells = [f"<td>{val}</td>" for val in safe_values]
        actions = f'<td><div class="btn-group" role="group">'
        actions += f'<a href="/edit/{safe_values[0]}" class="btn btn-primary btn-sm">Bearbeiten</a>'
        actions += f'<button onclick="deleteEntry({safe_values[0]})" class="btn btn-danger btn-sm">Löschen</button>'
        actions += "</div></td>"
        rows.append(f"<tr>{''.join(cells)}{actions}</tr>")
    return "\n".join(rows)

HTML = '''<!DOCTYPE html>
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

import csv

@app.post("/importiere", response_class=HTMLResponse)
async def importiere():
    # CSV einlesen und in die Datenbank schreiben
    try:
        with open("import.csv", newline='', encoding='utf-8') as csvfile:
            reader = csv.DictReader(csvfile, delimiter=';')
            conn = sqlite3.connect(DB_PATH)
            c = conn.cursor()
            for row in reader:
                c.execute('INSERT INTO eingaben (feld1, feld2, feld3, titel, description, SLA, IP) VALUES (?, ?, ?, ?, ?, ?, ?)',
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
            <a href='/' class="btn btn-primary">Zurück zum Formular</a>
        </div>
    </div>
    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/js/bootstrap.bundle.min.js"></script>
</body>
</html>
"""

TABELLE_HTML = """
<!DOCTYPE html>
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
    conn = None
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("SELECT id, feld1, feld2, feld3, titel, description, SLA, IP FROM eingaben")
        eintraege = c.fetchall()
        
        rows = []
        if eintraege:
            for eintrag in eintraege:
                safe_values = [str(val).replace("<", "&lt;").replace(">", "&gt;") for val in eintrag]
                cells = "".join(f"<td>{val}</td>" for val in safe_values)
                actions = (f'<td><div class="btn-group" role="group">'
                         f'<a href="/edit/{safe_values[0]}" class="btn btn-primary btn-sm">Bearbeiten</a>'
                         f'<button onclick="deleteEntry({safe_values[0]})" class="btn btn-danger btn-sm">Löschen</button>'
                         '</div></td>')
                rows.append(f"<tr>{cells}{actions}</tr>")
            row_html = "\n".join(rows)
        else:
            row_html = '<tr><td colspan="9" class="text-center">Keine Einträge vorhanden</td></tr>'
        
        return TABELLE_HTML.format(rows=row_html)
    except Exception as e:
        return HTMLResponse(
            content="""<!DOCTYPE html>
<html>
<head>
    <title>Fehler</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
</head>
<body>
    <div class="container mt-5">
        <div class="alert alert-danger">
            <h4>Fehler beim Laden der Tabelle</h4>
            <p>Bitte versuchen Sie es später erneut.</p>
            <hr>
            <a href="/" class="btn btn-primary">Zurück zum Formular</a>
        </div>
    </div>
</body>
</html>""",
            status_code=500
        )
    finally:
        if 'conn' in locals():
            conn.close()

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

@app.get("/edit/{id}", response_class=HTMLResponse)
async def edit_form(id: int):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT feld1, feld2, feld3, titel, description, SLA, IP FROM eingaben WHERE id = ?", (id,))
    eintrag = c.fetchone()
    conn.close()
    
    if not eintrag:
        return HTMLResponse(content="Eintrag nicht gefunden", status_code=404)
    
    selected_high = "selected" if eintrag[5] == "high" else ""
    selected_medium = "selected" if eintrag[5] == "medium" else ""
    selected_low = "selected" if eintrag[5] == "low" else ""
    
    return f"""<!DOCTYPE html>
<html>
<head>
    <title>Server Management System - Eintrag bearbeiten</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
    <style>
        body {{ padding-top: 2rem; }}
        .form-group {{ margin-bottom: 1rem; }}
    </style>
</head>
<body>""".format(padding_top="2rem", margin_bottom="1rem")
    <div class="container">
        <div class="row justify-content-center">
            <div class="col-md-8">
                <div class="card">
                    <div class="card-header bg-primary text-white">
                        <h2 class="mb-0">Eintrag bearbeiten</h2>
                    </div>
                    <div class="card-body">
                        <form method="post" action="/update/{id}" class="needs-validation" novalidate>
                            <div class="row">
                                <div class="col-md-4 mb-3">
                                    <label for="feld1" class="form-label">Feld 1</label>
                                    <input type="text" class="form-control" id="feld1" name="feld1" value="{eintrag[0]}" required>
                                </div>
                                <div class="col-md-4 mb-3">
                                    <label for="feld2" class="form-label">Feld 2</label>
                                    <input type="text" class="form-control" id="feld2" name="feld2" value="{eintrag[1]}" required>
                                </div>
                                <div class="col-md-4 mb-3">
                                    <label for="feld3" class="form-label">Feld 3</label>
                                    <input type="text" class="form-control" id="feld3" name="feld3" value="{eintrag[2]}" required>
                                </div>
                            </div>
                            <div class="mb-3">
                                <label for="titel" class="form-label">Titel</label>
                                <input type="text" class="form-control" id="titel" name="titel" value="{eintrag[3]}" required>
                            </div>
                            <div class="mb-3">
                                <label for="description" class="form-label">Beschreibung</label>
                                <textarea class="form-control" id="description" name="description" rows="2" required>{eintrag[4]}</textarea>
                            </div>
                            <div class="row">
                                <div class="col-md-6 mb-3">
                                    <label for="SLA" class="form-label">SLA</label>
                                    <select class="form-select" id="SLA" name="SLA" required>
                                        <option value="high" {selected_high}>High</option>
                                        <option value="medium" {selected_medium}>Medium</option>
                                        <option value="low" {selected_low}>Low</option>
                                    </select>
                                </div>
                                <div class="col-md-6 mb-3">
                                    <label for="IP" class="form-label">IP-Adresse</label>
                                    <input type="text" class="form-control" id="IP" name="IP" pattern="^([0-9]{{1,3}}\.?){{4}}$" value="{eintrag[6]}" required>
                                </div>
                            </div>
                            <div class="d-flex gap-2">
                                <button type="submit" class="btn btn-primary flex-grow-1">Änderungen speichern</button>
                                <a href="/tabelle" class="btn btn-secondary">Abbrechen</a>
                            </div>
                        </form>
                    </div>
                </div>
            </div>
        </div>
    </div>
    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/js/bootstrap.bundle.min.js"></script>
</body>
</html>'''

@app.post("/update/{id}", response_class=HTMLResponse)
async def update_entry(
    id: int,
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
    c.execute('''
        UPDATE eingaben 
        SET feld1=?, feld2=?, feld3=?, titel=?, description=?, SLA=?, IP=?
        WHERE id=?
    ''', (feld1, feld2, feld3, titel, description, SLA, IP, id))
    conn.commit()
    conn.close()
    
    return '''<!DOCTYPE html>
<html>
<head>
    <title>Server Management System - Update</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
    <style>
        body {{ padding-top: 2rem; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="alert alert-success" role="alert">
            <h4 class="alert-heading">Änderungen gespeichert!</h4>
            <p>Die Änderungen wurden erfolgreich in der Datenbank gespeichert.</p>
            <hr>
            <a href="/tabelle" class="btn btn-primary">Zurück zur Tabelle</a>
        </div>
    </div>
    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/js/bootstrap.bundle.min.js"></script>
</body>
</html>'''

if __name__ == "__main__":
    uvicorn.run("test_code:app", host="127.0.0.1", port=8090, reload=True)