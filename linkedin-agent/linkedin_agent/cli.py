"""Typer CLI for the LinkedIn agent."""
from __future__ import annotations

from typing import Optional

import typer
from dotenv import load_dotenv

from linkedin_agent import agent

app = typer.Typer(add_completion=False, help="Personal LinkedIn post agent — Keystone-traced.")


@app.command()
def main(
    topic: str = typer.Option(..., "--topic", "-t", help="What the post should be about."),
    mood: str = typer.Option("neutral", "--mood", help="serious | funny | neutral"),
    length: str = typer.Option("short", "--length", help="short (<1000 chars) | long"),
    fmt: str = typer.Option("single", "--format", help="single | carousel | with-image"),
    count: int = typer.Option(1, "--count", "-n", min=1, max=5, help="Number of distinct drafts."),
    samples_path: str = typer.Option("samples/posts.md", "--samples", help="Path to samples markdown."),
    explain: bool = typer.Option(False, "--explain", help="Print the chosen archetype + fingerprint to stderr."),
    out_dir: Optional[str] = typer.Option(None, "--out", help="Optional directory to write drafts to."),
    model: str = typer.Option("gemini-2.5-flash", "--model", help="Gemini model id."),
):
    load_dotenv()
    if mood not in ("serious", "funny", "neutral"):
        raise typer.BadParameter(f"--mood must be serious|funny|neutral, got {mood!r}")
    if length not in ("short", "long"):
        raise typer.BadParameter(f"--length must be short|long, got {length!r}")
    if fmt not in ("single", "carousel", "with-image"):
        raise typer.BadParameter(f"--format must be single|carousel|with-image, got {fmt!r}")

    drafts = agent.run(
        topic=topic,
        mood=mood,  # type: ignore[arg-type]
        length=length,  # type: ignore[arg-type]
        fmt=fmt,  # type: ignore[arg-type]
        count=count,
        samples_path=samples_path,
        explain=explain,
        out_dir=out_dir,
        model=model,
    )

    for i, draft in enumerate(drafts, 1):
        if len(drafts) > 1:
            typer.echo(f"\n--- Draft {i} ---\n")
        typer.echo(draft)


if __name__ == "__main__":
    app()
