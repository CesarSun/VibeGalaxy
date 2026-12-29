"""Owner's control panel: one button for each recurring task, no commands to type.

Open it with a double click on `Painel.bat`. Only the standard library (tkinter). The texts are in
Portuguese because this is a local tool for the owner, not part of the site.

`Tasks` does the work and never touches the window, so it can be tested; `Panel` is the window.
Nothing leaves this computer except `send`, which always asks first.
"""

from __future__ import annotations

import os
import queue
import re
import socket
import subprocess
import sys
import threading
import time
import tkinter as tk
import webbrowser
from collections.abc import Callable
from pathlib import Path
from tkinter import filedialog, messagebox, scrolledtext, simpledialog, ttk

ROOT = Path(__file__).resolve().parent.parent
PYTHON = Path(sys.executable).with_name("python.exe" if os.name == "nt" else "python")
HOST, SITE_PORT, DB_PORT = "127.0.0.1", 8000, 5433
SITE = f"http://{HOST}:{SITE_PORT}/pt-br/"
MAIN = "main"
HOME = "https://github.com/CesarSun/VibeGalaxy"  # suggested, never used without the owner's yes
GITHUB = re.compile(r"https://github\.com/[\w.-]+/[\w.-]+/?")
ACCOUNT = "escanor@vibegalaxy.local"  # the owner's account on this computer
NO_WINDOW: int = getattr(subprocess, "CREATE_NO_WINDOW", 0)
Log = Callable[[str], None]


class Failure(Exception):
    """Something the owner must read, already in plain words."""


def is_open(port: int) -> bool:
    with socket.socket() as probe:
        probe.settimeout(0.3)
        return probe.connect_ex((HOST, port)) == 0


