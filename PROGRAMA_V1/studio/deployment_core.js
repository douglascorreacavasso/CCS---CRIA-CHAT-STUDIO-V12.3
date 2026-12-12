(()=>{'use strict';
const catalog=[
 ['n8n','Sustainable Use / acordo comercial','https://docs.n8n.io/sustainable-use-license/','https://docs.n8n.io/hosting/installation/docker/','Gerenciador existente CCS. Licença comercial deve ser confirmada.'],
 ['Node-RED','Apache-2.0 (núcleo)','https://nodered.org/about/license/','https://nodered.org/docs/getting-started/docker','Gerenciador local CCS; revisar dependências e NOTICE.'],
 ['Activepieces','MIT (núcleo CE); outros componentes sob termos próprios','https://github.com/activepieces/activepieces/blob/main/LICENSE','https://www.activepieces.com/docs/install/overview','Instalação oficial orientada; não empacotar enterprise sem direito.'],
 ['Dify','Licença própria baseada em Apache 2.0, com condições adicionais','https://github.com/langgenius/dify/blob/main/LICENSE','https://docs.dify.ai/','Instalação oficial orientada. Verificar condições comerciais, marca e multi-tenant.'],
 ['Flowise','Conferir licença da edição e versão','https://github.com/FlowiseAI/Flowise','https://docs.flowiseai.com/','Instalação oficial orientada.'],
 ['Langflow','Conferir licença da edição e versão','https://github.com/langflow-ai/langflow','https://docs.langflow.org/','Instalação oficial orientada.'],
 ['Make','Termos do serviço','https://www.make.com/en/terms-and-conditions','https://help.make.com/','Serviço externo; não redistribuir runtime.'],
 ['Zapier','Termos do serviço','https://zapier.com/legal/terms-of-service','https://help.zapier.com/','Serviço externo; verificar plano.']
];
const checks=['Licença da versão e edição verificada','Dependências e avisos legais revisados','Direito de redistribuição comercial confirmado','Marca e direitos dos dados revisados','Hash do pacote e origem conferidos','Teste em ambiente isolado concluído','Backup e reversão verificados','Critérios de aceite e suporte definidos'];
function record(v){if(!v||!catalog.some(x=>x[0]===v.platform))throw Error('Plataforma não reconhecida.');if(typeof v.version!=='string'||!v.version.trim()||v.version.length>100||typeof v.sha256!=='string'||(v.sha256!==''&&!/^[a-f0-9]{64}$/i.test(v.sha256)))throw Error('Versão ou SHA-256 inválido.');if(!Array.isArray(v.checks)||v.checks.length!==checks.length||v.checks.some(x=>typeof x!=='boolean'))throw Error('Checklist inválido.');const p=catalog.find(x=>x[0]===v.platform);return {format:'ccs.deployment.review',version:1,platform:p[0],componentVersion:v.version.trim(),sha256:v.sha256.toLowerCase()||null,licenseReference:p[2],declaredLicense:p[1],checks:checks.map((label,i)=>({label,reviewed:v.checks[i]})),reviewStatus:v.checks.every(Boolean)&&v.sha256?'revisao-declarada-pelo-operador':'incompleto',certified:false,redistributionAuthorizedByCCS:false,note:'Registro manual; não comprova licença, hash do arquivo ou homologação. Não é SBOM completo.'}}
const A={catalog,checks,record};if(typeof module!=='undefined')module.exports=A;else window.CCSDeployment=A;
})();
