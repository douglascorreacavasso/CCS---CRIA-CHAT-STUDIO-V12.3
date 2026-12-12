/* English guide, preserving all original practice keys and progress indices. */
(()=>{'use strict';
const rows=[
  {
    "source": "647d35b8",
    "text": [
      "Home",
      "New customer",
      "Start by creating a project or opening an existing customer.",
      "Click New customer to open the sample form.",
      "New customer"
    ]
  },
  {
    "source": "12b2f280",
    "text": [
      "Customer",
      "Business registration",
      "Enter the name or let the program find it in the sources; choose the type. Paste text or import flyers, images, PDF, DOCX, XLSX, PPTX, CSV and HTML. Review extraction from each source.",
      "Choose a fictitious source and click Analyze all data. The proposal opens for review without saving a real customer.",
      "Analyze all data"
    ]
  },
  {
    "source": "2b878516",
    "text": [
      "Review data",
      "Information review",
      "Review the cards with counts and compact lists. Click an item for details, + to add information, or paste supplementary information and see the additions. Confirm only after reviewing.",
      "Review the price and warranty period; identify a missing label.",
      "Confirm and save"
    ]
  },
  {
    "source": "16a94030",
    "text": [
      "Flow",
      "Responses and triggers",
      "Generate complete customer service from confirmed data: catalog, details and policies. Expand the diagram to edit, use the minimap and Organize, and simulate with Play/Pause in the side panel. Editing a linked response turns it into manual text. Save the draft to apply it.",
      "Choose a destination, edit the response and simulate the path.",
      "Save flow"
    ]
  },
  {
    "source": "67ef3b75",
    "text": [
      "Simulate",
      "Test conversation",
      "The chat starts with the active flow's greeting. Send messages, test options and record only the conversation to show the customer.",
      "Send the sample question. In the real tool, Start recording and Stop and export create the video.",
      "Send"
    ]
  },
  {
    "source": "3c08fec8",
    "text": [
      "Training",
      "Supervised learning",
      "Teach a phrase, up to 30 variations or verified questions and answers; profiles and scenarios can also be used.",
      "Teach the sample phrase for the Hours intent.",
      "Teach this customer"
    ]
  },
  {
    "source": "6bd91bfc",
    "text": [
      "Tests",
      "Validation",
      "Choose from 10,000 scenarios, run one or several and consult the report. Review suggested corrections; apply only after regression testing.",
      "Choose a test family and observe the sample diagnosis.",
      "Run actual tests"
    ]
  },
  {
    "source": "fbad8bd2",
    "text": [
      "Export",
      "Generate package",
      "Select the destination and confirm the customer name. The output still requires validation.",
      "Confirm Bella Massa and generate the sample package.",
      "Generate test packages"
    ]
  },
  {
    "source": "8640a8ba",
    "text": [
      "Package ready",
      "Review output",
      "Review destinations and generated files.",
      "Open the fictitious package details.",
      "View details"
    ]
  },
  {
    "source": "36e4fde9",
    "text": [
      "Estimate",
      "Commercial proposal",
      "Enter costs and markup to calculate the suggested price.",
      "Calculate the value with the sample figures.",
      "Calculate estimate"
    ]
  },
  {
    "source": "29e093be",
    "text": [
      "Installations",
      "Delivery record",
      "Record installation only after verifying the actual destination.",
      "Record the fictitious website installation.",
      "Record manual installation"
    ]
  },
  {
    "source": "cf58b3db",
    "text": [
      "Manual",
      "Documentation",
      "Generate customer instructions and review the document.",
      "Simulate manual generation.",
      "Generate PDF manual"
    ]
  },
  {
    "source": "d1b48767",
    "text": [
      "Knowledge",
      "Training",
      "Knowledge is organized internally. Learn to review a phrase in Training.",
      "Select a phrase to check its intent.",
      "Review phrase"
    ]
  },
  {
    "source": "4af57405",
    "text": [
      "Settings",
      "Local data",
      "Data is stored locally. Do not expose the Studio server to the Internet. The cost table is in the V12 Center.",
      "Identify where data is stored.",
      "Confirm reading"
    ]
  },
  {
    "source": "20677ac9",
    "text": [
      "Help",
      "References",
      "Consult the recommended sequence and resume the tutorial whenever you want.",
      "Review the construction sequence.",
      "Review sequence"
    ]
  },
  {
    "source": "f752bcdb",
    "text": [
      "History",
      "Revisions",
      "Compare versions and restore carefully. New changes require tests.",
      "Open the fictitious revision comparison.",
      "Compare revision"
    ]
  },
  {
    "source": "556f23d8",
    "text": [
      "Production V8",
      "Evolution and training",
      "Generate scenarios, compare candidates and review results.",
      "Compare two fictitious evaluations.",
      "Evaluate candidate"
    ]
  },
  {
    "source": "33ade8fb",
    "text": [
      "Specializations V9",
      "Interview and import",
      "Choose the industry and complete the information.",
      "Select a specialization and see the related question.",
      "Generate interview"
    ]
  },
  {
    "source": "7c862465",
    "text": [
      "Construction V10",
      "Flow editor",
      "Connect blocks, review output and validate destinations.",
      "Choose a destination for the Menu block.",
      "Validate flow"
    ]
  },
  {
    "source": "a59668e0",
    "text": [
      "Operations V11",
      "Backup and finance",
      "Make backups and record income and expenses.",
      "Simulate creating an individual backup.",
      "Create backup"
    ]
  },
  {
    "source": "c0ab2458",
    "text": [
      "V12 Center",
      "Advanced tools",
      "Access full backup, credentials, connectors, cost table and additional exercises.",
      "Choose Full backup and review the instruction.",
      "Open sample tool"
    ]
  }
];
function signature(value){let h=2166136261;for(const c of JSON.stringify(value))h=Math.imul(h^c.charCodeAt(0),16777619);return(h>>>0).toString(16).padStart(8,'0')}
function step(original,index){const r=rows[index];return r&&r.source===signature(original)?[...r.text,original[5]]:original}
const api=Object.freeze({step,count:rows.length});if(typeof module!=='undefined')module.exports=api;else window.CCSGuideEnglish=api;
})();