class Tasks:
    def __init__(self, log: Log, root: Path = ROOT) -> None:
        self.log = log
        self.root = root
        self.site: subprocess.Popen[str] | None = None
        self.env = {
            **os.environ,
            "PYTHONUTF8": "1",
            "PYTHONUNBUFFERED": "1",
            "GIT_TERMINAL_PROMPT": "0",  # sign-in opens its own window; never wait for a hidden prompt
        }

    # --- Running things ---

    def _start(self, cmd: list[str]) -> subprocess.Popen[str]:
        return subprocess.Popen(
            cmd,
            cwd=self.root,
            env=self.env,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
            creationflags=NO_WINDOW,
        )

    def _run(self, cmd: list[str], problem: str) -> None:
        process = self._start(cmd)
        for line in process.stdout or ():
            self.log(line.rstrip())
        if process.wait() != 0:
            raise Failure(problem)

    def _python(self, *args: str, problem: str) -> None:
        self._run([str(PYTHON), *args], problem)

    def _ask_git(self, *args: str) -> str:
        found = subprocess.run(
            ["git", *args],
            cwd=self.root,
            env=self.env,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            creationflags=NO_WINDOW,
            check=False,
        )
        return found.stdout.strip() if found.returncode == 0 else ""

    # --- Site and database ---

    def start_database(self) -> None:
        if not is_open(DB_PORT):
            self.log("Ligando o banco de dados…")
            self._python("scripts/db/localpg.py", "start", problem="O banco de dados não ligou.")

    def update_database(self) -> None:
        self.start_database()
        self.log("Atualizando o banco de dados…")
        self._python("manage.py", "migrate", problem="O banco de dados não foi atualizado.")

    def examples(self, remove: bool = False) -> None:
        """Example creations in the local database (never in production)."""
        self.start_database()
        self.log("Tirando os exemplos…" if remove else "Criando os exemplos…")
        args = ("--remove",) if remove else ()
        self._python("manage.py", "vg_examples", *args, problem="Os exemplos não foram feitos.")

    def import_catalog(self, path: Path, check: bool) -> list[str]:
        """A batch of the initial catalog (D-095). `check` reads and reports, creating nothing."""
        self.start_database()
        self.log("Conferindo a planilha…" if check else "Publicando as páginas…")
        args = ["manage.py", "vg_import_catalog", str(path), *(["--check"] if check else [])]
        lines: list[str] = []

        def keep(line: str) -> None:
            lines.append(line)
            self.log(line)

        process = self._start([str(PYTHON), *args])
        for line in process.stdout or ():
            keep(line.rstrip())
        if process.wait() != 0:
            raise Failure("A planilha não foi lida." if check else "O lote não foi importado.")
        return lines

    def open_site(self) -> None:
        if is_open(SITE_PORT):
            if self.site is None:
                raise Failure(
                    "O site já está aberto fora deste painel, talvez com uma versão antiga. "
                    "Feche a outra janela preta e clique de novo."
                )
            self.log("O site já está aberto.")
            return
        self.update_database()
        self.log("Preparando os textos…")
        self._python("scripts/i18n.py", "compile", problem="Os textos traduzidos não foram preparados.")
        self.log("Abrindo o site…")
        cmd = [str(PYTHON), "manage.py", "runserver", f"{HOST}:{SITE_PORT}", "--noreload"]
        self.site = self._start(cmd)
        threading.Thread(target=self._follow, args=(self.site,), daemon=True).start()
        deadline = time.monotonic() + 40
        while not is_open(SITE_PORT):
            if self.site.poll() is not None or time.monotonic() > deadline:
                self.close_site()
                raise Failure("O site não abriu. O motivo está nas últimas linhas acima.")
            time.sleep(0.3)
        self.log(f"Site aberto em {SITE}")

    def _follow(self, process: subprocess.Popen[str]) -> None:
        """What the site prints, including the local e-mails."""
        for line in process.stdout or ():
            self.log(line.rstrip())

    def close_site(self) -> None:
        if self.site is not None and self.site.poll() is None:
            self.site.terminate()
            self.site.wait(10)
            self.log("Site fechado.")
        self.site = None

    def set_password(self, email: str, password: str) -> None:
        """The password goes through standard input: never in a command nor in the log."""
        self.start_database()
        process = subprocess.run(
            [str(PYTHON), "manage.py", "vg_set_password", email],
            cwd=self.root,
            env=self.env,
            input=password + "\n",
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            creationflags=NO_WINDOW,
            check=False,
        )
        if process.returncode != 0:
            lines = process.stderr.strip().splitlines()
            raise Failure(lines[-1].removeprefix("CommandError: ") if lines else "A senha não foi trocada.")
        self.log(process.stdout.strip())

    def set_github_app(self, slug: str, client_id: str, secret: str) -> None:
        """Keep the GitHub App settings in .env (outside Git). Values are never shown."""
        values = {
            "VG_GITHUB_APP_SLUG": slug.strip().removeprefix("https://github.com/apps/").strip("/"),
            "VG_GITHUB_APP_CLIENT_ID": client_id.strip(),
            "VG_GITHUB_APP_CLIENT_SECRET": secret.strip(),
        }
        if not all(values.values()) or any(re.search(r"\s", v) for v in values.values()):
            raise Failure("Preencha os três campos, sem espaços.")
        self._keep_in_env(values)
        self.log("Chaves do GitHub guardadas no .env. Feche e abra o site para valerem.")

    def set_contact(self, name: str, email: str) -> None:
        """Who answers for the site in the Terms and Privacy pages (kept in .env, outside Git)."""
        name, email = " ".join(name.split()), email.strip()
        if not name or "\n" in name or not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
            raise Failure("Escreva um nome e um e-mail válido.")
        self._keep_in_env({"VG_OPERATOR_NAME": name, "VG_CONTACT_EMAIL": email})
        self.log("Nome e e-mail dos Termos guardados. Feche e abra o site para valerem.")

    def _keep_in_env(self, values: dict[str, str]) -> None:
        env = self.root / ".env"
        lines = env.read_text(encoding="utf-8").splitlines() if env.exists() else []
        kept = [line for line in lines if line.split("=", 1)[0].strip() not in values]
        kept += [f"{key}={value}" for key, value in values.items()]
        env.write_text("\n".join(kept) + "\n", encoding="utf-8")

    def test_guide(self) -> Path:
        guide = self.root / "docs" / "testes" / "roteiro.html"
        if not guide.exists():
            raise Failure("O roteiro de testes não foi encontrado.")
        return guide

    def latest_sketch(self) -> Path:
        found = sorted(
            (self.root / "design" / "referencias").glob("*-blocos.html"), key=lambda f: f.stat().st_mtime
        )
        if not found:
            raise Failure("Não há esboços para mostrar.")
        return found[-1]

    def check(self) -> None:
        self.start_database()
        self._python("scripts/check.py", problem="Alguma verificação falhou. Veja a lista acima.")

    # --- Versions (git) ---

    def branch(self) -> str:
        return self._ask_git("branch", "--show-current")

    def branches(self) -> list[str]:
        return self._ask_git("branch", "--format=%(refname:short)").splitlines()

    def unsaved(self) -> int:
        return len(self._ask_git("status", "--porcelain").splitlines())

    def address(self) -> str:
        return self._ask_git("remote", "get-url", "origin")

    def save(self, message: str) -> None:
        """Commit everything, after checking that no password or key goes in."""
        message = " ".join(message.split())
        if not message:
            raise Failure("Escreva em poucas palavras o que mudou.")
        if not self.unsaved():
            raise Failure("Não há nada novo para salvar.")
        self._run(["git", "add", "-A"], "Não foi possível separar as mudanças.")
        self._python(
            "scripts/check_secrets.py",
            problem="Parece haver uma senha ou chave nos arquivos. Nada foi salvo.",
        )
        self._run(["git", "commit", "-m", message], "A versão não foi salva.")
        self.log("Versão salva neste computador.")

    def join(self, branch: str) -> None:
        """Bring another branch into the main one. A conflict undoes the attempt."""
        if branch == MAIN or branch not in self.branches():
            raise Failure("Escolha uma linha de trabalho que exista e não seja a principal.")
        if self.unsaved():
            raise Failure("Há mudanças não salvas. Clique antes em “Salvar versão”.")
        before = self.branch()
        if before != MAIN:
            self._run(["git", "switch", MAIN], "Não foi possível ir para a versão principal.")
        try:
            self._run(["git", "merge", "--no-edit", branch], "")
        except Failure as error:
            self._ask_git("merge", "--abort")
            if before != MAIN:
                self._ask_git("switch", before)
            raise Failure(
                "As duas versões mudaram os mesmos trechos. Desfiz a tentativa e nada se perdeu; "
                "peça ajuda à IA para juntar."
            ) from error
        self.log(f"“{branch}” agora faz parte da versão principal.")

    def save_and_send(self, message: str) -> None:
        """The usual way to save: a version on this computer, then the copy on GitHub.
        With nothing new, it only sends what was saved before."""
        if not self.address():
            raise Failure("Falta o endereço do projeto no GitHub.")
        if self.unsaved():
            self.save(message)
        self.send()

    def set_address(self, address: str) -> None:
        address = address.strip()
        if not GITHUB.fullmatch(address):
            raise Failure("O endereço precisa ser como https://github.com/seu-usuario/seu-projeto")
        action = "set-url" if self.address() else "add"
        self._run(["git", "remote", action, "origin", address], "O endereço não foi guardado.")

    def send(self) -> None:
        if not self.address():
            raise Failure("Falta o endereço do projeto no GitHub.")
        self._python(
            "scripts/check_secrets.py",
            problem="Parece haver uma senha ou chave nos arquivos. Nada foi enviado.",
        )
        self.log("Enviando para o GitHub… se abrir uma janela de entrada, entre na sua conta.")
        self._run(["git", "push", "-u", "origin", "HEAD"], "O envio não funcionou. Veja o motivo acima.")
        self.log("Enviado para o GitHub.")


