
import threading
import webview

from werkzeug.serving import make_server
from app import app


if __name__ == "__main__":

    # Start Flask server
    server = make_server("127.0.0.1", 5000, app)

    server_thread = threading.Thread(
        target=server.serve_forever,
        daemon=True
    )

    server_thread.start()

    try:
        # Create desktop application window
        webview.create_window(
            title="My To-Do App",
            url="http://127.0.0.1:5000",
            width=1100,
            height=750,
            min_size=(800, 600),
        )

        webview.start()

    finally:
        server.shutdown()
        server_thread.join()
