"""Persistent local history for the application's history page."""
from contextlib import contextmanager
from datetime import datetime
import json
from pathlib import Path
import sqlite3
from uuid import uuid4

from .core import ROOT,export_zip


class HistoryStore:
    def __init__(self,path=None):
        self.path=Path(path) if path is not None else ROOT/'history'/'records.sqlite3'

    @contextmanager
    def _connection(self):
        self.path.parent.mkdir(parents=True,exist_ok=True)
        db=sqlite3.connect(self.path,timeout=10)
        try:
            db.execute('''CREATE TABLE IF NOT EXISTS records (
                id TEXT PRIMARY KEY, created_at TEXT NOT NULL,
                source TEXT NOT NULL, metadata TEXT NOT NULL, archive BLOB NOT NULL)''')
            with db:yield db
        finally:db.close()

    def save(self,images,record,source):
        identifier=uuid4().hex
        created_at=datetime.now().astimezone().isoformat(timespec='microseconds')
        snapshot=dict(record)
        snapshot['history']={'id':identifier,'created_at':created_at,'source':source}
        archive=export_zip(images,snapshot)
        with self._connection() as db:
            db.execute('INSERT INTO records VALUES (?,?,?,?,?)',
                       (identifier,created_at,source,json.dumps(snapshot,ensure_ascii=False),archive))
        return identifier

    def list_records(self):
        with self._connection() as db:
            rows=db.execute('SELECT id,created_at,source,metadata FROM records ORDER BY created_at DESC,id DESC').fetchall()
        return [{'id':r[0],'created_at':r[1],'source':r[2],'metadata':json.loads(r[3])} for r in rows]

    def get(self,identifier):
        with self._connection() as db:
            row=db.execute('SELECT archive FROM records WHERE id=?',(identifier,)).fetchone()
        return bytes(row[0]) if row else None

    def delete(self,identifier):
        with self._connection() as db:
            return db.execute('DELETE FROM records WHERE id=?',(identifier,)).rowcount==1
