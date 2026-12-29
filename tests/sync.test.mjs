import test from "node:test";
import assert from "node:assert/strict";
import {readFileSync} from "node:fs";

// Replace only the hosted SDK and Deno secret provider. Exercise the real HTTP handler.
const source = readFileSync(new URL("../optional-sync/functions/violetclipSync/entry.js", import.meta.url), "utf8");
const factory = new Function("createClientFromRequest", "Deno",
  source.replace(/^import .*$/m, "").replace("export default async function", "return async function"));

function fixture(secret) {
  let row;
  const storage = {
    async filter() { return row ? [row] : []; },
    async create(data) { row = {...data, id:"fixture"}; },
    async update(id,data) { assert.equal(id,row.id); row = {...row,...data}; }
  };
  const sdk = () => ({asServiceRole:{entities:{VioletClipSnapshot: storage}}});
  const handler = factory(sdk, {env:{get:()=>secret}});
  return (body, headers = {"x-api-key":"test-only"}, query="") =>
    handler(new Request("https://example.org/functions/violetclipSync"+query, {
      method: body ? "POST" : "GET", headers, body: JSON.stringify(body)
    }));
}

test("no snapshot access without a configured secret and matching request header", async()=>{
  assert.equal((await fixture("")()).status,503);
  assert.equal((await fixture("different")()).status,401);
  assert.equal((await fixture("different")({quick_clip:"example"},{})).status,401);
  assert.equal((await fixture("test-only")(undefined,{Authorization:"Bearer test-only"})).status,200);
});
test("mobile quick clips, desktop snapshots and latest-text shortcuts share one shelf", async()=>{
  const request=fixture("test-only");
  assert.equal((await request({quick_clip:"Example", device:"Phone"})).status,200);
  const s={title:"Practice",category:"School",content:"New",updated_at:20};
  await request({pinned_clips:[{item_type:"text",content_text:"Example",content_hash:"local"}],snippets:[s]});
  await request({snippets:[{...s,content:"Old",updated_at:10}]});
  const {payload}=await (await request()).json();
  assert.equal(payload.pinned_clips.length,1);
  assert.deepEqual(payload.snippets,[s]);
  const text=await request(undefined,undefined,"?mode=latest&format=text");
  assert.equal(text.headers.get("Cache-Control"),"no-store");
  assert.equal(await text.text(),"Example");
  assert.equal((await request({snippets:"invalid"})).status,400);
});
test("snapshot entity blocks all direct client operations",()=>{
  const schema=JSON.parse(readFileSync(new URL("../optional-sync/entities/VioletClipSnapshot.jsonc",import.meta.url)));
  assert.deepEqual(schema.rls,{create:false,read:false,update:false,delete:false});
});
