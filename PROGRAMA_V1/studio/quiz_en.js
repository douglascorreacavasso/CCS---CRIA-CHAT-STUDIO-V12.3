/* Explicit quiz translations. Original IDs and answer keys are retained; changed source falls back to Portuguese. */
(()=>{'use strict';
const rows=[
  {
    "id": 0,
    "source": "6be7dcd9",
    "text": [
      "Getting started",
      "Create or open a customer project before building a chatbot.",
      "Where do you start a new project?",
      [
        "Home",
        "Export",
        "Estimate",
        "Training"
      ]
    ]
  },
  {
    "id": 1,
    "source": "a788f7a5",
    "text": [
      "Registration",
      "Use the customer's business information. Use sample data during lessons.",
      "What content should be analyzed?",
      [
        "Personal password",
        "Fictitious business data",
        "System files",
        "Payment key"
      ]
    ]
  },
  {
    "id": 2,
    "source": "34fb0ac4",
    "text": [
      "Review",
      "Review extracted data before saving the company.",
      "A product price is incorrect. What should you do?",
      [
        "Correct it before saving",
        "Ignore it",
        "Export",
        "Delete the program"
      ]
    ]
  },
  {
    "id": 3,
    "source": "30232b98",
    "text": [
      "Flow",
      "A recognized expression leads the engine to the corresponding response.",
      "What activates an intent?",
      [
        "Button color",
        "Trigger",
        "Icon",
        "Graphical position"
      ]
    ]
  },
  {
    "id": 4,
    "source": "6b3da851",
    "text": [
      "Simulation",
      "Simulation uses the chatbot engine to check responses.",
      "Which tool lets you talk to the test bot?",
      [
        "Simulate",
        "Finance",
        "Backup",
        "Estimate"
      ]
    ]
  },
  {
    "id": 5,
    "source": "128aacb3",
    "text": [
      "Training",
      "Customer-specific learning belongs to the current customer.",
      "Where should a learned phrase initially be stored?",
      [
        "All customers",
        "Current customer",
        "Another customer",
        "Public website"
      ]
    ]
  },
  {
    "id": 6,
    "source": "375b5d58",
    "text": [
      "Tests",
      "Configuration changes can invalidate previous tests.",
      "What should you do after changing the chatbot?",
      [
        "Run new tests",
        "Ignore it",
        "Delete all customers",
        "Publish without testing"
      ]
    ]
  },
  {
    "id": 7,
    "source": "a442e844",
    "text": [
      "Export",
      "Experimental packages require validation in the target environment.",
      "Does generating a package mean it has been validated?",
      [
        "Yes",
        "No",
        "Only if it is large",
        "Only if it has a logo"
      ]
    ]
  },
  {
    "id": 8,
    "source": "565e9233",
    "text": [
      "What is a chatbot?",
      "A chatbot operates within reliable data and defined limits.",
      "What is a specialized chatbot?",
      [
        "A robot that knows everything",
        "A digital assistant limited to available knowledge and rules",
        "A social network",
        "A system that always replaces people"
      ]
    ]
  },
  {
    "id": 9,
    "source": "f45a0061",
    "text": [
      "Why does a business need digital customer service?",
      "Measure indicators before and after; do not promise guaranteed results.",
      "Which benefit can be measured?",
      [
        "Guaranteed doubling of sales",
        "Elimination of all human work",
        "Response time and number of questions resolved",
        "Certain profit in any business"
      ]
    ]
  },
  {
    "id": 10,
    "source": "3fc2fd0b",
    "text": [
      "Rule-based chat, intelligence and human support",
      "Never invent business facts.",
      "What should you do when information is unconfirmed?",
      [
        "Invent an approximate value",
        "Promise now and correct later",
        "Copy another company's data",
        "Explain the limitation and offer a safe next step"
      ]
    ]
  },
  {
    "id": 11,
    "source": "3b36ff96",
    "text": [
      "What is a conversation flow?",
      "The next action must be clear.",
      "After offering the catalog, the flow should…",
      [
        "Show real items and choices",
        "Wait without offering anything",
        "Repeat the greeting",
        "End the conversation"
      ]
    ]
  },
  {
    "id": 12,
    "source": "7b7cff78",
    "text": [
      "Turn an abrupt reply into a conversation",
      "Useful replies combine information with a next step.",
      "Which reply helps when a user asks about products?",
      [
        "Wait",
        "Browse registered products and choose one for details",
        "I don't understand",
        "Type correctly"
      ]
    ]
  },
  {
    "id": 13,
    "source": "be30781f",
    "text": [
      "Build a chatbot from company data",
      "Review is the approval gate for registration.",
      "On which screen do you confirm extracted data?",
      [
        "Estimate",
        "Installations",
        "Review data",
        "Help"
      ]
    ]
  },
  {
    "id": 14,
    "source": "273dcad9",
    "text": [
      "Test, correct and publish responsibly",
      "Changes can invalidate previous results.",
      "After changing the flow, what is the next step?",
      [
        "Publish immediately",
        "Delete the history",
        "Ignore the tests",
        "Rerun tests and verify the package"
      ]
    ]
  },
  {
    "id": 15,
    "source": "669a5386",
    "text": [
      "Discover the opportunity before selling",
      "Diagnose first, propose later. Adapted SPIN technique.",
      "What should the first approach be?",
      [
        "Investigate customer service and business needs",
        "Send a contract without talking",
        "Claim the competitor is better",
        "Promise savings without measurement"
      ]
    ]
  },
  {
    "id": 16,
    "source": "8af31546",
    "text": [
      "Calculate potential return",
      "Use stated estimates and confirm by measurement.",
      "The return calculation should use…",
      [
        "Total revenue only",
        "Actual data and costs or explicit assumptions",
        "A guaranteed percentage",
        "Another company's figures"
      ]
    ]
  },
  {
    "id": 17,
    "source": "b9bc0f3e",
    "text": [
      "Demonstrate before and after",
      "Demonstrate value and limitations.",
      "An effective demonstration should…",
      [
        "Hide the limitations",
        "Show only the technical flowchart",
        "Show a real task and what happens if the bot does not know",
        "Use another customer's private data"
      ]
    ]
  },
  {
    "id": 18,
    "source": "61b3bd15",
    "text": [
      "Benefits by type of business",
      "Adapt the scope to the risks and industry.",
      "Which offering is more appropriate for a clinic?",
      [
        "Guaranteed automatic diagnosis",
        "Promise appointments without a schedule",
        "Replace the healthcare professional",
        "Provide hours and document guidance and refer clinical cases"
      ]
    ]
  },
  {
    "id": 19,
    "source": "882245a0",
    "text": [
      "Answer objections without pressure",
      "Clarify objections and respect the decision.",
      "A customer says the bot is expensive. How should you respond?",
      [
        "Investigate the constraint and consider a suitable pilot",
        "Invent a discount with a fake deadline",
        "Insist until they accept",
        "Guarantee profit"
      ]
    ]
  },
  {
    "id": 20,
    "source": "20c302d0",
    "text": [
      "Build a clear commercial proposal",
      "Separate costs and describe dependencies.",
      "What should be listed separately?",
      [
        "Only the final price",
        "Development, maintenance and third-party costs",
        "Only the monthly fee",
        "Unauthorized discounts"
      ]
    ]
  },
  {
    "id": 21,
    "source": "ca415117",
    "text": [
      "Present, agree on the next step and follow up",
      "Agree on a clear, voluntary commitment.",
      "Which closing approach is most appropriate?",
      [
        "Create false urgency",
        "Insist daily",
        "Agree on a next step and respect the choice",
        "Hide costs"
      ]
    ]
  },
  {
    "id": 22,
    "source": "4d18a8c1",
    "text": [
      "Privacy, transparency and trust",
      "Never request secrets in an ordinary conversation.",
      "Which data should never be requested to identify a customer?",
      [
        "Order number when needed",
        "Name when needed",
        "Authorized contact information",
        "Personal password"
      ]
    ]
  },
  {
    "id": 23,
    "source": "99301fec",
    "text": [
      "Track results and improve with evidence",
      "Evaluate actual impact, not just volume.",
      "Which is a responsible evaluation?",
      [
        "Compare quality, cost and outcome indicators",
        "Count only messages sent",
        "Assume every request was resolved",
        "Ignore complaints"
      ]
    ]
  },
  {
    "id": 24,
    "source": "1ec93ecf",
    "text": [
      "Choose an automation platform",
      "Use the native format.",
      "Which file can be imported into n8n?",
      [
        "Any Markdown guide",
        "n8n workflow JSON",
        "An MP4",
        "A token"
      ]
    ]
  },
  {
    "id": 25,
    "source": "f15fa0fa",
    "text": [
      "Install and connect local n8n",
      "Stopping does not remove the volume.",
      "Which action preserves data?",
      [
        "Delete the volume",
        "Stop only the CCS instance",
        "Force an update",
        "Publish without testing"
      ]
    ]
  },
  {
    "id": 26,
    "source": "0286713b",
    "text": [
      "Credentials, weather and validation",
      "Secrets are not exported.",
      "Where does the API key belong?",
      [
        "Public README",
        "Customer message",
        "Platform credentials",
        "Chart"
      ]
    ]
  },
  {
    "id": 27,
    "source": "efe4957a",
    "text": [
      "Interchange without losing the project",
      "Preserve the original and validate the result.",
      "What preserves the original logic?",
      [
        "Execute unknown code",
        "Re-export in the same format and test",
        "Ignore warnings",
        "Delete nodes"
      ]
    ]
  },
  {
    "id": 28,
    "source": "e0a266c1",
    "text": [
      "International channels and modern websites",
      "Do not expose secrets in the frontend.",
      "Where should credentials be stored?",
      [
        "Public HTML",
        "CSS",
        "Authorized server or vault",
        "Message"
      ]
    ]
  },
  {
    "id": 29,
    "source": "8fcd4736",
    "text": [
      "Licenses, services and responsible revenue",
      "Each component retains its own conditions.",
      "What must be checked before redistribution?",
      [
        "Only the name",
        "Only the extension",
        "Licenses, notices, dependencies and rights",
        "Nothing"
      ]
    ]
  },
  {
    "id": 30,
    "source": "f4fbe061",
    "text": [
      "Edit portable flows without code",
      "Validate every change before exporting.",
      "What should you do after editing an option?",
      [
        "Publish without testing",
        "Validate the structure and simulate",
        "Delete the customer",
        "Paste a token into the flow"
      ]
    ]
  },
  {
    "id": 31,
    "source": "b42b2f69",
    "text": [
      "Simulate international channels safely",
      "Isolation prevents one conversation from using another conversation's state.",
      "Why separate user sessions?",
      [
        "Mix responses",
        "Send tokens",
        "Avoid mixing conversation states",
        "Ignore consent"
      ]
    ]
  },
  {
    "id": 32,
    "source": "0cb0812e",
    "text": [
      "Import and review projects from other platforms",
      "Do not invent equivalence between tools.",
      "What does an unmapped node mean?",
      [
        "Already converted",
        "Needs review and a specific adapter",
        "Can always be deleted",
        "Has a guaranteed commercial license"
      ]
    ]
  },
  {
    "id": 33,
    "source": "4ba5ae1f",
    "text": [
      "Diagnose dependencies and protect files",
      "A valid format does not guarantee equivalent execution.",
      "When is conversion considered validated?",
      [
        "When the JSON opens",
        "When there are no warnings",
        "After testing target behavior and validating losses",
        "When the filename changes"
      ]
    ]
  },
  {
    "id": 34,
    "source": "df251b2f",
    "text": [
      "Interpret OpenAPI contracts and create queries",
      "Write operations and complex authentication are outside the supported subset.",
      "Which operation can be compiled in this version?",
      [
        "DELETE customers",
        "POST payment",
        "Compatible simple GET",
        "Any OAuth"
      ]
    ]
  },
  {
    "id": 35,
    "source": "00a5360f",
    "text": [
      "Simulate responses and validate webhooks",
      "Real testing and network controls are essential.",
      "What is required before executing the workflow?",
      [
        "Publish any URL",
        "Put a key in the JSON",
        "Ignore DNS and permissions",
        "Authorize the source, configure authentication and test"
      ]
    ]
  },
  {
    "id": 36,
    "source": "f94de6ac",
    "text": [
      "Publish chats on websites and PWAs",
      "The widget must not contain credentials.",
      "Where should private credentials be stored?",
      [
        "In public JavaScript",
        "On the authorized server",
        "In CSS",
        "In HTML"
      ]
    ]
  },
  {
    "id": 37,
    "source": "baafaca9",
    "text": [
      "Deliver chat to CMS platforms and customers",
      "Test and validate the target environment.",
      "What should you do before delivering to a customer?",
      [
        "Ignore the theme",
        "Publish without testing",
        "Validate the environment and review public data",
        "Send secrets"
      ]
    ]
  },
  {
    "id": 38,
    "source": "75cfc6be",
    "text": [
      "Deploy and diagnose local runtimes",
      "Do not replace unrelated installations.",
      "What should you do if a port is occupied?",
      [
        "Delete the service",
        "Stop and investigate",
        "Expose it on the internet",
        "Ignore it"
      ]
    ]
  },
  {
    "id": 39,
    "source": "359e540f",
    "text": [
      "Prepare a licensed and traceable delivery",
      "Keep independent evidence and confirm rights.",
      "What does the CCS record prove?",
      [
        "Automatic license",
        "Official certification",
        "Only the review declared by the operator",
        "Validation of any version"
      ]
    ]
  },
  {
    "id": 40,
    "source": "967c0632",
    "text": [
      "Build solutions for specific professions",
      "Validate information, scope and target.",
      "What should you do before delivering a template?",
      [
        "Publish examples as facts",
        "Review data and test with the customer",
        "Paste a password",
        "Promise income"
      ]
    ]
  },
  {
    "id": 41,
    "source": "358d5c6d",
    "text": [
      "Estimate costs and prepare a commercial proposal",
      "Consult accounting guidance and actual conditions.",
      "What does the percentage reserve represent?",
      [
        "Tax calculated by law",
        "Guaranteed profit",
        "Estimate provided by the operator",
        "Official platform fee"
      ]
    ]
  },
  {
    "id": 42,
    "source": "9766869c",
    "text": [
      "Practical missions: build and correct dialogues",
      "Local assessment is formative.",
      "What does completing a mission prove?",
      [
        "Commercial contract",
        "Local criteria met",
        "Validation in every channel",
        "Professional certification"
      ]
    ]
  },
  {
    "id": 43,
    "source": "159582d6",
    "text": [
      "Practical missions: APIs and budgeting",
      "The simulator makes no external calls.",
      "How does the Academy simulate an API?",
      [
        "Using real credentials",
        "Executing payments",
        "With fictitious responses and no network calls",
        "Publishing a webhook"
      ]
    ]
  }
];
const ui=Object.freeze({
  "ACADEMIA CRIA CHAT": "CRIA CHAT ACADEMY",
  "Aprenda no seu ritmo": "Learn at your own pace",
  "Fechar academia": "Close Academy",
  "FORMAÇÃO · DO ZERO AO PRIMEIRO CLIENTE": "TRAINING · FROM ZERO TO YOUR FIRST CUSTOMER",
  "Aprenda a criar, testar e vender chatbots.": "Learn to build, test and sell chatbots.",
  "Não precisa saber programação. Comece pelo conceito, pratique com uma empresa fictícia e aprenda a apresentar uma solução com benefícios mensuráveis.": "No programming knowledge required. Start with the concept, practice with a fictitious company and learn to present a solution with measurable benefits.",
  "Formação para iniciantes": "Beginner course",
  "Tutorial guiado": "Guided tutorial",
  "Quiz de conhecimentos": "Knowledge quiz",
  "Apresentação para empresas": "Business presentation",
  "Começar formação": "Start course",
  "Iniciar tutorial": "Start tutorial",
  "Iniciar quiz": "Start quiz",
  "Apresentar ao cliente": "Present to the customer",
  "Pular e usar o programa": "Skip and use the program",
  "← Escolher percurso": "← Choose a learning path",
  "← Anterior": "← Previous",
  "Pular etapa": "Skip step",
  "Fechar": "Close",
  "Escolha uma das quatro opções abaixo.": "Choose one of the four options below.",
  "Responder": "Answer",
  "Concluir quiz": "Finish quiz",
  "Próxima pergunta →": "Next question →",
  "Progresso do percurso": "Learning path progress",
  "Não foi possível salvar: ": "Could not save: ",
  "✓ Resposta correta! ": "✓ Correct answer! ",
  "Ainda não. ": "Not yet. ",
  " Escolha outra opção.": " Choose another option.",
  "APRESENTAÇÃO PARA EMPRESAS": "BUSINESS PRESENTATION",
  "Por que isso importa": "Why this matters",
  "Como funciona": "How it works",
  "Passo a passo": "Step by step",
  "EXEMPLO DE CONVERSA": "CONVERSATION EXAMPLE",
  "✓ Aula concluída": "✓ Lesson completed",
  "Concluir aula · +50 XP": "Complete lesson · +50 XP",
  "Finalizar percurso": "Finish learning path",
  "Próximo →": "Next →",
  "Reiniciar": "Restart",
  "Atendimento digital para empresas": "Digital customer service for businesses",
  "Calculadora de potencial mensal": "Monthly potential calculator",
  "Exemplo fictício. Ajuste com dados do negócio. Não representa economia garantida.": "Fictitious example. Adjust using business data. Savings are not guaranteed.",
  "Dúvidas repetitivas por mês": "Repeated questions per month",
  "Percentual automatizável (%)": "Automatable percentage (%)",
  "Minutos poupados por dúvida": "Minutes saved per question",
  "Custo-hora (R$)": "Hourly cost (BRL)",
  "Custo mensal total (R$)": "Total monthly cost (BRL)",
  "Investimento inicial (R$)": "Initial investment (BRL)",
  "Revise os valores: use números dentro dos limites informados.": "Review values: use numbers within the stated limits.",
  "Horas liberadas": "Hours freed",
  "Valor da capacidade": "Capacity value",
  "Valor líquido estimado": "Estimated net value",
  "Retorno estimado": "Estimated payback",
  "Sem retorno positivo": "No positive return",
  "Veja a diferença na prática": "See the difference in practice",
  "ATENDIMENTO GUIADO · EXEMPLO FICTÍCIO": "GUIDED SERVICE · FICTITIOUS EXAMPLE",
  "ATENDIMENTO SEM CONTEXTO · EXEMPLO FICTÍCIO": "SERVICE WITHOUT CONTEXT · FICTITIOUS EXAMPLE",
  "Quero conhecer os produtos.": "I want to learn about the products.",
  "Claro! Temos lâmpada smart (R$ 69,90), teclado (R$ 349,90) e hub USB-C (R$ 189,50). Qual item deseja consultar?": "Of course! We have a smart bulb (BRL 69.90), a keyboard (BRL 349.90) and a USB-C hub (BRL 189.50). Which item would you like to check?",
  "Aguarde informações.": "Wait for information.",
  "Teclado. E a garantia?": "Keyboard. What about the warranty?",
  "O teclado do exemplo tem 24 meses de garantia. Quer conferir as especificações?": "The sample keyboard has a 24-month warranty. Would you like to check the specifications?",
  "O consumidor não recebeu opções para avançar.": "The customer was not given options to continue.",
  "Antes": "Before",
  "Depois": "After",
  "Roteiro de conversa com o empresário": "Business owner conversation script",
  "Roteiro editável": "Editable script",
  "Adapte a mensagem ao setor e à situação.": "Adapt the message to the industry and situation.",
  "Copiar roteiro": "Copy script",
  "Roteiro copiado.": "Script copied.",
  "Texto selecionado. Pressione Ctrl+C para copiar.": "Text selected. Press Ctrl+C to copy.",
  "Cria Chat · ambiente de prática": "Cria Chat · practice environment",
  "Dados fictícios · Bella Massa": "Fictitious data · Bella Massa",
  "Etapa demonstrada. Você pode avançar.": "Step demonstrated. You can continue.",
  "Bella Massa · projeto de exemplo": "Bella Massa · sample project",
  "Ficha de cadastro aberta no próximo passo.": "Registration form opens in the next step.",
  "Nome da empresa (opcional)": "Company name (optional)",
  "Pizzaria Bella Massa": "Bella Massa Pizzeria",
  "Tipo": "Type",
  "Atendimento": "Customer service",
  "Vendas": "Sales",
  "Fonte de exemplo": "Sample source",
  "Folder.png (OCR)": "Flyer.png (OCR)",
  "Cardápio.pdf": "Menu.pdf",
  "Catálogo.xlsx": "Catalog.xlsx",
  "Apresentação.pptx": "Presentation.pptx",
  "Informações.docx": "Information.docx",
  "Texto do cliente": "Customer text",
  "Dados extraídos: empresa, produto, preço e horário. Fonte fictícia: revise o texto e os dados não identificados.": "Extracted data: company, product, price and hours. Fictitious source: review text and unidentified data.",
  "Empresa": "Company",
  "Preço da pizza média": "Medium pizza price",
  "Dado faltante: prazo de garantia": "Missing data: warranty period",
  "30 dias": "30 days",
  "Rótulo genérico a ensinar": "Generic label to teach",
  "Prazo de garantia": "Warranty period",
  "No programa real: reanalisar fontes, marcar pendências, confirmar e salvar.": "In the real program: reanalyze sources, flag pending items, confirm and save.",
  "Cadastro fictício confirmado.": "Fictitious registration confirmed.",
  "Resposta": "Response",
  "Funcionamos das 18h às 23h.": "We are open from 6 p.m. to 11 p.m.",
  "Gatilhos": "Triggers",
  "horário, expediente": "hours, opening times",
  "Destino do bloco Início": "Start block destination",
  "Horários": "Hours",
  "Produtos": "Products",
  "Contato": "Contact",
  "▣ Início → ▣ Horários → ▣ Encerrar": "▣ Start → ▣ Hours → ▣ End",
  "No diagrama real, arraste os blocos, conecte e simule antes de salvar.": "In the real diagram, drag blocks, connect and simulate before saving.",
  "Resposta e gatilhos guardados no exemplo.": "Response and triggers saved in the example.",
  "Olá! Como posso ajudar?": "Hello! How can I help?",
  "Qual o horário?": "What are your hours?",
  "Gravação: Iniciar gravação → conversar → Parar e exportar (MP4 quando suportado).": "Recording: Start recording → chat → Stop and export (MP4 when supported).",
  "Resposta demonstrativa: Funcionamos das 18h às 23h.": "Sample response: We are open from 6 p.m. to 11 p.m.",
  "Frase ensinada": "Training phrase",
  "Qual o expediente?": "What are your opening hours?",
  "Horário": "Hours",
  "Endereço": "Address",
  "Modalidade": "Mode",
  "Frase individual": "Individual phrase",
  "Variações em lote": "Batch variations",
  "Pergunta e resposta": "Question and answer",
  "Treinamento por perfis": "Profile-based training",
  "Associação fictícia: expressão → Horário.": "Fictitious association: expression → Hours.",
  "Família de cenário": "Scenario family",
  "Produto inexistente": "Nonexistent product",
  "Desconto indevido": "Unauthorized discount",
  "Finalização sem autorização": "Completion without authorization",
  "Cenário: perguntar o horário → intenção esperada: Horário": "Scenario: ask about hours → expected intent: Hours",
  "Na ferramenta real, baixe o relatório e revise sugestões antes de aplicar.": "In the real tool, download the report and review suggestions before applying.",
  "Exemplo: 1 de 1 provas aprovadas. Isso não é homologação comercial.": "Example: 1 of 1 tests passed. This is not commercial validation.",
  "Destino": "Destination",
  "Site": "Website",
  "Nome exato": "Exact name",
  "Exemplo: pacote de teste gerado. Nenhum arquivo real foi criado.": "Example: test package generated. No real file was created.",
  "bella-site.zip · versão de demonstração": "bella-site.zip · demo version",
  "Custos (R$)": "Costs (BRL)",
  "Acréscimo (%)": "Markup (%)",
  "Manual Bella Massa · atendimento, configuração e uso": "Bella Massa manual · service, setup and use",
  "Exercício de frases": "Phrase exercise",
  "Expediente → Horário": "Opening times → Hours",
  "Onde fica → Endereço": "Where is it → Address",
  "Dados locais · pasta de dados do Studio": "Local data · Studio data folder",
  "Tabela de custos: Central V12": "Cost table: V12 Center",
  "Cliente → Conferir → Fluxo → Simular → Treino → Provas → Exportar": "Customer → Review → Flow → Simulate → Training → Tests → Export",
  "Revisão": "Revision",
  "1 · Cadastro inicial": "1 · Initial registration",
  "2 · Nova resposta": "2 · New response",
  "Exemplo: revisão 2 alterou uma resposta. A restauração exige novas provas.": "Example: revision 2 changed a response. Restoring requires new tests.",
  "Atual: 8/10 · Candidato: 9/10 (exemplo)": "Current: 8/10 · Candidate: 9/10 (example)",
  "Compare acertos e regressões antes de aprovar.": "Compare successes and regressions before approval.",
  "Segmento": "Industry",
  "Pizzaria": "Pizzeria",
  "Cafeteria": "Coffee shop",
  "Entrevista de exemplo: quais produtos ou serviços a empresa oferece?": "Sample interview: which products or services does the company offer?",
  "Início → Menu → Encerramento": "Start → Menu → End",
  "Destino do Menu": "Menu destination",
  "Encerramento": "End",
  "Informações": "Information",
  "Backup de Bella Massa · configuração, conhecimentos e cenários": "Bella Massa backup · configuration, knowledge and scenarios",
  "Ferramenta": "Tool",
  "Backup integral": "Full backup",
  "Cofre": "Vault",
  "Conectores": "Connectors",
  "Tabela de custos": "Cost table",
  "O backup integral reúne dados, financeiro e exportações; guarde a cópia em local seguro.": "Full backup includes data, finances and exports; keep the copy in a safe place.",
  "Revise os dados do exemplo e tente novamente.": "Review the sample data and try again.",
  "Ver esta ferramenta no programa real ↗": "View this tool in the real program ↗",
  "Concluir tutorial": "Finish tutorial",
  "Próxima ferramenta →": "Next tool →",
  "Sua tarefa: ": "Your task: "
});
function signature(value){let h=2166136261;for(const c of JSON.stringify(value))h=Math.imul(h^c.charCodeAt(0),16777619);return(h>>>0).toString(16).padStart(8,'0')}
function lesson(original){const row=rows[original[5]];return row&&row.id===original[5]&&row.source===signature(original)?[...row.text,original[4],original[5]]:original}
const api=Object.freeze({lesson,translate:key=>Object.hasOwn(ui,key)?ui[key]:key,count:rows.length});
if(typeof module!=='undefined')module.exports=api;else window.CCSQuizEnglish=api;
})();
