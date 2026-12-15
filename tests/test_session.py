import unittest

from tests.forbidden import forbidden_words_in

from session import PALETTE, SESSION, plain_text

SPEC_BLOCK = """$ whoami
Yinon Mitin — DevOps / SRE · Platform Engineer

$ cat focus.txt
Linux · networking · IaC · Kubernetes · infrastructure you can rebuild and restore

$ kubectl get projects
NAME                              STACK                                 STATUS
status-page                       Terraform · ECS Fargate · GH Actions  Completed
aws-minikube-wordpress-platform   Terraform · Ansible · Helm · AWS      Completed
yandex-cloud-microservices-demo   Helm · Terraform · GitLab CI          Completed
phanes                            Docker · Caddy · Tailscale · Restic   Running

$ cat private-network.txt
multi-region private network: 4 nodes · 3 countries · ~500 GiB/month · redundant routes

$ cat skills.txt
linux          Debian/Ubuntu · Arch · RHEL · systemd
iac            Terraform · OpenTofu · Ansible · Helm
containers     Docker · Kubernetes
ci/cd          GitHub Actions · GitLab CI · Jenkins
cloud          AWS · Cloudflare · Hetzner · Yandex Cloud
networking     WireGuard · Tailscale · DNS · TLS · Nginx · Caddy
observability  Prometheus · Grafana · Uptime Kuma · Restic
code           Python · Bash

$ """


class SessionTest(unittest.TestCase):
    def test_plain_text_matches_spec(self):
        self.assertEqual(plain_text(SESSION), SPEC_BLOCK)

    def test_no_forbidden_words(self):
        self.assertEqual(forbidden_words_in(plain_text(SESSION)), [])

    def test_colour_keys_known(self):
        for step in SESSION:
            for line in step.output:
                for _, key in line:
                    self.assertIn(key, PALETTE)


if __name__ == "__main__":
    unittest.main()
