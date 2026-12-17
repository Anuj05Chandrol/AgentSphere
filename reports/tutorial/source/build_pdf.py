from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.utils import ImageReader
from reportlab.lib.colors import HexColor, white
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import simpleSplit

OUT = Path(__file__).resolve().parents[1]
SHOTS = OUT.parent / "screenshots"
W, H = A4
DARK, MUTED, BLUE, LINE = map(HexColor, ("#16182A", "#48516B", "#48318C", "#E6E3EF"))
pdf = Canvas(str(OUT / "AgentSphere_Build_Guide.pdf"), pagesize=A4)
pdf.setTitle("AgentSphere | Build Guide and Tutorial")
pdf.setAuthor("Ayush")
page = 0
y = 0

def start(section, title, subtitle=""):
    global y, page
    page += 1
    pdf.setFillColor(BLUE)
    pdf.rect(0,H-8,W,8,fill=1,stroke=0)
    pdf.setFont("Helvetica-Bold",10)
    pdf.drawString(44,H-44,section.upper())
    pdf.setFillColor(DARK)
    pdf.setFont("Helvetica-Bold",27)
    pdf.drawString(44,H-84,title)
    y=H-108
    if subtitle:
        para(subtitle,11)
    pdf.setStrokeColor(LINE)
    pdf.line(44,42,W-44,42)
    pdf.setFillColor(MUTED)
    pdf.setFont("Helvetica",9)
    pdf.drawString(44,26,"AgentSphere  /  Build guide")
    pdf.drawRightString(W-44,26,str(page))

def para(text,font_size=11):
    global y
    pdf.setFillColor(MUTED)
    pdf.setFont("Helvetica",font_size)
    for line in simpleSplit(text,"Helvetica",font_size,W-88):
        pdf.drawString(44,y,line)
        y-=font_size+5
    y-=7

def block(title, body):
    global y
    pdf.setFillColor(DARK)
    pdf.setFont("Helvetica-Bold",13)
    pdf.drawString(44,y,title)
    y-=20
    para(body)

def code(lines):
    global y
    row=17
    height=len(lines)*row+14
    pdf.setFillColor(DARK)
    pdf.roundRect(44,y-height+8,W-88,height,8,fill=1,stroke=0)
    pdf.setFillColor(white)
    pdf.setFont("Courier",9)
    for idx,line in enumerate(lines):
        pdf.drawString(56,y-9-idx*row,line)
    y-=height+10

def shot(filename,title,note,height=250):
    global y
    block(title,note)
    img=ImageReader(str(SHOTS/filename))
    iw,ih=img.getSize()
    scale=min((W-88)/iw,height/ih)
    w,h=iw*scale,ih*scale
    pdf.setFillColor(LINE)
    pdf.roundRect(44,y-h-12,W-88,h+12,6,fill=1,stroke=0)
    pdf.drawImage(img,(W-w)/2,y-h-6,w,h)
    y-=h+37

def end():
    if y<44:
        raise ValueError(f"Content overflow on page {page}: {y}")
    pdf.showPage()

start("Project 09 / tutorial companion","AgentSphere","A local multi-tenant workspace for AI agents, knowledge retrieval, prompt reviews, and workflow automation.")
shot("overview.png","What you will build and run","Follow a browser request through the API, the database, and the background worker. Then use the demo workspace to exercise that path.",285)
block("Inside this guide","Pages 2-5 cover technologies, architecture, setup, implementation and verification. Pages 6-14 show every captured product screenshot, with instructions for reproducing the main flows.")
block("Reproducible demo","The standard Compose demo uses a local mock model and synthetic organization data. The walkthrough covers the implemented workflow and records the remaining assessment gaps.")
end()

start("01 / technologies","The technology stack")
stack=[
("Frontend","Next.js App Router, React and TypeScript build the workspace. Tailwind CSS and project CSS provide styling. TanStack Query fetches and refreshes server data. React Hook Form and Zod support form handling and validation. Recharts renders the dashboard."),
("Business API","Node.js and Express serve versioned REST routes. Zod validates request bodies and route inputs. Session JWTs identify the user, and the API checks organization membership and roles. OpenAPI, Swagger UI and Postman describe the endpoints."),
("Document and model service","Python, FastAPI and Pydantic handle inputs and outputs. pypdf and python-docx extract document text. The processor generates deterministic hash embeddings. HTTPX calls the optional OpenAI adapter. The mock model supports a local demonstration."),
("Storage and scheduling","PostgreSQL stores tenant records and uses pgvector for retrieval in Compose. Redis and BullMQ schedule work; durable execution state stays in PostgreSQL. SQLite and application-side similarity support the lightweight development profile."),
("Security primitives","Node crypto provides salted scrypt password hashes, AES-GCM for tool credentials and hashed API keys. Composite tenant keys and tenant-scoped SQL protect data access."),
("Testing and operations","Node test runner and Supertest exercise the backend. pytest and FastAPI TestClient cover processor paths. Vitest and Testing Library cover frontend components. Playwright uses installed Edge for the browser journey. Docker Compose wires six services and their health checks."),
]
for title,body in stack: block(title,body)
end()

start("02 / architecture","How the services fit together")
code(["Browser -> Next.js -> Express API -> PostgreSQL + pgvector",
      "                           |",
      "                           +------> FastAPI processor",
      "Redis + BullMQ -> Worker ---------> PostgreSQL + FastAPI"])