class Panel:
    PAGES = (
        ("Publicar", "publish/"),
        ("Suas criações", "accounts/creations/"),
        ("Seu perfil e equipe", "accounts/"),
        ("Fila da equipe", "manage/moderation/"),
        ("Categorias", "manage/categories/"),
    )

    def __init__(self, window: tk.Tk) -> None:
        self.window = window
        self.lines: queue.Queue[Callable[[], None]] = queue.Queue()
        self.tasks = Tasks(self._log)
        self.busy = False
        self.buttons: list[ttk.Button] = []
        window.title("Painel do VibeGalaxy")
        window.minsize(640, 560)
        window.protocol("WM_DELETE_WINDOW", self._quit)
        body = ttk.Frame(window, padding=16)
        body.pack(fill="both", expand=True)
        self.status = tk.StringVar(value="Conferindo…")
        ttk.Label(body, textvariable=self.status, font=("Segoe UI", 11, "bold")).pack(
            anchor="w", pady=(0, 10)
        )
        self._group(
            body,
            "Site",
            (
                ("Abrir o site", self._open),
                ("Fechar o site", lambda: self._do("Fechar o site", self.tasks.close_site)),
                ("Atualizar o banco", lambda: self._do("Atualizar o banco", self.tasks.update_database)),
                ("Criar exemplos", lambda: self._do("Criar exemplos", self.tasks.examples)),
                (
                    "Tirar exemplos",
                    lambda: self._do("Tirar exemplos", lambda: self.tasks.examples(remove=True)),
                ),
                ("Conferir tudo (demora)", lambda: self._do("Conferir tudo", self.tasks.check)),
            ),
        )
        self._group(
            body,
            "Ir para (com o site aberto)",
            tuple((label, lambda path=path: self._visit(path)) for label, path in self.PAGES),
        )
        self._group(
            body,
            "Versões",
            (
                ("Salvar e enviar", self._save_and_send),
                ("Salvar só aqui", self._save),
                ("Juntar na principal", self._join),
                ("Enviar para o GitHub", self._send),
            ),
        )
        self._group(
            body,
            "Outros",
            (
                ("Roteiro de testes", self._guide),
                ("Ver o esboço mais recente", self._sketch),
                ("Trocar minha senha do site", self._password),
                ("Guardar chaves do GitHub", self._github_app),
                ("Nome e e-mail dos Termos", self._contact),
                ("Importar lote do catálogo", self._import_catalog),
            ),
        )
        ttk.Label(body, text="O que está acontecendo").pack(anchor="w", pady=(6, 4))
        self.output = scrolledtext.ScrolledText(
            body, height=14, state="disabled", font=("Consolas", 9), wrap="word"
        )
        self.output.pack(fill="both", expand=True)
        threading.Thread(target=self._watch, daemon=True).start()
        self._drain()

    def _group(self, body: ttk.Frame, title: str, items: tuple[tuple[str, Callable[[], None]], ...]) -> None:
        frame = ttk.LabelFrame(body, text=title, padding=8)
        frame.pack(fill="x", pady=(0, 8))
        for column, (label, action) in enumerate(items):
            button = ttk.Button(frame, text=label, command=action)
            button.grid(row=0, column=column, sticky="ew", padx=4, ipady=6)
            frame.columnconfigure(column, weight=1, uniform="buttons")
            self.buttons.append(button)

    # --- Between the worker and the window (tkinter only accepts calls from its own thread) ---

    def _log(self, text: str) -> None:
        self.lines.put(lambda: self._write(text))

    def _write(self, text: str) -> None:
        self.output.configure(state="normal")
        self.output.insert("end", text + "\n")
        if int(self.output.index("end").split(".")[0]) > 2000:
            self.output.delete("1.0", "500.0")
        self.output.configure(state="disabled")
        self.output.see("end")

    def _drain(self) -> None:
        while not self.lines.empty():
            self.lines.get()()
        self.window.after(100, self._drain)

    def _watch(self) -> None:
        while True:
            site = "Site aberto" if is_open(SITE_PORT) else "Site fechado"
            base = "banco ligado" if is_open(DB_PORT) else "banco desligado"
            unsaved = self.tasks.unsaved()
            saved = f"{unsaved} arquivo(s) sem salvar" if unsaved else "tudo salvo"
            text = f"{site}  ·  {base}  ·  {saved}"
            self.lines.put(lambda text=text: self.status.set(text))  # type: ignore[misc]
            time.sleep(4)

    def _do(self, name: str, action: Callable[[], None], after: Callable[[], None] | None = None) -> None:
        if self.busy:
            return
        self._set_busy(True)
        self._write(f"\n— {name} —")

        def work() -> None:
            problem = ""
            try:
                action()
            except Failure as error:
                problem = str(error)
            except Exception as error:  # the window must always come back
                problem = f"Erro inesperado: {error}"
            self.lines.put(lambda: self._finish(name, problem, after))

        threading.Thread(target=work, daemon=True).start()

    def _finish(self, name: str, problem: str, after: Callable[[], None] | None) -> None:
        self._set_busy(False)
        if problem:
            self._write(f"✗ {problem}")
            messagebox.showwarning(name, problem, parent=self.window)
        else:
            self._write("✓ Pronto.")
            if after is not None:
                after()

    def _set_busy(self, busy: bool) -> None:
        self.busy = busy
        for button in self.buttons:
            button.state(["disabled" if busy else "!disabled"])

    # --- Buttons that ask something first ---

    def _visit(self, path: str = "") -> None:
        if is_open(SITE_PORT):
            webbrowser.open(SITE + path)
        else:
            messagebox.showinfo("Site fechado", "Clique antes em “Abrir o site”.", parent=self.window)

    def _open(self) -> None:
        self._do("Abrir o site", self.tasks.open_site, self._visit)

    def _sketch(self) -> None:
        try:
            webbrowser.open(self.tasks.latest_sketch().as_uri())
        except Failure as error:
            messagebox.showwarning("Esboço", str(error), parent=self.window)

    def _guide(self) -> None:
        try:
            webbrowser.open(self.tasks.test_guide().as_uri())
        except Failure as error:
            messagebox.showwarning("Roteiro de testes", str(error), parent=self.window)

    def _password(self) -> None:
        title = "Trocar minha senha do site"
        email = simpledialog.askstring(
            title, "E-mail da conta (só neste computador):", initialvalue=ACCOUNT, parent=self.window
        )
        if not email:
            return
        first = simpledialog.askstring(title, "Senha nova:", show="•", parent=self.window)
        if not first:
            return
        if simpledialog.askstring(title, "Repita a senha nova:", show="•", parent=self.window) != first:
            messagebox.showwarning(
                title, "As duas senhas ficaram diferentes. Nada mudou.", parent=self.window
            )
            return
        self._do(title, lambda: self.tasks.set_password(email.strip(), first))

    def _github_app(self) -> None:
        title = "Guardar chaves do GitHub"
        slug = simpledialog.askstring(
            title, "Nome curto do App (o fim de github.com/apps/…):", parent=self.window
        )
        if not slug:
            return
        client_id = simpledialog.askstring(title, "Client ID:", parent=self.window)
        if not client_id:
            return
        secret = simpledialog.askstring(title, "Client secret:", show="•", parent=self.window)
        if not secret:
            return
        self._do(title, lambda: self.tasks.set_github_app(slug, client_id, secret))

    def _contact(self) -> None:
        title = "Nome e e-mail dos Termos"
        name = simpledialog.askstring(
            title, "Quem responde pelo site (ex.: VibeGalaxy):", initialvalue="VibeGalaxy", parent=self.window
        )
        if not name:
            return
        email = simpledialog.askstring(
            title, "E-mail de contato que aparece nas páginas:", parent=self.window
        )
        if not email:
            return
        self._do(title, lambda: self.tasks.set_contact(name, email))

    def _import_catalog(self) -> None:
        title = "Importar lote do catálogo"
        chosen = filedialog.askopenfilename(
            title="Escolha a planilha do lote (.csv)",
            initialdir=ROOT / "docs" / "catalogo",
            filetypes=[("Planilha CSV", "*.csv")],
            parent=self.window,
        )
        if not chosen:
            return
        path = Path(chosen)
        found: list[str] = []

        def check() -> None:
            found[:] = self.tasks.import_catalog(path, check=True)

        def confirm() -> None:
            ready = next((line for line in found if line.startswith("Prontas")), "")
            if ready.endswith(": 0"):
                messagebox.showinfo(title, "Nada novo para publicar nesta planilha.", parent=self.window)
                return
            text = "\n".join(line for line in found if not line.startswith("  ")) + (
                "\n\nPublicar agora as páginas prontas? Elas entram no site como páginas da comunidade."
            )
            if messagebox.askyesno(title, text, parent=self.window):
                self._do(title, publish)

        def publish() -> None:
            self.tasks.import_catalog(path, check=False)

        self._do("Conferir a planilha", check, after=confirm)

    def _save(self) -> None:
        message = simpledialog.askstring(
            "Salvar versão", "O que mudou, em poucas palavras?", parent=self.window
        )
        if message is not None:
            self._do("Salvar versão", lambda: self.tasks.save(message))

    def _join(self) -> None:
        others = [name for name in self.tasks.branches() if name != MAIN]
        if not others:
            text = "Só existe a versão principal, então não há o que juntar."
            messagebox.showinfo("Juntar na principal", text, parent=self.window)
            return
        current = self.tasks.branch()
        branch = simpledialog.askstring(
            "Juntar na principal",
            "Qual linha de trabalho entra na principal?\n\n" + "\n".join(others),
            initialvalue=current if current in others else others[0],
            parent=self.window,
        )
        if branch:
            self._do("Juntar na principal", lambda: self.tasks.join(branch.strip()))

    def _ensure_address(self, title: str) -> bool:
        """Asks once for the project's address on GitHub. False when the owner gave up."""
        if self.tasks.address():
            return True
        address = simpledialog.askstring(
            title,
            "Crie no GitHub um projeto vazio e privado chamado VibeGalaxy.\n"
            "Se usou outro nome, corrija o endereço abaixo:",
            initialvalue=HOME,
            parent=self.window,
        )
        if not address:
            return False
        try:
            self.tasks.set_address(address)
        except Failure as error:
            messagebox.showwarning(title, str(error), parent=self.window)
            return False
        return True

    def _save_and_send(self) -> None:
        title = "Salvar e enviar"
        if not self._ensure_address(title):
            return
        message = ""
        if self.tasks.unsaved():
            message = (
                simpledialog.askstring(title, "O que mudou, em poucas palavras?", parent=self.window) or ""
            )
            if not message.strip():
                return
        self._do(title, lambda: self.tasks.save_and_send(message))

    def _send(self) -> None:
        if not self.tasks.address():
            address = simpledialog.askstring(
                "Enviar para o GitHub",
                "Crie no GitHub um projeto vazio e privado chamado VibeGalaxy.\n"
                "Se usou outro nome, corrija o endereço abaixo:",
                initialvalue=HOME,
                parent=self.window,
            )
            if not address:
                return
            try:
                self.tasks.set_address(address)
            except Failure as error:
                messagebox.showwarning("Enviar para o GitHub", str(error), parent=self.window)
                return
        unsaved = self.tasks.unsaved()
        text = f"Enviar as versões salvas para:\n{self.tasks.address()}\n\n"
        text += "Se esse projeto for público no GitHub, qualquer pessoa verá o código."
        if unsaved:
            text += f"\n\nAtenção: {unsaved} arquivo(s) sem salvar não vão junto."
        if messagebox.askyesno("Enviar para o GitHub", text, parent=self.window):
            self._do("Enviar para o GitHub", self.tasks.send)

    def _quit(self) -> None:
        if self.busy and not messagebox.askyesno(
            "Fechar o painel", "Há uma tarefa em andamento. Fechar mesmo assim?", parent=self.window
        ):
            return
        self.tasks.close_site()
        self.window.destroy()


def main() -> None:
    window = tk.Tk()
    Panel(window)
    window.mainloop()


if __name__ == "__main__":
    main()
