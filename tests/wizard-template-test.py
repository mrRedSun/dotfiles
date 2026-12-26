#!/usr/bin/env python3
"""Test the library of skills/wizard/template.sh through a pseudo-terminal.

Pasted input, hidden prompts and leftover lines behave differently in a pipe,
so each case runs a small wizard in a real terminal and types into it.

Usage:
  tests/wizard-template-test.py              # the bash on PATH
  tests/wizard-template-test.py bash:3.2     # the same in a Docker image; 3.2
                                             # is the version macOS ships
"""

import os
import pty
import select
import shutil
import signal
import stat
import sys
import tempfile
import time
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
TEMPLATE = (REPO / "skills/wizard/template.sh").read_text()
MARKER = "# STAGES: author this section."
IMAGE = sys.argv[1] if len(sys.argv) > 1 else None
TIMEOUT = 20.0

# Not a key: the lines only have to look like one and be easy to search for.
KEY_LINES = ["-----BEGIN FAKE KEY-----", "FAKELINEONE", "y", "yes", "FAKELINETWO", "-----END FAKE KEY-----"]
KEY = "\n".join(KEY_LINES)
# Every program that the library calls. A PATH with only these has no browser.
TOOLS = "bash cat chmod cp dd dirname env grep mktemp mv readlink rm stty tail tput wc".split()

# The outer shell survives a Ctrl-C meant for the wizard, then reports.
RUN = "trap : INT; bash wizard.sh; echo \"EXIT $?\"; stty -a"


class Wizard:
    """One run of a wizard, in its own directory and its own terminal."""

    def __init__(self, stages: str, files: dict[str, str] | None = None, term: str = "xterm-256color") -> None:
        self.dir = Path(tempfile.mkdtemp(prefix="wizard-test-"))
        self.output = ""
        self.position = 0
        (self.dir / "bin").mkdir()
        (self.dir / "home").mkdir()
        gh = self.dir / "bin/gh"
        gh.write_text('#!/usr/bin/env bash\n[[ "$1" != secret ]] || cat > "gh-$3"\n')
        gh.chmod(0o755)
        for name, text in (files or {}).items():
            (self.dir / name).write_text(text)
        library = TEMPLATE[: TEMPLATE.index(MARKER)]
        (self.dir / "wizard.sh").write_text(f"{library}\nTOTAL_STAGES=1\n{stages}\necho FINISHED\n")
        self.term = term
        self.pid = 0
        self.fd = -1

    def start(self) -> "Wizard":
        if IMAGE:
            env = dict(os.environ)
            command = ["docker", "run", "--rm", "-it", "--user", f"{os.getuid()}:{os.getgid()}",
                       "-v", f"{self.dir}:/w", "-w", "/w", "-e", f"TERM={self.term}", "-e", "HOME=/w/home",
                       IMAGE, "bash", "-c", f'PATH="/w/bin:$PATH"; {RUN}']
        else:
            for tool in TOOLS:
                found = shutil.which(tool)
                if found:
                    (self.dir / "bin" / tool).symlink_to(found)
            env = {"PATH": str(self.dir / "bin"), "TERM": self.term, "HOME": str(self.dir / "home")}
            command = ["bash", "-c", RUN]
        self.pid, self.fd = pty.fork()
        if self.pid == 0:
            os.chdir(self.dir)
            os.execvpe(command[0], command, env)
        return self

    def read(self, wait: float) -> bool:
        if not select.select([self.fd], [], [], wait)[0]:
            return True
        try:
            data = os.read(self.fd, 65536)
        except OSError:  # Linux reports a closed terminal this way.
            return False
        self.output += data.decode(errors="replace")
        return bool(data)

    def expect(self, text: str) -> "Wizard":
        """Wait for text in the output after the last match."""
        deadline = time.monotonic() + TIMEOUT
        while text not in self.output[self.position:]:
            if not self.read(0.1) or time.monotonic() > deadline:
                raise AssertionError(f"never saw {text!r} in:\n{self.output}")
        self.position = self.output.index(text, self.position) + len(text)
        return self

    def send(self, text: str) -> "Wizard":
        # Terminals send a pasted newline as a carriage return.
        os.write(self.fd, text.replace("\n", "\r").encode())
        return self

    def end(self, status: int = 0) -> "Wizard":
        self.expect(f"EXIT {status}\r\n")
        self.expect("\n")
        deadline = time.monotonic() + TIMEOUT
        while self.read(0.1) and time.monotonic() < deadline:
            pass
        os.waitpid(self.pid, 0)
        self.pid = 0
        # Some versions of stty print each setting on its own line.
        assert "echo" in self.output[self.position:].split(), "the terminal was left without echo"
        assert not list(self.dir.glob(".env.*")), "a temporary copy of the env file was left behind"
        return self

    def file(self, name: str) -> str:
        return (self.dir / name).read_text()

    def close(self) -> None:
        if self.pid:
            os.kill(self.pid, signal.SIGKILL)
            os.waitpid(self.pid, 0)
        if self.fd >= 0:
            os.close(self.fd)
        shutil.rmtree(self.dir)


