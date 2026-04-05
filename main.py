import os
import typer
import questionary

app = typer.Typer()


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
        choices=[
            "Next.js",
            "Tanstack Start",
            "Astro",
            "SvelteKit",
            "Svelte + Vite",
            "React + Vite",
        ],
    ).ask()

    if framework is None:
        raise typer.Exit()

    typer.echo("Building your cool project...")

    os.makedirs(project_name, exist_ok=True)

    if framework == "Next.js":
        file_path = os.path.join(project_name, "package.json")
        with open(file_path, "w") as f:
            f.write('{  "name": "' + project_name + '",\n "private": true\n}\n')
    elif framework == "Astro":
        file_path = os.path.join(project_name, "astro.config.mjs")
        with open(file_path, "w") as f:
            f.write("// Astro config goes here")

    readme_path = os.path.join(project_name, "README.md")
    with open(readme_path, "w") as f:
        f.write(f"# {project_name}\n\nBuilt with {framework}")

    typer.echo(f"Created project: {project_name} ({framework})\n\nHave fun!")


@app.command()
def version():
    typer.echo("0.1.0")


if __name__ == "__main__":
    app()
