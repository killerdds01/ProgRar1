from app import create_app #prende la funzione che costruisce l’app Flask

app = create_app() #chiama la factory, registra blueprint, DB, ecc.

if __name__ == "__main__": #parte il server Werkzeug in modalità debug
    app.run(debug=True)