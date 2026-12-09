import webbrowser
from threading import Timer
from app import create_app

app = create_app()

if __name__ == "__main__":
    # Open the website automatically in the default browser.
    Timer(1, webbrowser.open, args=("http://127.0.0.1:5000/",)).start()
    app.run(port=5000, use_reloader=False)
