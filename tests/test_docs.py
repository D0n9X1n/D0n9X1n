"""Offline checks for the three profile documents, not repository visibility."""
from pathlib import Path
import re
import tempfile
import unittest
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
DOCUMENTS = ("README.md", "CLAUDE.md", "LICENSE")


def document_errors(root):
    errors = []
    for name in DOCUMENTS:
        try:
            text = (root / name).read_text(encoding="utf-8")
        except FileNotFoundError:
            errors.append(name + ": missing")
            continue
        except UnicodeDecodeError:
            errors.append(name + ": invalid UTF-8")
            continue
        if not text:
            errors.append(name + ": empty")
        if not text.endswith("\n"):
            errors.append(name + ": missing final newline")
        projects = False
        for number, line in enumerate(text.splitlines(), 1):
            if line != line.rstrip():
                errors.append(f"{name}:{number}: trailing whitespace")
            if not name.endswith(".md"):
                continue
            if line.startswith(("# ", "## ")):
                projects = name == "README.md" and line == "## Projects"
            # shortcut: current docs use simple inline links; reference targets
            # are checked too. This is not a full Markdown or heading parser.
            links = re.findall(r"\[[^\]]*\]\(<?([^\s)>]+)>?\)", line)
            links += re.findall(r"^\s*\[[^\]]+\]:\s*<?([^\s>]+)>?", line)
            for link in links:
                if projects and not re.fullmatch(
                    r"https://github\.com/[A-Za-z0-9][A-Za-z0-9-]*/"
                    r"(?!\.{1,2}/?$)[A-Za-z0-9_.-]+/?", link
                ):
                    errors.append(name + ": invalid project URL: " + link)
                target = urlsplit(link)
                if not target.scheme and not target.netloc and target.path:
                    if not (root / unquote(target.path)).exists():
                        errors.append(name + ": broken local link: " + link)
    return errors


class CheckerTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory(prefix="profile-docs-test-")
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        for name in DOCUMENTS:
            (self.root / name).write_text("Fixture\n", encoding="utf-8")

    def test_rejects_empty_document(self):
        (self.root / "LICENSE").write_bytes(b"")
        self.assertIn("LICENSE: empty", document_errors(self.root))

    def test_requires_each_document(self):
        (self.root / "LICENSE").unlink()
        self.assertIn("LICENSE: missing", document_errors(self.root))

    def test_requires_utf8(self):
        (self.root / "README.md").write_bytes(b"\xff\n")
        self.assertIn("README.md: invalid UTF-8", document_errors(self.root))

    def test_requires_final_newline(self):
        (self.root / "LICENSE").write_bytes(b"Fixture")
        self.assertIn("LICENSE: missing final newline", document_errors(self.root))

    def test_rejects_trailing_whitespace(self):
        for suffix in (" ", "\t"):
            with self.subTest(suffix=suffix):
                (self.root / "CLAUDE.md").write_text("Fixture" + suffix + "\n")
                self.assertIn("CLAUDE.md:1: trailing whitespace",
                              document_errors(self.root))

    def test_rejects_broken_local_links(self):
        for link in ("[missing](missing.md)", "[missing][ref]\n\n[ref]: missing.md"):
            with self.subTest(link=link):
                (self.root / "CLAUDE.md").write_text(link + "\n")
                self.assertIn("CLAUDE.md: broken local link: missing.md",
                              document_errors(self.root))

    def test_requires_https_github_owner_and_repo_for_project_urls(self):
        for url in ("http://github.com/owner/repo", "https://example.com/owner/repo",
                    "https://github.com/owner", "https://github.com/owner/repo/tree/main",
                    "https://github.com/owner/..", "https://user@github.com/owner/repo",
                    "//github.com/owner/repo", "https://github.com/owner/repo?x=1"):
            with self.subTest(url=url):
                (self.root / "README.md").write_text("## Projects\n\n- [Project](" + url + ")\n")
                self.assertIn("README.md: invalid project URL: " + url,
                              document_errors(self.root))

    def test_accepts_dot_prefixed_repository_names(self):
        (self.root / "README.md").write_text(
            "## Projects\n\n- [Project](https://github.com/sample-owner/.github/)\n")
        self.assertEqual(document_errors(self.root), [])

    def test_accepts_local_links_and_project_url_shapes_without_network(self):
        (self.root / "README.md").write_text(
            "## Projects\n\n- [Project](https://github.com/sample-owner/sample.repo)\n")
        (self.root / "local file.md").write_text("Target\n")
        (self.root / "CLAUDE.md").write_text(
            "[License](./LICENSE) [Profile](README.md#projects) [Here](#checks)\n"
            "[Space](local%20file.md) [Reference][license]\n\n[license]: LICENSE\n")
        (self.root / "unrelated.md").write_bytes(b"\xff")
        self.assertEqual(document_errors(self.root), [])


class ProfileDocsTests(unittest.TestCase):
    def test_profile_documents(self):
        self.assertEqual(document_errors(ROOT), [])


if __name__ == "__main__":
    unittest.main()
