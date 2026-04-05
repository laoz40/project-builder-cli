import typer
import questionary
from pathlib import Path
from typing import Literal

app = typer.Typer()


FRAMEWORKS = {
    "next": "Next.js",
    "astro": "Astro",
    "tanstack": "TanStack",
    "sveltekit": "SvelteKit",
    "svelte-vite": "Svelte + Vite",
    "react-vite": "React + Vite",
}

FrameworkKey = Literal[
    "next", "astro", "tanstack", "sveltekit", "svelte-vite", "react-vite"
]


def build_project(project_name: str, framework: FrameworkKey):
    project_path = Path(project_name)

    builder = FRAMEWORK_BUILDERS.get(framework)

    if builder:
        builder(project_path)

    create_package_json(project_path, project_name)
    create_readme(project_path, project_name, framework)


def create_next_config(project_path: Path):
    file_path = project_path / "next.config.js"
    file_path.write_text("// Next config goes here")


def create_astro_config(project_path: Path):
    file_path = project_path / "astro.config.mjs"
    file_path.write_text("// Astro config goes here")


def create_readme(project_path: Path, project_name: str, framework: str):
    file_path = project_path / "README.md"
    file_path.write_text(f"# {project_name}\n\nThis is a {framework} project.")


def create_package_json(project_path: Path, project_name: str):
    file_path = project_path / "package.json"
    file_path.write_text(f"""{{
            "name": "{project_name}",
            "version": "0.1.0",
            "private": true
        }}""")


FRAMEWORK_BUILDERS = {
    "next": create_next_config,
    "astro": create_astro_config,
}


@app.command()
def create():
    # Choose project name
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

    # Choose a framework
    choices = []
    for key, label in FRAMEWORKS.items():
        if key != "svelte-vite":
            choices.append(questionary.Choice(title=label, value=key))

    selected = questionary.select("Choose a framework:", choices).ask()

    if selected is None:
        raise typer.Exit()

    framework = selected

    # Build the project scaffold
    typer.echo("Building your cool project...")

    Path(project_name).mkdir(exist_ok=True)
    build_project(project_name, framework)

    typer.echo(f"Created project: {project_name} ({framework})\n\nHave fun!")


@app.command()
def version():
    typer.echo("0.1.0")


if __name__ == "__main__":
    app()
