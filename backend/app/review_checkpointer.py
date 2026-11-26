"""
Persistent SQLite checkpointer lifecycle.

Call open_checkpointer() once during FastAPI lifespan/startup and retain
the returned context manager's saver for the entire application lifetime.
"""
from pathlib import Path
from langgraph.checkpoint.sqlite import SqliteSaver


def open_checkpointer(database_path: str = "../data/langgraph_checkpoints.sqlite"):
    path = Path(database_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    # SqliteSaver.from_conn_string returns a context manager. Enter it and keep
    # it open until application shutdown; do not create one saver per request.
    return SqliteSaver.from_conn_string(str(path))
