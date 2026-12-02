import os
import uuid
import psycopg
from ._storage import upload_files

DATABASE_URL = os.getenv("NEON_DATABASE_URL")

def persist_run(prompt: str, response: str, files: dict[str, str]) -> str:
    run_id = str(uuid.uuid4())
    file_keys = upload_files(run_id, files) if files else []

    if DATABASE_URL:
        with psycopg.connect(DATABASE_URL) as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO agent_runs (id, prompt, response, artifact_keys)
                    VALUES (%s, %s, %s, %s)
                    """,
                    (run_id, prompt, response, file_keys),
                )
    return run_id