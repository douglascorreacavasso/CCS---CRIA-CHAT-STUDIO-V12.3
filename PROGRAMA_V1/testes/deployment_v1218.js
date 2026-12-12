'use strict';
const D=require('../studio/deployment_core.js'),assert=require('node:assert/strict');let count=0;
const check=(v)=>{assert.ok(v);count++};const bad=f=>{assert.throws(f);count++};
for(const p of D.catalog){for(let i=0;i<256;i++){const checks=D.checks.map((_,j)=>Boolean(i&(1<<j))),r=D.record({platform:p[0],version:'teste',sha256:'a'.repeat(64),checks});check(r.reviewStatus===(i===255?'revisao-declarada-pelo-operador':'incompleto'));check(r.certified===false&&r.redistributionAuthorizedByCCS===false);}}
const v={platform:'Node-RED',version:'4.0.0',sha256:'',checks:D.checks.map(()=>true)};check(D.record(v).reviewStatus==='incompleto');for(const k of [{platform:'unknown'},{sha256:'abc'},{version:''},{checks:[]},{checks:D.checks.map(()=>1)}])bad(()=>D.record({...v,...k}));console.log(count+' verificações JS aprovadas');
