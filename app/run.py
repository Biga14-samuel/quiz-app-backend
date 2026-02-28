"""App entrypoint for running via `flask --app app.run` or `python -m app.run`."""

from dotenv import load_dotenv

from app import create_app

load_dotenv()

app = create_app()


if __name__ == "__main__":
    app.run(debug=True)
