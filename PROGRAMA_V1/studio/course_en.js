/* English course and commercial presentation content. Original course IDs and exercise keys stay intact. */
(()=>{'use strict';
const rows=[
  {
    "source": "f2c7a317",
    "intro": "Imagine a digital attendant that communicates by text. It receives a question, identifies the topic and looks for the company's authorized answer.",
    "why": "You do not need programming skills to get started. Cria Chat turns reviewed information into answers and conversation paths.",
    "steps": [
      "The person sends a message.",
      "The engine identifies the intent (what they want).",
      "It consults confirmed data and presents options.",
      "If it does not know, it asks for clarification or offers human assistance."
    ],
    "example": [
      "Hello, are you open on Saturday?",
      "I will check our registered hours. If Saturday is not listed, I will refer the question."
    ]
  },
  {
    "source": "f4a5a7fd",
    "intro": "Customers want to know prices, hours, availability and how to buy. Many of these questions recur, even outside business hours.",
    "why": "Automating repetitive questions can reduce waiting and free staff time; sensitive cases still require people. Results depend on volume and quality.",
    "steps": [
      "Identify recurring questions.",
      "Measure the time the team spends.",
      "Decide which answers can be automated.",
      "Keep a human support path for exceptions."
    ],
    "example": [
      "What is the price and delivery time?",
      "I can show the registered price and shipping rules. For a specific delivery time, I need additional information."
    ]
  },
  {
    "source": "89b275a6",
    "intro": "A rule-based chatbot follows paths and consults data. Other types use language models. Cria Chat has its own local engine and does not require an external model to respond.",
    "why": "A controlled flow helps keep prices and policies correct. Flexibility has limits: the bot cannot know missing information.",
    "steps": [
      "Rule: if someone asks about hours, consult the hours.",
      "Context: if asked “what about the warranty?”, identify the product under discussion.",
      "Confirmation: review operations before executing them.",
      "Human: resolve matters requiring judgment or authorization."
    ],
    "example": [
      "Can you give me a 50% discount?",
      "I can only provide authorized discounts. I can refer negotiations to the team."
    ]
  },
  {
    "source": "9f969d1d",
    "intro": "A flowchart is a map of customer service: each block represents a step and each line represents a choice or transition.",
    "why": "You can verify that every customer has a next step instead of being stuck with an unanswered question.",
    "steps": [
      "Start: greet the customer and offer paths.",
      "Menu: show products, hours or support.",
      "Details: answer using approved information.",
      "Conclusion: return to the menu, end or refer to someone."
    ],
    "example": [
      "I want to see the products.",
      "Of course! Choose an item to see its price, specifications and warranty."
    ]
  },
  {
    "source": "fdc60a46",
    "intro": "A good reply welcomes the customer, provides information and shows the next step. Use simple language and one question at a time.",
    "why": "The person should not have to guess how to continue. Confirm only what matters and avoid filling every reply with greetings.",
    "steps": [
      "Acknowledge the request.",
      "Answer with the exact information.",
      "Offer concrete options.",
      "If ambiguous, ask a short question."
    ],
    "example": [
      "Do you have keyboards?",
      "We have these keyboards listed. Would you prefer to see the models or check a specific price?"
    ]
  },
  {
    "source": "ef278d4e",
    "intro": "Start with the customer registration form. Paste business information or import documents; analysis proposes data rather than automatically approving it.",
    "why": "Incorrect data produces incorrect answers. Review prevents shipping costs from becoming product prices or business rules from being lost.",
    "steps": [
      "Customer: enter the name and sources.",
      "Review data: open cards, correct prices and add information.",
      "Flow: generate full customer service and review branches.",
      "Simulate: test real questions before saving and exporting."
    ],
    "example": [
      "What is the keyboard warranty?",
      "The warranty is the one registered for this product. If it is missing, I will not invent it."
    ]
  },
  {
    "source": "898762e9",
    "intro": "An attractive flow is not necessarily correct. Test typos, changes of mind, ambiguous questions and attempts to obtain unauthorized discounts.",
    "why": "The demonstration should reflect the behavior of the delivered package. An experimental package does not mean the channel is validated.",
    "steps": [
      "Simulate normal and difficult conversations.",
      "Run tests and review failures.",
      "Apply corrections in a candidate version.",
      "Validate the channel and retain the version and backup."
    ],
    "example": [
      "Can you confirm my order without showing the prices?",
      "Before completing the order, review the summary and confirm the operation."
    ]
  },
  {
    "source": "4a9d9e57",
    "intro": "Consultative selling begins by asking how the business serves customers today. Do not assume every business needs a chatbot: discover its problem and priority.",
    "why": "The more concrete the diagnosis, the easier it is to demonstrate an appropriate, measurable solution.",
    "steps": [
      "Situation: how many customer requests per day?",
      "Problem: which questions recur and where are the delays?",
      "Implication: how much time or opportunity does this consume?",
      "Need: what result would make automation worthwhile?"
    ],
    "example": [
      "I already have someone on WhatsApp.",
      "Great. Which questions take most of their time? We can assess whether automating only those questions helps."
    ]
  },
  {
    "source": "759c7318",
    "intro": "Use the customer's own figures. Time saved represents operational capacity, not necessarily money saved. Deduct recurring and implementation costs.",
    "why": "A transparent calculation is more convincing than promises of increased sales. The calculator supports conservative scenarios.",
    "steps": [
      "Repeated questions per month × automatable proportion × minutes saved ÷ 60 = hours.",
      "Hours × hourly cost = estimated value of freed capacity.",
      "Subtract subscriptions, maintenance and fees.",
      "Compare net value with the initial investment; if it is not positive, payback cannot be calculated."
    ],
    "example": [
      "How much will I save?",
      "Let us estimate using your figures and validate in a pilot. Savings are not guaranteed."
    ]
  },
  {
    "source": "1251d53a",
    "intro": "Present a realistic story: a repetitive question, the bot's organized reply and transfer to a human when needed.",
    "why": "The customer can visualize the benefit without understanding code, flowcharts or AI models.",
    "steps": [
      "Choose three frequently asked customer questions.",
      "Prepare an example with authorized or fictitious information.",
      "Show the chat responding with options and context.",
      "Show how a human handles a case outside scope."
    ],
    "example": [
      "The customer asks: what products are available?",
      "The bot lists products and lets them choose. It then answers about the selected item's warranty."
    ]
  },
  {
    "source": "961c7a9c",
    "intro": "The argument changes by industry: a store wants to organize a catalog, a clinic may provide scheduling guidance and a repair service wants to record incidents.",
    "why": "A specific proposal is more useful than selling a “generic robot.”",
    "steps": [
      "Retail: catalog, prices, delivery and after-sales support.",
      "Restaurant: menu, options and confirmed orders.",
      "Clinic: hours and administrative instructions; no medical diagnosis.",
      "Services: triage, estimates and appointments subject to actual availability."
    ],
    "example": [
      "I own a repair shop. What would it do?",
      "It can explain listed services and collect initial information for an estimate, without promising a diagnosis or unconfirmed price."
    ]
  },
  {
    "source": "1c903578",
    "intro": "Objections reveal what is still unclear. Acknowledge the concern, ask a question and offer evidence or an alternative.",
    "why": "Trust matters more than artificial pressure. Accept that there may be no need or budget.",
    "steps": [
      "“It is expensive”: compare total cost with volume and goals; propose a smaller pilot.",
      "“My customers hate bots”: demonstrate useful answers and access to human assistance.",
      "“I already have an employee”: explain that repetitive tasks can be delegated.",
      "“What if it fails?”: demonstrate review, tests, limits and maintenance."
    ],
    "example": [
      "I do not want to lose human customer service.",
      "The goal is not to eliminate the team. We will define which questions the bot helps with and when it refers people to you."
    ]
  },
  {
    "source": "6ea8952d",
    "intro": "Separate what will be delivered, what depends on the customer and what will be charged. Do not confuse development with platform subscriptions.",
    "why": "A clear scope avoids conflict, facilitates comparison and protects both parties.",
    "steps": [
      "Diagnosis and measurable goals.",
      "Scope: channels, questions, flows, data, limits and delivery.",
      "Development price, subscriptions, fees, maintenance and timeline.",
      "Approval criteria, pilot, support and responsibilities."
    ],
    "example": [
      "Does this price include WhatsApp?",
      "We will separate development from platform fees and channel configuration. It will only be validated after actual testing."
    ]
  },
  {
    "source": "30b54a3c",
    "intro": "A professional presentation begins with the problem, demonstrates the solution and ends with an agreed next step. There is no need to pressure the customer.",
    "why": "A limited pilot helps assess whether digital customer service actually works for the business.",
    "steps": [
      "Summarize the difficulty the customer confirmed.",
      "Demonstrate customer service with approved data.",
      "Agree on the pilot timeline, indicators and responsible people.",
      "Send a summary and track results during the agreed period."
    ],
    "example": [
      "I will think about it.",
      "Of course. May I send a summary and an estimate? If appropriate, we can agree on a pilot and evaluation criteria."
    ]
  },
  {
    "source": "8b062b75",
    "intro": "Use only data necessary for customer service. Disclose that it is a chatbot, do not request passwords and preserve access to a person.",
    "why": "The business must define access, storage, deletion and responsibilities. Automation does not automatically make the business compliant with Brazil's LGPD.",
    "steps": [
      "Avoid sensitive data in training or demonstrations.",
      "Separate knowledge by customer.",
      "Review consent, retention and deletion with the responsible professional.",
      "Do not expose API keys or the local Studio."
    ],
    "example": [
      "Can I send my password?",
      "Do not send passwords or full card details. We will use a secure procedure."
    ]
  },
  {
    "source": "f7efd69e",
    "intro": "After deployment, compare the baseline with the pilot period. Do not confuse messages answered with problems resolved.",
    "why": "Improving a bot requires identifying failures, reviewing data and measuring the impact of changes.",
    "steps": [
      "First response time: compare similar periods.",
      "Resolution: proportion of requests completed appropriately.",
      "Transfers and errors: check reasons and quality.",
      "Satisfaction, costs and freed capacity: record and review."
    ],
    "example": [
      "The bot answered 1,000 messages. Was it a success?",
      "We need to know how many questions it resolved correctly, how many needed a human and how much it cost."
    ]
  },
  {
    "source": "f70fa4e5",
    "intro": "CCS retains its own engine and exports candidate native templates or guides according to the destination.",
    "why": "Each platform has its own format, license, credentials and limits.",
    "steps": [
      "Open Automations.",
      "Choose FAQ, weather or HTTPS query.",
      "Select destinations and check the export type.",
      "Validate files before publishing."
    ],
    "example": [
      "Can I import a Make guide as n8n JSON?",
      "No. It is an assembly reference."
    ]
  },
  {
    "source": "1df3ea65",
    "intro": "CCS provides an isolated Docker instance on port 5679 with its own volume.",
    "why": "Isolation preserves existing installations; check commercial licensing.",
    "steps": [
      "Install and start Docker.",
      "Check the environment.",
      "Authorize installation with a pinned version and track status.",
      "Create the owner and API key; import the draft."
    ],
    "example": [
      "Will CCS delete my previous n8n?",
      "No. It uses its own name, port and volume."
    ]
  },
  {
    "source": "f1b3c38d",
    "intro": "The weather bot queries OpenWeather, confirms the Brazilian state and formats temperature.",
    "why": "Webhooks and external queries require authentication, HTTPS, review and testing.",
    "steps": [
      "Simulate three cities and one invalid city.",
      "Configure Query Auth appid and Telegram.",
      "Configure authorized HTTPS; disable polling for the same bot.",
      "Test and publish after checking responses."
    ],
    "example": [
      "Can it invent the temperature?",
      "No. If the API fails, report unavailability."
    ]
  },
  {
    "source": "f00c91ce",
    "intro": "The same native format can be analyzed and re-exported with limited changes. Portable FAQ supports generating compatible new formats.",
    "why": "Import is not universal conversion: nodes and expressions may depend on specific platforms.",
    "steps": [
      "Export JSON without secrets.",
      "Open Automations and Interchange.",
      "Analyze and review the inventory.",
      "Re-export as a draft and test at the source or destination."
    ],
    "example": [
      "Can I convert any Make flow into n8n?",
      "No. Current conversion covers CCS portable FAQ; other flows need mapping."
    ]
  },
  {
    "source": "69a78528",
    "intro": "Each channel has its own account, authentication and features. HTML evolves as a living standard.",
    "why": "A portable web widget does not mean official integration with every CMS or messenger.",
    "steps": [
      "Choose the channel and consult its documentation.",
      "Check limitations, language, consent and account.",
      "Generate a FAQ Web Component for public data when appropriate.",
      "Test in an authorized environment, with keyboard and mobile."
    ],
    "example": [
      "Can I put an API key in the site's JavaScript?",
      "No. The browser makes files public; credentials belong on the server."
    ]
  },
  {
    "source": "63d988a4",
    "intro": "Editor, runtime, API and data licenses are independent. CCS can support deployment and maintenance services.",
    "why": "Exporting does not automatically confer commercial rights or redistribution permission.",
    "steps": [
      "Check the license of every component and version.",
      "Separate installation, fees and maintenance.",
      "Present a demonstration with fictitious data.",
      "Agree on a pilot, acceptance criteria and support."
    ],
    "example": [
      "I exported a workflow. Can I resell the runtime?",
      "Only if the license and contract permit it."
    ]
  },
  {
    "source": "9e5bec0f",
    "intro": "The card editor lets you create menus, branch responses, link nodes and undo changes without editing JSON.",
    "why": "Each change must maintain accessible paths and the ability to end the conversation.",
    "steps": [
      "Open Automations and Portable Flow Lab.",
      "Load the example in the editor.",
      "Create a branch, review connections and use undo/redo.",
      "Validate the structure and simulate before exporting."
    ],
    "example": [
      "Can I delete an option that is the only path to another node?",
      "Only after reviewing and confirming removal of disconnected nodes."
    ]
  },
  {
    "source": "c3d6eafb",
    "intro": "The lab uses fictitious Discord, Slack, LINE and Matrix events and compares responses from the same flow.",
    "why": "Each channel has its own format and authentication. Simulation is not an actual connection.",
    "steps": [
      "Choose the channel and initialize the lab.",
      "Generate and process a fictitious event.",
      "Repeat the event to observe deduplication and switch users to observe isolation.",
      "Before real publication, configure authentication and credentials, and test with an authorized account."
    ],
    "example": [
      "Does a simulated event prove the webhook works on the Internet?",
      "No. Transport and authentication need actual testing."
    ]
  },
  {
    "source": "f3485c49",
    "intro": "Activepieces, Dify, Flowise and Langflow describe projects with different structures. CCS analyzes the structure and preserves source fields.",
    "why": "An imported file may contain code, credentials, dependencies or features unavailable at the destination. Recognizing the format does not mean executing or converting everything.",
    "steps": [
      "Export a project without secrets at the source.",
      "Open Automations and Advanced Importers; choose the format.",
      "Analyze nodes, connections and alerts; compare with an earlier version.",
      "Review title or position, export a copy and test in the source environment."
    ],
    "example": [
      "Can I automatically turn any Flowise agent into n8n?",
      "No. The report identifies nodes without validated semantic mapping."
    ]
  },
  {
    "source": "a658b601",
    "intro": "Importers read JSON and Dify YAML DSL without executing code and display references, types and possible secrets.",
    "why": "Project preservation depends on correct versions, plugins and credentials; heuristic detection does not replace manual review.",
    "steps": [
      "Use fictitious data and remove credentials at the provider.",
      "Compare inventories and connections before editing.",
      "Check dependencies and destination documentation.",
      "Import into an isolated environment, validate execution and keep the original."
    ],
    "example": [
      "Does the absence of alerts guarantee there are no secrets?",
      "No. Also review free-text fields, references, test data and code."
    ]
  },
  {
    "source": "01e1241c",
    "intro": "OpenAPI describes service operations and parameters. CCS inventories JSON contracts and builds simple GET query plans.",
    "why": "Recognizing an API does not mean its operations are safe, authorized or automatically compatible.",
    "steps": [
      "Open Automations and API and Webhook Editor.",
      "Load the fictitious contract and inventory operations.",
      "Choose a compatible GET, server and response field.",
      "Create the plan and complete the test form."
    ],
    "example": [
      "Can I automatically convert a payment POST?",
      "No. This version compiles only simple GET requests for public information."
    ]
  },
  {
    "source": "f7b03686",
    "intro": "The lab simulates HTTP status, extracts an allowed field and applies an optional equality condition.",
    "why": "Distinguish network failure, missing data and correct responses without inventing information or exposing secrets.",
    "steps": [
      "Use fictitious parameters and generate the query preview.",
      "Simulate HTTP 200 and errors 404/429/500.",
      "Set a condition and success and failure messages.",
      "Export inactive; configure Header Auth and network restrictions before testing in n8n."
    ],
    "example": [
      "Did CCS query the real API during simulation?",
      "No. The user provides the response, which is processed locally."
    ]
  },
  {
    "source": "50f5b178",
    "intro": "A public flow can be exported as a Web Component and installable website when the browser supports it.",
    "why": "The browser delivers code and data to visitors; secrets must remain outside the package.",
    "steps": [
      "Open Automations and Delivery for Websites and Apps.",
      "Review the flow and export the web ZIP.",
      "Host in a dedicated HTTPS folder and test on mobile.",
      "Check installation, offline operation and keyboard navigation."
    ],
    "example": [
      "Can I put a token in the widget?",
      "No. The file is public."
    ]
  },
  {
    "source": "1366b13e",
    "intro": "CCS generates a candidate WordPress plugin and provides guidance for other web environments.",
    "why": "Each CMS has its own extension, theme, cache and permission rules.",
    "steps": [
      "Export the WordPress plugin.",
      "Install in an authorized test environment and use the shortcode.",
      "Test two chats, theme, cache and accessibility.",
      "For other CMSs, check embed, iframe or official extension options."
    ],
    "example": [
      "Is the web ZIP an Android APK?",
      "No. A hybrid app requires its own packaging."
    ]
  },
  {
    "source": "e2e7caf9",
    "intro": "CCS can prepare an isolated Node-RED Docker instance and check tools and ports.",
    "why": "An accessible port does not establish the identity or health of a service.",
    "steps": [
      "Open Automations and Deployment and Licensing.",
      "Refresh diagnostics and check local Docker.",
      "Confirm version, license and authorization before starting.",
      "Configure authentication and test with a fictitious flow; stop without deleting the volume."
    ],
    "example": [
      "Can I replace an existing container?",
      "No. CCS refuses names and volumes it does not manage."
    ]
  },
  {
    "source": "835fcc46",
    "intro": "A record collects edition, version, license reference, provided hash and review checklist.",
    "why": "A manual record does not confer redistribution rights or certify the package.",
    "steps": [
      "Select the platform and read the version's terms.",
      "Review dependencies, notices, branding and data rights.",
      "Check SHA-256 and test backup and rollback.",
      "Export the record and retain acceptance evidence."
    ],
    "example": [
      "Does a complete checklist authorize resale of the runtime?",
      "No. Authorization comes from the applicable license and contract."
    ]
  },
  {
    "source": "49692840",
    "intro": "The library provides 22 starting points with public dialogues. Each customer must review their information and authorize delivery.",
    "why": "A ready-made demonstration answer does not confirm actual stock, price, availability or conditions.",
    "steps": [
      "Open Automations and Commercial Workshop.",
      "Select an industry and use fictitious data.",
      "Test options and export the portable flow.",
      "Open Portable Flow Lab to edit and test the destination."
    ],
    "example": [
      "Can I say a booking was made?",
      "No. The template only provides guidance; real integrations require authorization and validation."
    ]
  },
  {
    "source": "9517ab44",
    "intro": "The calculator separates implementation, recurring revenue, labor costs, services and a percentage reserve. The proposal is a draft.",
    "why": "Revenue is not profit. Time, maintenance, fees, licenses and taxes affect viability.",
    "steps": [
      "Complete the interview and demonstration costs.",
      "Compare implementation and monthly balances.",
      "Define scope, exclusions and acceptance criteria.",
      "Export the proposal and review with the customer before contracting."
    ],
    "example": [
      "Does the balance guarantee income?",
      "No. It depends on the provided figures, demand and actual expenses."
    ]
  },
  {
    "source": "ead3a9d6",
    "intro": "The Practical Academy presents fictitious situations and evaluates portable flow behavior.",
    "why": "A demonstration needs confirmed responses, consistent options and handling of invalid inputs.",
    "steps": [
      "Open Automations and Practical Academy.",
      "Choose a dialogue mission and read the requirements.",
      "Correct response fields and assess the solution.",
      "Review unmet criteria and export the flow to the lab."
    ],
    "example": [
      "Does a 100% score validate external deployment?",
      "No. It only confirms the local criteria of that mission."
    ]
  },
  {
    "source": "28567a7d",
    "intro": "Missions use fictitious HTTP responses and budget values defined in the exercise.",
    "why": "API errors and miscalculated costs compromise professional delivery.",
    "steps": [
      "Choose an API or Business mission.",
      "Adjust the JSON field, condition and messages or enter costs.",
      "Assess, correct and compare criteria.",
      "Download the local report; conduct separate actual tests before publishing."
    ],
    "example": [
      "Does the report store customer data?",
      "No. It stores mission identifiers, attempts and best score."
    ]
  }
];
const tracks=Object.freeze({'Fundamentos':'Fundamentals','Construção':'Construction','Negócios':'Business','Operação':'Operations','Automações':'Automations'});
function signature(value){let h=2166136261;for(const c of JSON.stringify(value))h=Math.imul(h^c.charCodeAt(0),16777619);return(h>>>0).toString(16).padStart(8,'0')}
function lesson(original,index,quiz){const r=rows[index];if(!r||r.source!==signature(original)||!quiz||quiz[0]===original.title)return original;return {...original,track:tracks[original.track]||original.track,title:quiz[0],intro:r.intro,why:r.why,steps:r.steps.slice(),example:r.example.slice(),q:quiz[2],a:quiz[3],ex:quiz[1]}}
const api=Object.freeze({lesson,count:rows.length});if(typeof module!=='undefined')module.exports=api;else window.CCSCourseEnglish=api;
})();
