import logging
from pathlib import Path

app_log = Path(__file__).parent.resolve()/"logs"/"app.log"
app_log.parent.mkdir(exist_ok=True, parents=True)

logger = logging.getLogger("app")

logger.setLevel("INFO")
logger.propagate = False

log_format = logging.Formatter(
    "%(asctime)s - [%(levelname)s] - %(name)s: %(message)s",
    datefmt="%Y-%m-%d:%H:%M:%S"
)

if not logger.handlers:
    stream_handler = logging.StreamHandler()
    stream_handler.setFormatter(log_format)
    logger.addHandler(stream_handler)

    file_handler = logging.FileHandler(
        encoding="utf-8",
        mode="a",
        filename=app_log
    )
    file_handler.setFormatter(log_format)
    logger.addHandler(file_handler)

