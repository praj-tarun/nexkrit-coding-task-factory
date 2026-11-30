"""Run repository commands inside containers, through the plain `docker` command line.

Two kinds of run:

- `ensure_image` builds one environment image per repository and commit. It has network
  access, because it installs dependencies.
- `run` executes a test command against a working copy mounted at /repo. It has no network
  access, and limits on CPU, memory, process count and wall time.

Generated code only ever runs through `run`.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import time
import uuid
from dataclasses import dataclass
from pathlib import Path

from ..repo.git import CmdResult
from .recipe import Recipe

REPO_DIR = "/repo"
CA_PATH = "/etc/ssl/certs/ca-certificates.crt"
CA_ENV = ("SSL_CERT_FILE", "REQUESTS_CA_BUNDLE", "PIP_CERT", "CURL_CA_BUNDLE",
          "GIT_SSL_CAINFO", "NODE_EXTRA_CA_CERTS")
EXTRA_ROOT_PATH = "/tmp/tf-extra-root.pem"
TRUSTSTORE = "/opt/tf-cacerts"
# Exit codes that say nothing about the tests: docker itself failed (125), the shell could not start
# the command (126, 127), or the process was killed (137 out of memory or kill, 139 crash, 143 terminated).
ENV_ERROR_CODES = {125, 126, 127, 137, 139, 143}


class SandboxError(RuntimeError):
    pass


@dataclass(frozen=True)
class SandboxConfig:
    docker: str = "docker"
    cpus: str = "4"
    memory: str = "4g"
    pids: int = 2048
    # Only for networks that re-sign HTTPS. Both are optional and stay outside the repository.
    ca_bundle: Path | None = None  # full bundle, mounted while dependencies are installed
    ca_root: Path | None = None  # the one extra root, imported into the Java trust store

    @classmethod
    def from_env(cls, env: dict[str, str] | None = None) -> "SandboxConfig":
        env = os.environ if env is None else env

        def path(key: str) -> Path | None:
            value = env.get(key)
            return Path(value).expanduser() if value else None

        docker = env.get("TASK_FACTORY_DOCKER") or shutil.which("docker")
        if not docker:
            local = Path.home() / ".local" / "bin" / "docker"
            docker = str(local) if local.exists() else "docker"
        return cls(docker=docker, ca_bundle=path("TASK_FACTORY_CA_BUNDLE"), ca_root=path("TASK_FACTORY_CA_ROOT"))


class Sandbox:
    def __init__(self, config: SandboxConfig | None = None):
        self.config = config or SandboxConfig.from_env()
        self._cpus: str | None = None

    def cpus(self) -> str:
        """The CPU limit for a run: the configured one, or all the docker host has if that is fewer
        (a hosted CI runner may have two; asking docker for more is an error)."""
        if self._cpus is None:
            self._cpus = self.config.cpus
            try:
                found = self._docker("info", "--format", "{{.NCPU}}", timeout=20)
                if found.returncode == 0 and float(found.stdout.strip()) < float(self.config.cpus):
                    self._cpus = found.stdout.strip()
            except (SandboxError, subprocess.TimeoutExpired, ValueError):
                pass
        return self._cpus

    # -- low level -------------------------------------------------------------------------

    def _docker(self, *args: str, timeout: int = 120) -> subprocess.CompletedProcess:
        try:
            return subprocess.run([self.config.docker, *args], capture_output=True, text=True, timeout=timeout)
        except FileNotFoundError as exc:
            raise SandboxError(f"docker command not found: {self.config.docker}") from exc

    def available(self) -> bool:
        try:
            return self._docker("version", "--format", "{{.Server.Version}}", timeout=20).returncode == 0
        except (SandboxError, subprocess.TimeoutExpired):
            return False

    def image_exists(self, tag: str) -> bool:
        return self._docker("image", "inspect", tag).returncode == 0

    def image_id(self, tag: str) -> str | None:
        done = self._docker("image", "inspect", "--format", "{{.Id}}", tag)
        return done.stdout.strip() if done.returncode == 0 else None

    def _remove(self, name: str) -> None:
        """Stop and remove a container, if it is there. Never raises: it runs while something else went wrong."""
        try:
            self._docker("rm", "-f", name, timeout=60)
        except (SandboxError, subprocess.TimeoutExpired):
            pass

    def _run_container(self, args: list[str], name: str, timeout: int) -> CmdResult:
        start = time.monotonic()
        try:
            proc = subprocess.run([self.config.docker, *args], capture_output=True, text=True, timeout=timeout)
            return CmdResult(proc.returncode, proc.stdout + proc.stderr, time.monotonic() - start)
        except subprocess.TimeoutExpired as exc:
            self._remove(name)
            out = exc.stdout or ""
            if isinstance(out, bytes):
                out = out.decode(errors="replace")
            return CmdResult(None, out + "\n[timeout]", time.monotonic() - start)
        except BaseException:
            # Ctrl-C or any other failure stops the docker client, not the container: remove it as well.
            self._remove(name)
            raise

    def _base_args(self, name: str, workdir: Path, env: dict[str, str]) -> list[str]:
        cfg = self.config
        # The container runs as the image's own user, root in every recipe: the setup installed the dependencies
        # as root (the Maven repository, node_modules, site-packages), and a test run may still write there or
        # to root's home. On Linux, files a run writes into the copy therefore belong to root, and removing the
        # copy afterwards may leave them behind.
        # TF_CPUS tells the commands inside how many CPUs they may use, so a recipe can size its parallel
        # test workers to the machine it runs on (four on a laptop, two on a small CI runner).
        # The label marks every container the factory starts, so leftovers can be found with
        # `docker ps -a --filter label=task-factory=1`.
        args = ["--name", name, "--label", "task-factory=1", "--cpus", self.cpus(), "--memory", cfg.memory, "--pids-limit", str(cfg.pids),
                "-e", f"TF_CPUS={max(1, int(float(self.cpus())))}",
                "-v", f"{workdir.resolve()}:{REPO_DIR}", "-w", REPO_DIR,
                # The mounted copy belongs to another user as far as git inside the container can tell.
                "-e", "GIT_CONFIG_COUNT=1", "-e", "GIT_CONFIG_KEY_0=safe.directory", "-e", "GIT_CONFIG_VALUE_0=*"]
        dot_git = workdir.resolve() / ".git"
        if dot_git.exists():
            # Read-only inside: git on the host later runs in this copy, and a config written here (a file
            # monitor, a hook) would run on the host. Nothing inside needs to write it.
            args += ["-v", f"{dot_git}:{REPO_DIR}/.git:ro"]
        for key, value in env.items():
            args += ["-e", f"{key}={value}"]
        return args

    # -- environment image -----------------------------------------------------------------

    def ensure_image(self, recipe: Recipe, workdir: Path, rebuild: bool = False) -> tuple[str, CmdResult | None]:
        """Build the environment image for `recipe` unless it exists. `workdir` is a clean
        copy of the repository at the recipe's commit. Returns (tag, build result or None)."""
        tag = recipe.image_tag
        if not rebuild and self.image_exists(tag):
            return tag, None

        cfg = self.config
        name = f"tf-build-{uuid.uuid4().hex[:10]}"
        env = dict(recipe.env)
        setup = list(recipe.setup) or ["true"]
        args = ["run", *self._base_args(name, workdir, env)]
        if cfg.ca_bundle:
            args += ["-v", f"{cfg.ca_bundle.resolve()}:{CA_PATH}:ro"]
            for key in CA_ENV:
                args += ["-e", f"{key}={CA_PATH}"]
        if recipe.java_truststore and cfg.ca_root:
            args += ["-v", f"{cfg.ca_root.resolve()}:{EXTRA_ROOT_PATH}:ro",
                     "-e", f"JAVA_TOOL_OPTIONS=-Djavax.net.ssl.trustStore={TRUSTSTORE} "
                           "-Djavax.net.ssl.trustStorePassword=changeit"]
            setup.insert(0, (
                f'JAVA_TOOL_OPTIONS= cp "$JAVA_HOME/lib/security/cacerts" {TRUSTSTORE} && '
                f"JAVA_TOOL_OPTIONS= keytool -importcert -noprompt -trustcacerts -alias tf-extra-root "
                f"-file {EXTRA_ROOT_PATH} -keystore {TRUSTSTORE} -storepass changeit"))
        args += [recipe.image, "sh", "-ec", "\n".join(setup)]

        result = self._run_container(args, name, recipe.timeout_s)
        try:
            if result.exit_code != 0:
                raise SandboxError(f"environment setup for {recipe.name} failed "
                                   f"(exit {result.exit_code}):\n{result.output[-3000:]}")
            done = self._docker("commit", name, tag, timeout=600)
            if done.returncode != 0:
                raise SandboxError(f"docker commit failed: {done.stderr}")
        finally:
            self._remove(name)
        return tag, result

    # -- test runs -------------------------------------------------------------------------

    def run(self, image: str, workdir: Path, command: str, timeout: int,
            env: dict[str, str] | None = None) -> CmdResult:
        """Run `command` in `workdir` (mounted at /repo) with the network switched off."""
        name = f"tf-run-{uuid.uuid4().hex[:10]}"
        args = ["run", "--rm", "--network", "none", *self._base_args(name, workdir, env or {}),
                image, "sh", "-c", command]
        return self._run_container(args, name, timeout)
