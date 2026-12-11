import { test } from 'node:test';
import assert from 'node:assert/strict';
import { mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { openStore, submit, snapshot } from '../examples/rsb-b003-registration.mjs';

const entry = {domain:'registration',scope:'event1',requestId:'r1',label:'original'};
function fixture(t) {
  const dir = mkdtempSync(join(tmpdir(),'rsb-b003-'));
  const path = join(dir,'isolated.sqlite');
  const dbs = [];
  t.after(() => { for (const db of dbs) if (db.isOpen) db.close(); rmSync(dir,{recursive:true,force:true}); });
  const open = () => { const db = openStore(path); dbs.push(db); return db; };
  return {open};
}
test('valid registration commits exact row', t => {
  const {open} = fixture(t); const db = open();
  assert.equal(submit(db,entry),'created');
  assert.deepEqual(snapshot(open()),[['registration','event1','r1','original']]);
});
test('invalid and unexpected inputs leave original unchanged', t => {
  const {open} = fixture(t); const db = open(); submit(db,entry);
  for (const input of [null, {...entry,label:''}, {...entry,label:' '.repeat(3)}, {...entry,label:'a'.repeat(41)}, {...entry,scope:'bad space'}, {...entry,requestId:42}, {...entry,domain:'other'}, {...entry,extra:1}])
    assert.equal(submit(db,input),'invalid');
  assert.deepEqual(snapshot(open()),[['registration','event1','r1','original']]);
});
test('committed replay across closed and new connection', t => {
  const {open} = fixture(t); const db = open(); submit(db,entry); db.close();
  assert.equal(submit(open(),entry),'replay');
  assert.deepEqual(snapshot(open()),[['registration','event1','r1','original']]);
});
test('changed payload under same key is conflict, not overwrite', t => {
  const {open} = fixture(t); submit(open(),entry);
  assert.equal(submit(open(),{...entry,label:'changed'}),'conflict');
  assert.deepEqual(snapshot(open()),[['registration','event1','r1','original']]);
});
test('same request identifier under a different scope is legal', t => {
  const {open} = fixture(t); submit(open(),entry);
  assert.equal(submit(open(),{...entry,scope:'event2'}),'created');
  assert.deepEqual(snapshot(open()),[['registration','event1','r1','original'],['registration','event2','r1','original']]);
});
test('transfer to booking: replay, conflict, and domain separation', t => {
  const {open} = fixture(t); const db = open(); submit(db,entry);
  const booking = {...entry,domain:'booking',label:'slot A'};
  assert.equal(submit(db,booking),'created');
  assert.equal(submit(open(),booking),'replay');
  assert.equal(submit(open(),{...booking,label:'slot B'}),'conflict');
  assert.deepEqual(snapshot(open()),[['booking','event1','r1','slot A'],['registration','event1','r1','original']]);
});
test('native failure rolls back, original remains, next transaction works', t => {
  const {open} = fixture(t); const db = open(); submit(db,entry);
  db.exec("CREATE TRIGGER reject_test BEFORE INSERT ON entries WHEN NEW.label='fail' BEGIN SELECT RAISE(ABORT,'synthetic failure'); END;");
  assert.throws(() => submit(db,{...entry,requestId:'r2',label:'fail'}), /synthetic failure/);
  assert.deepEqual(snapshot(open()),[['registration','event1','r1','original']]);
  assert.equal(submit(db,{...entry,requestId:'r2'}),'created');
  assert.equal(snapshot(open()).length,2);
});
