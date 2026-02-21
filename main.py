"""
Sistema de Automação Gráfica — Camisetas
MVP: Upload de arte → Aplicar no template → Mockup → Exportar
"""
from nicegui import ui, events
from pathlib import Path
import shutil

from core.apply_art import apply_art_to_all
from core.mockup import generate_mockup

UPLOAD_DIR = Path(__file__).parent / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)
OUTPUT_DIR = Path(__file__).parent / "output"
OUTPUT_DIR.mkdir(exist_ok=True)

state = {
    "art_path": None,
    "job_name": "pedido_001",
    "shirt_color": (255, 255, 255),
    "piece_paths": {},
    "mockup_path": None,
}

CSS = """
<style>
  @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;900&display=swap');

  * { font-family: 'Inter', sans-serif; }

  body {
    background: linear-gradient(135deg, #0d0d1a 0%, #1a0a2e 100%);
    min-height: 100vh;
  }

  .page-title {
    font-size: 2.2rem;
    font-weight: 900;
    letter-spacing: -1px;
    background: linear-gradient(90deg, #a855f7, #6366f1);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    text-align: center;
  }

  .page-subtitle {
    color: #6b7280;
    font-size: 0.95rem;
    text-align: center;
    margin-top: -8px;
    margin-bottom: 24px;
    letter-spacing: 0.5px;
  }

  .step-card {
    background: #12122a;
    border: 1px solid #2a2a4a;
    border-radius: 16px;
    padding: 24px;
    margin-bottom: 16px;
    transition: border-color 0.2s;
  }

  .step-card:hover {
    border-color: #6366f1;
  }

  .step-badge {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 32px;
    height: 32px;
    background: linear-gradient(135deg, #a855f7, #6366f1);
    border-radius: 50%;
    font-size: 0.85rem;
    font-weight: 700;
    color: white;
    margin-right: 10px;
    flex-shrink: 0;
  }

  .step-title {
    font-size: 1.1rem;
    font-weight: 700;
    color: #e2e8f0;
    letter-spacing: 0.3px;
  }

  .step-header {
    display: flex;
    align-items: center;
    margin-bottom: 16px;
    padding-bottom: 12px;
    border-bottom: 1px solid #2a2a4a;
  }

  .status-ok {
    color: #4ade80;
    font-weight: 600;
    font-size: 0.9rem;
  }

  .status-err {
    color: #f87171;
    font-weight: 600;
    font-size: 0.9rem;
  }

  .status-warn {
    color: #fbbf24;
    font-weight: 600;
    font-size: 0.9rem;
  }

  .btn-primary {
    background: linear-gradient(135deg, #a855f7, #6366f1) !important;
    color: white !important;
    font-weight: 700 !important;
    font-size: 1rem !important;
    border-radius: 10px !important;
    padding: 10px 28px !important;
    border: none !important;
    letter-spacing: 0.3px;
    transition: opacity 0.2s;
  }

  .btn-primary:hover { opacity: 0.88; }

  .btn-success {
    background: linear-gradient(135deg, #22c55e, #16a34a) !important;
    color: white !important;
    font-weight: 700 !important;
    font-size: 1rem !important;
    border-radius: 10px !important;
    padding: 10px 28px !important;
    border: none !important;
  }

  .export-box {
    background: #0d1f0d;
    border: 1px solid #166534;
    border-radius: 10px;
    padding: 14px 18px;
    font-size: 0.88rem;
    color: #4ade80;
    font-family: monospace;
    white-space: pre-wrap;
    line-height: 1.7;
  }

  .mockup-container {
    border: 2px solid #2a2a4a;
    border-radius: 12px;
    overflow: hidden;
    margin-top: 16px;
    background: #0d0d1a;
  }

  .divider {
    border: none;
    border-top: 1px solid #2a2a4a;
    margin: 0;
  }

  .q-field__label { color: #94a3b8 !important; }
  .q-field__native { color: #e2e8f0 !important; }
</style>
"""


def hex_to_rgb(hex_color: str) -> tuple:
    hex_color = hex_color.lstrip("#")
    return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))