block("The data boundary","Express is the authority for users, organizations and business records. FastAPI processes inputs passed by the API or worker. It does not query tenant records. The browser talks to the same-origin API proxy.")
block("A browser-to-worker example","A run request reaches Express. The API verifies membership and role, snapshots the workflow, and creates a queued execution. A worker claims the run, executes one step, and persists its status and output. The UI refreshes the execution state.")
block("Review and recovery","An approval step pauses the run. A tenant owner can approve it and return it to the queue. Idempotency keys identify repeat submissions, and an execution deadline stops stale runs.")
block("Data model","Organizations, memberships and users form the tenant boundary. Resources hold agent, prompt, tool, workflow, provider and document configurations. Separate tables hold revisions, source files, chunks, executions, approval records, usage, invoices and audits.")
block("Provider boundary","The demo uses a mock provider by default. Live requests need an explicitly configured credential and may incur provider charges. Quotas and spending limits cover local estimates.")
end()

start("03 / local setup","Run the demo on Windows")
para("Use PowerShell from the project folder. The Compose path requires a running Docker Desktop Linux engine. Generate the local environment file on your first setup.")
code([r"Set-Location -LiteralPath 'D:\Ayush\Assessment 9'",
      r".\scripts\compose-env.ps1",
      "docker compose up -d --build --wait",
      "docker compose exec -T api node src/seed.ts",
      "node scripts/verify-compose.ts"])
block("Open the application","Browse to http://127.0.0.1:13080. The Compose API and Swagger UI use http://127.0.0.1:14080/docs/. The seed provides three core organizations and sample agents, tools, prompts and documents.")
block("Demo login","Sign in as owner@atlas.example with AgentSphere-Demo-2026. These are synthetic local credentials. See the README for the other seeded roles.")
block("Lightweight development profile","For a native run, use the local setup and start scripts. The default native UI runs at port 3000, with Express on 14000 and FastAPI on 18000. The native profile stores data in a workspace-local SQLite database.")
code([r".\scripts\setup.ps1",
      r".\scripts\start.ps1",
      r".\scripts\health-check.ps1",
      r".\scripts\stop.ps1"])
block("Stop Compose","Run docker compose down from the project folder. The application bind mounts retain data locally.")
end()

start("04 / implementation","How we built and tested it")
build=[
("1. Establish tenant ownership","backend/migrations and backend/src/db.ts define the schema and database profiles. backend/src/auth.ts handles password, session and credential primitives. backend/src/api.ts applies permissions to business routes."),
("2. Connect storage to processing","processor/main.py validates uploaded files, extracts and chunks text, creates embeddings and provides a model gateway. The API stores document metadata and chunks and filters retrieval by tenant."),
("3. Persist workflow execution","backend/src/engine.ts validates planned steps, reserves usage, applies tool allowlists and writes execution traces. backend/src/worker.ts runs the Redis-backed polling schedule in Compose."),
("4. Build role-aware screens","frontend/app/page.tsx implements the core workspace screens and interactions. frontend/next.config.ts proxies the API. Prompt proposals are reviewed before publishing and can be compared and restored."),
("5. Wire the services and verify","compose.yaml brings up the processor, API, web app, worker, PostgreSQL and Redis. Test reports record 8 backend, 7 processor, 2 component and 1 browser test passing. The PostgreSQL and SQLite restores were also verified."),
("6. Record the remaining scope","The reports and assessment matrix identify the completed paths and evidence gaps. Live OpenAI use requires credentials and remains unverified. Billing is simulated. External tool integrations and parts of the assessment evidence remain outstanding."),
]
for title,body in build: block(title,body)
para("Evidence paths include reports/TEST_COVERAGE_REPORT.md, docs/ASSESSMENT_TRACEABILITY_MATRIX.md, and reports/screenshots. Run scripts/check-local.ps1 for local checks.")
end()

gallery=[
("Sign-in and overview",[
("sign-in.png","Sign in","Use a seeded organization owner to follow the full demo."),
("overview.png","Workspace overview","Check activity, resource counts and outstanding approvals.")]),
("Agents and execution traces",[
("agent-studio.png","Agent Studio","Configure an agent, then inspect it and run it with synthetic input."),
("execution-trace.png","Execution trace","Inspect stored step details and final model output.")]),
("Workflows and review",[
("workflow-builder.png","Workflow Builder","Build a sequence with an approval node and a model node."),
("approval-pending.png","Pending approval","Review the checkpoint as the organization owner before resuming the run.")]),
("Knowledge and tool access",[
("knowledge-search.png","Knowledge search","Index a source file and search the passages stored for the tenant."),
("tool-registry.png","Tool Registry","Register deterministic operations and allow individual workflows to use them.")]),
("Prompt history and comparison",[
("prompt-studio.png","Prompt Studio","Create an instruction template and propose a revision."),
("prompt-comparison.png","Version comparison","Compare the published configuration with an earlier revision after owner review.")]),
("Approvals and audit trail",[
("approvals.png","Approval history","Review the outcome of execution checkpoint decisions."),
("audit-trail.png","Audit Trail","Inspect logged changes and identify the actor and event.")]),
("Providers and billing",[
("providers.png","Provider settings","Select the local mock or configure the optional live adapter and fallback."),
("usage-billing.png","Usage and billing","Inspect estimated usage and configure the local quota, spending cap and simulated plan.")]),
("Access and team",[
("api-keys.png","API Keys","Create a tenant-bound execution read key and revoke it when access ends."),
("team.png","Team","Assign a tenant role to a registered user.")]),
("Health and mobile layout",[
("system-health.png","System Health","Check that the data store and processor respond through readiness checks."),
("overview-mobile.png","Mobile dashboard","See the stacked view at a 390-pixel viewport.")]),
]
for title,entries in gallery:
    start("05 / screenshots",title)
    for name,label,note in entries:
        shot(name,label,note,240)
    end()

pdf.save()
