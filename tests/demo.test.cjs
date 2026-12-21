const assert = require('node:assert/strict');
const {test} = require('node:test');
const {parseCatalog,compare} = require('../docs/demo.js');
const {spawnSync} = require('node:child_process');
const sample = [
  [{greet:"Hi {name}",cart:{items:"{{count}} items",total:"%s",extra:"ok"}},{greet:"Merhaba",cart:{items:"{{count}} ürün",total:"%d"},x:"extra"},{}],
  [{a:{"a/b~c":1},b:[true,2],c:"Hello",d:"{name} {name}"},{a:{"a/b~c":false},b:[true],c:" ",d:"{name}"},{}],
  [{a:"Hello",b:{"x":"Missing","y":"Hi {a}"}},{b:{"y":"Merhaba {a}"}},{allow_missing:true}],
  [{x:"%s %d",y:"{{first}} {{last}}"},{x:"%2$d %1$s",y:"{{last}} {{first}}"},{style:"auto"}],
  [{x:"{a}",y:"Hello"},{x:"{b}",y:"",z:true},{style:"none",allow_extra:true,allow_empty:true}],
  [JSON.parse('{"__proto__":{"x":1},"constructor":true}'),JSON.parse('{"__proto__":{"x":false},"constructor":true}'),{}]
];
test("valid JSON objects, escaped characters and BOM",()=>assert.deepEqual(parseCatalog('\uFEFF{"a":[1,true,null,{"x":"\\\""}]}'),{a:[1,true,null,{x:'"'}]}));
test("duplicate decoded keys at any level",()=>assert.throws(()=>parseCatalog('{"x":{"a":1,"\\u0061":2}}'),/Duplicate/));
test("duplicate names in different objects are legal",()=>assert.doesNotThrow(()=>parseCatalog('{"x":{"a":1},"y":{"a":2}}')));
test("invalid JSON and non-object roots",()=>{for(const bad of ['{"a":}','[]','null','"x"','{"a":NaN}'])assert.throws(()=>parseCatalog(bad));});
test("supports the same core comparison cases as Python",()=>{
  const python=spawnSync(process.env.PYTHON||'python',['-c','import sys,json; from catalog_parity.core import compare_catalogs; print(json.dumps([[x.to_dict() for x in compare_catalogs(a,b,**kw)] for a,b,kw in json.load(sys.stdin)]))'],{input:JSON.stringify(sample),encoding:'utf8'});
  assert.equal(python.status,0,python.stderr);
  assert.deepEqual(sample.map(([a,b,o])=>compare(a,b,o)),JSON.parse(python.stdout));
});