@ui.page("/")
def index():
    ui.add_head_html(CSS)

    with ui.column().classes("w-full items-center q-pa-lg").style("max-width: 780px; margin: 0 auto;"):

        # ── HEADER ──────────────────────────────────────────────────────
        ui.html('<div class="page-title">Automação de Camisetas</div>')
        ui.html('<div class="page-subtitle">Upload · Aplicar Arte · Gerar Mockup · Exportar</div>')

        # ── STEP 1 — DADOS DO PEDIDO ─────────────────────────────────────
        with ui.element("div").classes("step-card w-full"):
            with ui.row().classes("items-center q-mb-md").style("border-bottom:1px solid #2a2a4a; padding-bottom:12px; gap:10px;"):
                ui.html('<span class="step-badge">1</span>')
                ui.label("Dados do Pedido").style("font-size:1.1rem; font-weight:700; color:#e2e8f0;")
            with ui.row().classes("w-full q-gutter-md"):
                job_input = ui.input(
                    label="Nome do pedido",
                    value=state["job_name"],
                    placeholder="ex: pedido_001",
                ).classes("col-grow").style("color:#e2e8f0")

                color_input = ui.color_input(
                    label="Cor da camiseta",
                    value="#ffffff",
                ).classes("col-auto")

        # ── STEP 2 — UPLOAD ───────────────────────────────────────────────
        with ui.element("div").classes("step-card w-full"):
            with ui.row().classes("items-center q-mb-md").style("border-bottom:1px solid #2a2a4a; padding-bottom:12px; gap:10px;"):
                ui.html('<span class="step-badge">2</span>')
                ui.label("Upload da Arte").style("font-size:1.1rem; font-weight:700; color:#e2e8f0;")

            art_status = ui.label("Nenhuma arte carregada").classes("status-err q-mb-sm")
            art_preview = ui.image().classes("q-mt-sm").style(
                "max-height:220px; border-radius:8px; display:none"
            )

            async def handle_upload(e: events.UploadEventArguments):
                ext = Path(e.file.name).suffix.lower()
                if ext not in [".png", ".jpg", ".jpeg", ".webp"]:
                    ui.notify("Formato inválido. Use PNG ou JPG.", type="negative")
                    return
                dest = UPLOAD_DIR / e.file.name
                with open(dest, "wb") as f:
                    f.write(await e.file.read())
                state["art_path"] = dest
                art_status.set_text(f"✔  Arte carregada: {e.file.name}")
                art_status.classes(remove="status-err", add="status-ok")
                art_preview.set_source(f"/uploads/{e.file.name}")
                art_preview.style("display:block")
                ui.notify("Arte carregada com sucesso!", type="positive")

            ui.upload(
                label="Selecionar arte (PNG / JPG / WEBP)",
                on_upload=handle_upload,
                auto_upload=True,
            ).classes("w-full")

        # ── STEP 3 — PROCESSAR ───────────────────────────────────────────
        with ui.element("div").classes("step-card w-full"):
            with ui.row().classes("items-center q-mb-md").style("border-bottom:1px solid #2a2a4a; padding-bottom:12px; gap:10px;"):
                ui.html('<span class="step-badge">3</span>')
                ui.label("Gerar Arte + Mockup").style("font-size:1.1rem; font-weight:700; color:#e2e8f0;")

            process_status = ui.label("Aguardando processamento...").classes("status-err q-mb-md")
            mockup_container = ui.element("div").classes("mockup-container w-full").style("display:none")
            with mockup_container:
                mockup_img = ui.image().classes("w-full")

            def process():
                if not state["art_path"]:
                    ui.notify("Faça o upload da arte primeiro.", type="warning")
                    return

                state["job_name"] = job_input.value.strip() or "pedido_001"
                state["shirt_color"] = hex_to_rgb(color_input.value)

                process_status.set_text("⏳  Processando...")
                process_status.classes(remove="status-err status-ok", add="status-warn")

                try:
                    state["piece_paths"] = apply_art_to_all(
                        art_path=state["art_path"],
                        shirt_color=state["shirt_color"],
                        job_name=state["job_name"],
                    )

                    state["mockup_path"] = generate_mockup(
                        piece_paths=state["piece_paths"],
                        job_name=state["job_name"],
                    )

                    process_status.set_text("✔  Mockup gerado com sucesso!")
                    process_status.classes(remove="status-warn status-err", add="status-ok")

                    mockup_img.set_source(f"/output/{state['mockup_path'].name}")
                    mockup_container.style("display:block")
                    ui.notify("Mockup gerado!", type="positive")

                except Exception as ex:
                    process_status.set_text(f"✖  Erro: {ex}")
                    process_status.classes(remove="status-warn status-ok", add="status-err")
                    ui.notify(f"Erro: {ex}", type="negative")

            ui.button("Gerar Arte + Mockup", on_click=process).classes("btn-primary")

        # ── STEP 4 — EXPORTAR ─────────────────────────────────────────────
        with ui.element("div").classes("step-card w-full"):
            with ui.row().classes("items-center q-mb-md").style("border-bottom:1px solid #2a2a4a; padding-bottom:12px; gap:10px;"):
                ui.html('<span class="step-badge">4</span>')
                ui.label("Exportar Arquivos").style("font-size:1.1rem; font-weight:700; color:#e2e8f0;")

            export_box = ui.element("div").style("display:none")
            with export_box:
                export_label = ui.html("")

            def export():
                if not state["piece_paths"]:
                    ui.notify("Nada processado ainda.", type="warning")
                    return

                files = list(state["piece_paths"].values())
                if state["mockup_path"]:
                    files.append(state["mockup_path"])

                export_dir = OUTPUT_DIR / state["job_name"]
                export_dir.mkdir(exist_ok=True)
                for f in files:
                    if Path(f).exists():
                        shutil.copy(f, export_dir / Path(f).name)

                lines = [f"📁 output/{state['job_name']}/"]
                for piece, path in state["piece_paths"].items():
                    lines.append(f"   • {piece}: {Path(path).name}")
                if state["mockup_path"]:
                    lines.append(f"   • mockup: {state['mockup_path'].name}")

                export_label.set_content(
                    f'<div class="export-box">' + "\n".join(lines) + "</div>"
                )
                export_box.style("display:block")
                ui.notify("Arquivos exportados com sucesso!", type="positive")

            ui.button("Exportar Arquivos Finais", on_click=export).classes("btn-success")


# Servir arquivos estáticos
from nicegui import app as nicegui_app
nicegui_app.add_static_files("/uploads", str(UPLOAD_DIR))
nicegui_app.add_static_files("/output", str(OUTPUT_DIR))

ui.run(
    title="Automação Gráfica — Camisetas",
    port=8081,
    storage_secret="tshirt_secret_key",
)
