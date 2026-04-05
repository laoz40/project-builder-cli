import typer
import questionary
from pathlib import Path

app = typer.Typer()


FRAMEWORKS = {
    "Next.js": "next",
    "Tanstack Start": "tanstack",
    "Astro": "astro",
    "SvelteKit": "sveltekit",
    "Svelte + Vite": "svelte-vite",
    "React + Vite": "react-vite",
}


def build_project(project_name: str, framework: str):
    project_path = Path(project_name)
    if framework == "next":
        file_path = project_path / "package.json"
        with open(file_path, "w") as f:
            f.write('{  "name": "' + project_name + '",\n "private": true\n}\n')
    elif framework == "astro":
        file_path = project_path / "astro.config.mjs"
        with open(file_path, "w") as f:
            f.write("// Astro config goes here")

    readme_path = project_path / "README.md"
    with open(readme_path, "w") as f:
        f.write(f"# {project_name}\n\nBuilt with {framework}")


@app.command()
def create():
    while True:
        project_name = questionary.text("Project name:").ask()

        if project_name is None:
            raise typer.Exit()

        if not project_name:
            typer.echo("STUPID! You did not enter a project name.")
            continue

        # if os.path.exists(project_name):
        #     typer.echo(f"UNLUCKY! Directory {project_name} already exists. Be more creative.")
        #     continue

        break

    framework = questionary.select(
        "Choose a framework:",
        choices=list(FRAMEWORKS.keys()),
    ).ask()

    if framework is None:
        raise typer.Exit()

    typer.echo("Building your cool project...")

    Path(project_name).mkdir(exist_ok=True)
    build_project(project_name, FRAMEWORKS[framework])

    typer.echo(f"Created project: {project_name} ({framework})\n\nHave fun!")


@app.command()
def version():
    typer.echo("0.1.0")


if __name__ == "__main__":
    app()