def no_key_in(wizard: Wizard) -> None:
    for line in ("BEGIN FAKE", "FAKELINE", "END FAKE"):
        assert line not in wizard.output, f"{line!r} was printed:\n{wizard.output}"


SECRET_THEN_CONFIRM = """
ask_secret TOKEN "Token:"
write_env TOKEN "$TOKEN"
ask NAME "Name:"
write_env NAME "$NAME"
if confirm "Delete it?"; then echo DELETED; else echo KEPT; fi
"""


def check_pasted_key(run, paste: str) -> None:
    wizard = run(SECRET_THEN_CONFIRM)
    wizard.expect("Token:").send(paste)
    wizard.expect("more than one line").expect("ask_secret_file")
    wizard.expect("Token:").send("one-line-token\n")
    wizard.expect("Name:").send("typed name\n")
    wizard.expect("Delete it?").send("no\n").expect("KEPT")
    wizard.end()
    assert wizard.file(".env") == "TOKEN=one-line-token\nNAME=typed name\n"
    assert "one-line-token" not in wizard.output
    no_key_in(wizard)


def test_pasted_key_without_final_newline(run) -> None:
    check_pasted_key(run, KEY)


def test_pasted_key_with_final_newline(run) -> None:
    check_pasted_key(run, KEY + "\n")


def test_pasted_key_longer_than_one_buffer(run) -> None:
    check_pasted_key(run, "\n".join(KEY_LINES[:1] + ["FAKELINE" + "x" * 60] * 45 + KEY_LINES[-1:]))


def test_paste_that_arrives_in_pieces(run) -> None:
    wizard = run(SECRET_THEN_CONFIRM)
    wizard.expect("Token:")
    for line in KEY_LINES:
        wizard.send(line + "\n")
        time.sleep(0.1)
    wizard.expect("more than one line").expect("Token:").send("t\n")
    wizard.expect("Name:").send("n\n").expect("Delete it?").send("\n").expect("KEPT").end()
    no_key_in(wizard)


def test_paste_into_visible_prompt(run) -> None:
    wizard = run('ask NAME "Name:"\nwrite_env NAME "$NAME"')
    wizard.expect("Name:").send("first\nsecond")
    wizard.expect("more than one line").expect("Name:").send("typed\n").end()
    assert wizard.file(".env") == "NAME=typed\n"


def test_input_typed_ahead_is_discarded(run) -> None:
    wizard = run('echo WAIT; read -r _ < go; confirm "Delete it?" && echo DELETED || echo KEPT', prepare=lambda d: os.mkfifo(d / "go"))
    wizard.expect("WAIT").send("yes\nyes")
    time.sleep(0.2)
    (wizard.dir / "go").write_text("\n")
    wizard.expect("Delete it?").send("no\n").expect("KEPT").end()


def test_confirm_needs_the_full_word(run) -> None:
    stages = 'for n in 1 2 3 4 5; do if confirm "Q$n"; then echo "$n PASSED"; else echo "$n STOPPED"; fi; done'
    wizard = run(stages)
    answers = {"1": ("y", "STOPPED"), "2": ("yep", "STOPPED"), "3": ("", "STOPPED"), "4": ("yes", "PASSED"), "5": ("YES", "PASSED")}
    for number, (answer, result) in answers.items():
        wizard.expect(f"Q{number}").send(answer + "\n").expect(f"{number} {result}")
    wizard.end()


def test_confirm_rejects_a_paste(run) -> None:
    wizard = run('confirm "Delete it?" && echo DELETED || echo KEPT')
    wizard.expect("Delete it?").send("yes\nyes\n").expect("more than one line")
    wizard.expect("Delete it?").send("yes\n").expect("DELETED").end()


def test_paste_into_pause(run) -> None:
    wizard = run('pause "Ready?"\nconfirm "Delete it?" && echo DELETED || echo KEPT')
    wizard.expect("Ready?").send("a\nyes\nyes").expect("Delete it?").send("\n").expect("KEPT").end()


def test_blank_lines_after_a_value_are_fine(run) -> None:
    wizard = run('ask_secret TOKEN "Token:"\nset_secret TOKEN "$TOKEN"')
    wizard.expect("Token:").send("abc def\n\n").end()
    assert wizard.file("gh-TOKEN") == "abc def"


def test_empty_answer(run) -> None:
    wizard = run('ask_secret TOKEN "Token:"\nask OLD "Old:"\nwrite_env TOKEN "$TOKEN"\nwrite_env OLD "$OLD"', {".env": "OLD=kept\n"})
    wizard.expect("Token:").send("\n").expect("needs a value").expect("Token:").send("abc\n")
    wizard.expect("Old:").expect("Enter keeps current").send("\n").end()
    assert wizard.file(".env") == "TOKEN=abc\nOLD=kept\n"


