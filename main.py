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

# Estado da sessão
state = {
    "art_path": None,
    "job_name": "pedido_001",
    "shirt_color": (255, 255, 255),
    "piece_paths": {},
    "mockup_path": None,
}

CSS = """
<style>
body { background: #0f0f1a; }
.main-card { background: #1a1a2e; border-radius: 12px; }
.section-title { color: #8234E9; font-weight: bold; font-size: 1.1rem; }
.status-ok { color: #4ade80; }
.status-err { color: #f87171; }
</style>
"""


def hex_to_rgb(hex_color: str) -> tuple:
    hex_color = hex_color.lstrip("#")
    return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))


@ui.page("/")
def index():
    ui.add_head_html(CSS)

    with ui.column().classes("w-full items-center q-pa-md"):
        ui.label("Automação Gráfica — Camisetas").classes("text-h5 text-white q-mb-md")

        with ui.card().classes("main-card w-full q-pa-lg"):

            # ── 1. DADOS DO PEDIDO ──────────────────────────────────────
            ui.label("1. Dados do Pedido").classes("section-title")
            ui.separator().classes("q-mb-sm")

            with ui.row().classes("w-full q-gutter-md q-mb-md"):
                job_input = ui.input(
                    label="Nome do pedido",
                    value=state["job_name"],
                    placeholder="ex: pedido_001",
                ).classes("col-grow")

                color_input = ui.color_input(
                    label="Cor da camiseta",
                    value="#ffffff",
                ).classes("col-auto")

            # ── 2. UPLOAD DA ARTE ────────────────────────────────────────
            ui.label("2. Upload da Arte").classes("section-title q-mt-md")
            ui.separator().classes("q-mb-sm")

            art_status = ui.label("Nenhuma arte carregada").classes("status-err")
            art_preview = ui.image().classes("q-mt-sm").style(
                "max-height:200px; display:none"
            )

            def handle_upload(e: events.UploadEventArguments):
                ext = Path(e.name).suffix.lower()
                if ext not in [".png", ".jpg", ".jpeg", ".webp"]:
                    ui.notify("Formato inválido. Use PNG ou JPG.", type="negative")
                    return
                dest = UPLOAD_DIR / e.name
                with open(dest, "wb") as f:
                    f.write(e.content.read())
                state["art_path"] = dest
                art_status.set_text(f"Arte carregada: {e.name}").classes(
                    remove="status-err", add="status-ok"
                )
                art_preview.set_source(f"/uploads/{e.name}")
                art_preview.style("display:block")
                ui.notify("Arte carregada com sucesso!", type="positive")

            ui.upload(
                label="Selecionar arte (PNG/JPG)",
                on_upload=handle_upload,
                auto_upload=True,
            ).classes("w-full")

            # ── 3. PROCESSAR ─────────────────────────────────────────────
            ui.label("3. Processar").classes("section-title q-mt-md")
            ui.separator().classes("q-mb-sm")

            process_status = ui.label("").classes("q-mb-sm")
            mockup_img = ui.image().classes("q-mt-sm w-full").style("display:none")

            def process():
                if not state["art_path"]:
                    ui.notify("Faça o upload da arte primeiro.", type="warning")
                    return

                state["job_name"] = job_input.value.strip() or "pedido_001"
                state["shirt_color"] = hex_to_rgb(color_input.value)

                process_status.set_text("Processando...").classes("text-yellow-400")

                try:
                    # Aplicar arte nas peças
                    state["piece_paths"] = apply_art_to_all(
                        art_path=state["art_path"],
                        shirt_color=state["shirt_color"],
                        job_name=state["job_name"],
                    )

                    # Gerar mockup
                    state["mockup_path"] = generate_mockup(
                        piece_paths=state["piece_paths"],
                        job_name=state["job_name"],
                    )

                    process_status.set_text("Processado com sucesso!").classes(
                        remove="text-yellow-400", add="status-ok"
                    )

                    mockup_src = f"/output/{state['mockup_path'].name}"
                    mockup_img.set_source(mockup_src)
                    mockup_img.style("display:block")
                    ui.notify("Mockup gerado!", type="positive")

                except Exception as ex:
                    process_status.set_text(f"Erro: {ex}").classes(
                        remove="text-yellow-400", add="status-err"
                    )
                    ui.notify(f"Erro ao processar: {ex}", type="negative")

            ui.button("Gerar Arte + Mockup", on_click=process, icon="auto_fix_high").classes(
                "bg-purple-700 text-white q-mb-md"
            )

            # ── 4. EXPORTAR ──────────────────────────────────────────────
            ui.label("4. Exportar Arquivos").classes("section-title q-mt-md")
            ui.separator().classes("q-mb-sm")

            export_info = ui.label("Processe primeiro para exportar.").classes("text-grey-5")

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

                info_lines = [f"Exportado para: output/{state['job_name']}/"]
                for piece, path in state["piece_paths"].items():
                    info_lines.append(f"  • {piece}: {Path(path).name}")
                if state["mockup_path"]:
                    info_lines.append(f"  • mockup: {state['mockup_path'].name}")

                export_info.set_text("\n".join(info_lines)).classes(
                    remove="text-grey-5", add="status-ok"
                )
                ui.notify("Arquivos exportados com sucesso!", type="positive")

            ui.button("Exportar Arquivos Finais", on_click=export, icon="download").classes(
                "bg-green-700 text-white"
            )


app = ui.run(
    title="Automação Gráfica — Camisetas",
    port=8081,
    storage_secret="tshirt_secret_key",
)

# Servir arquivos de upload e output
from nicegui import app as nicegui_app
nicegui_app.add_static_files("/uploads", str(UPLOAD_DIR))
nicegui_app.add_static_files("/output", str(OUTPUT_DIR))
