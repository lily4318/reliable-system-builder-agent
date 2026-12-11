// Separate black-box oracle: read raw database rows, not the implementation's snapshot.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { spawnSync } from 'node:child_process';
import { DatabaseSync } from 'node:sqlite';
const moduleUrl = new URL('../examples/rsb-b003-registration.mjs',import.meta.url).href;

test('separate processes and raw database verify full key, replay and rejection', t => {
  const dir = mkdtempSync(join(tmpdir(),'rsb-oracle-'));
  t.after(() => rmSync(dir,{recursive:true,force:true}));
  const path = join(dir,'oracle.sqlite');
  const call = data => {
    const script = `import {openStore,submit} from ${JSON.stringify(moduleUrl)}; const db=openStore(process.argv[1]); try { console.log(submit(db,JSON.parse(process.argv[2]))); } finally { db.close(); }`;
    const run = spawnSync(process.execPath,['--input-type=module','-e',script,path,JSON.stringify(data)],{encoding:'utf8',timeout:5000});
    assert.equal(run.status,0,run.stderr); return run.stdout.trim();
  };
  const base={domain:'registration',scope:'group-7',requestId:'003',label:"O'Neil"};
  assert.equal(call(base),'created');
  assert.equal(call(base),'replay');
  assert.equal(call({...base,label:'different'}),'conflict');
  assert.equal(call({...base,requestId:'004',label:''}),'invalid');
  assert.equal(call({...base,scope:'group-8'}),'created');
  assert.equal(call({...base,domain:'booking'}),'created');
  const db = new DatabaseSync(path,{readOnly:true});
  try {
    const rows=db.prepare('SELECT domain,scope,request_id,label FROM entries ORDER BY domain,scope,request_id').all();
    assert.deepEqual(rows.map(r=>[r.domain,r.scope,r.request_id,r.label]),[
      ['booking','group-7','003',"O'Neil"],['registration','group-7','003',"O'Neil"],['registration','group-8','003',"O'Neil"]]);
    const pk=db.prepare('PRAGMA table_info(entries)').all().filter(r=>r.pk).sort((a,b)=>a.pk-b.pk).map(r=>r.name);
    assert.deepEqual(pk,['domain','scope','request_id']);
    assert.equal(db.prepare('PRAGMA integrity_check').get().integrity_check,'ok');
  } finally { db.close(); }
});