def test_end_of_input(run) -> None:
    wizard = run('ask NAME "Name:"')
    wizard.expect("Name:").send("\x04").expect("input ended").end(status=1)


def test_interrupt_at_hidden_prompt(run) -> None:
    wizard = run('ask_secret TOKEN "Token:"')
    wizard.expect("Token:").send("\x03")
    wizard.end(status=130)


def test_secret_file_paths(run) -> None:
    stages = """
for n in 1 2 3 4 5; do
  ask_secret_file KEY_FILE "Path $n:"
  [[ "$(cat "$KEY_FILE")" == "$(cat 'my key.pem')" && "$KEY_FILE" == /* ]] && echo "$n SAME"
done
write_env KEY_FILE "$KEY_FILE"
set_secret DEPLOY_KEY "$(cat "$KEY_FILE")"
ask_secret_file KEY_FILE "Path again:"
"""
    wizard = run(stages, {"my key.pem": KEY + "\n", "home/k.pem": KEY + "\n", "empty": ""})
    base = "/w" if IMAGE else str(wizard.dir)
    for number, path in enumerate(["my key.pem", f"{base}/my key.pem", "~/k.pem", f"'{base}/my key.pem'", f"{base}/my\\ key.pem"], 1):
        wizard.expect(f"Path {number}:").send(path + "\n").expect(f"{number} SAME")
    wizard.expect("Path again:").expect("Enter keeps current").send("missing\n").expect("no readable file")
    wizard.expect("Path again:").send("empty\n").expect("no readable file")
    wizard.expect("Path again:").send(KEY).expect("Enter the path of the file")
    wizard.expect("Path again:").send("\n").end()
    assert wizard.file(".env") == f"KEY_FILE={base}/my key.pem\n"
    assert wizard.file("gh-DEPLOY_KEY") == KEY


def test_write_env_refuses_a_newline(run) -> None:
    wizard = run("write_env KEY $'FAKELINEONE\\nFAKELINETWO'", {".env": "KEY=old\n"})
    wizard.expect("more than one line").end(status=1)
    assert wizard.file(".env") == "KEY=old\n"
    assert "FINISHED" not in wizard.output
    no_key_in(wizard)


def test_write_env_keeps_symlink_and_mode(run) -> None:
    def prepare(directory: Path) -> None:
        (directory / "real").mkdir()
        (directory / "real/env").write_text("A=1\nKEY=old\nB=2")
        (directory / "real/env").chmod(0o640)
        (directory / "link").symlink_to("real/env")
        (directory / ".env").symlink_to("link")
        (directory / "private").write_text("KEY=old\n")
        (directory / "private").chmod(0o600)

    wizard = run('write_env KEY new\nENV_FILE=private\nwrite_env KEY new\nENV_FILE=fresh\nwrite_env KEY new', prepare=prepare)
    wizard.end()
    assert (wizard.dir / ".env").is_symlink() and (wizard.dir / "link").is_symlink()
    assert wizard.file("real/env") == "A=1\nB=2\nKEY=new\n"
    modes = {name: stat.S_IMODE((wizard.dir / name).stat().st_mode) for name in ("real/env", "private", "fresh")}
    assert modes == {"real/env": 0o640, "private": 0o600, "fresh": 0o600}, modes
    assert wizard.file("private") == wizard.file("fresh") == "KEY=new\n"


def test_write_env_stops_at_a_symlink_loop(run) -> None:
    wizard = run("write_env KEY new", prepare=lambda d: (d / ".env").symlink_to(".env"))
    wizard.expect("leads back to itself").end(status=1)


def test_dumb_terminal_and_missing_browser(run) -> None:
    wizard = run('stage "One"\nopen_url "https://example.com"\nfinish', term="dumb")
    wizard.expect("Stage 1/1").expect("couldn't open a browser").expect("Setup complete").expect("FINISHED").end()


def test_answers_from_a_pipe(run) -> None:
    wizard = run('[[ -n "${INNER:-}" ]] || { printf "one\\ntwo\\nyes" | INNER=1 bash wizard.sh; exit; }\n'
                 'ask A "A:"\nask_secret B "B:"\nconfirm "Sure?" && write_env GOT "$A $B"')
    wizard.expect("FINISHED").end()
    assert wizard.file(".env") == "GOT=one two\n"


def main() -> int:
    failed = 0
    tests = [(name, test) for name, test in globals().items() if name.startswith("test_")]
    for name, test in tests:
        opened: list[Wizard] = []

        def run(stages, files=None, term="xterm-256color", prepare=None) -> Wizard:
            wizard = Wizard(stages, files, term)
            opened.append(wizard)
            if prepare:
                prepare(wizard.dir)
            return wizard.start()

        try:
            test(run)
            print(f"  ✅ {name}")
        except AssertionError as error:
            failed += 1
            print(f"  ❌ {name}: {error}")
        finally:
            for wizard in opened:
                wizard.close()
    print(f"{len(tests) - failed} of {len(tests)} passed with {IMAGE or 'the local bash'}.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
