"""Terminal session shown on the GitHub profile. Every fact comes from the CV."""
from dataclasses import dataclass

Seg = tuple[str, str]  # (text, colour key)

PROMPT = "yinon@platform:~$ "
TITLE = "yinon@platform: ~"

PALETTE = {
    "bg": "#010409",
    "bar": "#161b22",
    "prompt": "#3fb950",
    "text": "#e6edf3",
    "muted": "#8b949e",
    "accent": "#58a6ff",
    "green": "#3fb950",
    "key": "#d2a8ff",
}


@dataclass(frozen=True)
class Step:
    command: str
    output: list[list[Seg]]


def _project(name: str, stack: str, status: str) -> list[Seg]:
    colour = "green" if status == "Running" else "muted"
    return [(name.ljust(34), "accent"), (stack.ljust(38), "text"), (status, colour)]


def _skill(key: str, values: str) -> list[Seg]:
    return [(key.ljust(15), "key"), (values, "text")]


SESSION: list[Step] = [
    Step("whoami", [[("Yinon Mitin — DevOps / SRE · Platform Engineer", "text")]]),
    Step("cat focus.txt", [[(
        "Linux · networking · IaC · Kubernetes · infrastructure you can rebuild and restore",
        "muted",
    )]]),
    Step("kubectl get projects", [
        [("NAME".ljust(34) + "STACK".ljust(38) + "STATUS", "muted")],
        _project("status-page", "Terraform · ECS Fargate · GH Actions", "Completed"),
        _project("aws-minikube-wordpress-platform", "Terraform · Ansible · Helm · AWS", "Completed"),
        _project("yandex-cloud-microservices-demo", "Helm · Terraform · GitLab CI", "Completed"),
        _project("phanes", "Docker · Caddy · Tailscale · Restic", "Running"),
    ]),
    Step("cat private-network.txt", [[
        ("multi-region private network: ", "text"),
        ("4 nodes · 3 countries", "accent"),
        (" · ~500 GiB/month · redundant routes", "text"),
    ]]),
    Step("cat skills.txt", [
        _skill("linux", "Debian/Ubuntu · Arch · RHEL · systemd"),
        _skill("iac", "Terraform · OpenTofu · Ansible · Helm"),
        _skill("containers", "Docker · Kubernetes"),
        _skill("ci/cd", "GitHub Actions · GitLab CI · Jenkins"),
        _skill("cloud", "AWS · Cloudflare · Hetzner · Yandex Cloud"),
        _skill("networking", "WireGuard · Tailscale · DNS · TLS · Nginx · Caddy"),
        _skill("observability", "Prometheus · Grafana · Uptime Kuma · Restic"),
        _skill("code", "Python · Bash"),
    ]),
]


def line_text(line: list[Seg]) -> str:
    return "".join(text for text, _ in line)


def plain_text(session: list[Step]) -> str:
    parts = []
    for step in session:
        parts.append("$ " + step.command)
        parts.extend(line_text(line) for line in step.output)
        parts.append("")
    parts.append("$ ")
    return "\n".join(parts)
