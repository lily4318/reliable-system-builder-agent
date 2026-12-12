// Synthetic diagnostic only: Node 22 node:sqlite, not SQL Server or a production API.
import { DatabaseSync } from 'node:sqlite';

export function openStore(path) {
  const db = new DatabaseSync(path);
  db.exec(`PRAGMA busy_timeout=1000;
    CREATE TABLE IF NOT EXISTS entries (
      domain TEXT NOT NULL CHECK(domain IN ('registration','booking')),
      scope TEXT NOT NULL, request_id TEXT NOT NULL, label TEXT NOT NULL,
      PRIMARY KEY(domain,scope,request_id)
    ) STRICT;`);
  return db;
}

export function submit(db, input) {
  const fields = ['domain','scope','requestId','label'];
  if (!input || typeof input !== 'object' || Array.isArray(input) ||
      Object.keys(input).length !== fields.length ||
      !fields.every(k => Object.hasOwn(input,k)) ||
      !['registration','booking'].includes(input.domain) ||
      ![input.scope,input.requestId].every(v => typeof v === 'string' && /^[A-Za-z0-9_-]{1,32}$/.test(v)) ||
      typeof input.label !== 'string' || !input.label.trim() || input.label.length > 40) {
    return 'invalid';
  }
  const {domain,scope,requestId,label} = input;
  db.exec('BEGIN IMMEDIATE');
  try {
    const row = db.prepare('SELECT label FROM entries WHERE domain=? AND scope=? AND request_id=?')
      .get(domain,scope,requestId);
    let result;
    if (row) result = row.label === label ? 'replay' : 'conflict';
    else {
      db.prepare('INSERT INTO entries(domain,scope,request_id,label) VALUES(?,?,?,?)')
        .run(domain,scope,requestId,label);
      result = 'created';
    }
    db.exec('COMMIT');
    return result;
  } catch (error) {
    db.exec('ROLLBACK');
    throw error;
  }
}

export function snapshot(db) {
  return db.prepare('SELECT domain,scope,request_id,label FROM entries ORDER BY domain,scope,request_id')
    .all().map(r => [r.domain,r.scope,r.request_id,r.label]);
}
