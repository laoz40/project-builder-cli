import typer
import questionary
import subprocess
from pathlib import Path
from typing import Literal

app = typer.Typer()

PACKAGE_MANAGERS = {
    "npm": "npm",
    "pnpm": "pnpm",
    "yarn": "yarn",
    "bun": "bun",
}

FRAMEWORKS = {
    "next": "Next.js",
    "astro": "Astro",
    "tanstack": "TanStack",
    "sveltekit": "SvelteKit",
    "svelte-vite": "Svelte + Vite",
    "react-vite": "React + Vite",
}

DEPENDENCIES = {
    "prettier-eslint": {
        "label": "Prettier + ESLint",
        "packages": ["prettier", "eslint"],
    },
    "oxfmt-oxlint": {
        "label": "oxfmt + oxlint",
        "packages": ["oxfmt", "oxlint"],
    },
    "tailwindcss": {
        "label": "TailwindCSS",
        "packages": ["tailwindcss"],
    },
    "shadcn/ui": {
        "label": "shadcn/ui",
        "packages": ["shadcn/ui"],
    },
    "tanstack/query": {
        "label": "Tanstack Query",
        "packages": ["tanstack/query"],
    },
    "tanstack/form": {
        "label": "Tanstack Form",
        "packages": ["tanstack/form"],
    },
    "tanstack/router": {
        "label": "Tanstack Router",
        "packages": ["tanstack/router"],
    },
    "zod": {
        "label": "zod",
        "packages": ["zod"],
    },
    "prisma": {
        "label": "Prisma",
        "packages": ["prisma"],
    },
    "drizzle": {
        "label": "Drizzle",
        "packages": ["drizzle"],
    },
}


def choose_package_manager() -> str:
    choices = []
    for key, label in PACKAGE_MANAGERS.items():
        choices.append(questionary.Choice(title=label, value=key))
    package_manager = questionary.select("Choose a package manager:", choices).ask()

    if package_manager is None:
        raise typer.Exit()

    return package_manager


def choose_name():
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

        return project_name


def choose_framework():
    choices = []
    for key, label in FRAMEWORKS.items():
        choices.append(questionary.Choice(title=label, value=key))
    framework = questionary.select("Choose a framework:", choices).ask()

    if framework is None:
        raise typer.Exit()

    return framework


def choose_dependencies():
    choices = []
    for key, config in DEPENDENCIES.items():
        choices.append(questionary.Choice(title=config["label"], value=key))
    dependencies = questionary.checkbox("Choose dependencies:", choices).ask()

    if dependencies is None:
        raise typer.Exit()

    return dependencies


FrameworkKey = Literal[
    "next", "astro", "tanstack", "sveltekit", "svelte-vite", "react-vite"
]


def create_project(project_name: str, framework: FrameworkKey):
    project_path = Path(project_name)
    builder = FRAMEWORK_BUILDERS.get(framework)

    if builder:
        builder(project_path)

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


FRAMEWORK_BUILDERS = {
    "next": create_next_config,
    "astro": create_astro_config,
}


def init_project(project_path: Path, package_manager: str):
    if package_manager == "npm":
        run_command(["npm", "init", "-y"], cwd=project_path)
    elif package_manager == "pnpm":
        run_command(["pnpm", "init", "-y"], cwd=project_path)
    elif package_manager == "yarn":
        run_command(["yarn", "init", "-y"], cwd=project_path)
    elif package_manager == "bun":
        run_command(["bun", "init", "-y"], cwd=project_path)


def install_dependencies(
    project_path: Path, package_manager: str, dependencies: list[str]
):
    if not dependencies:
        return

    packages = []
    for dependency in dependencies:
        packages.extend(DEPENDENCIES[dependency]["packages"])

    if package_manager == "npm":
        run_command(["npm", "install", *packages], cwd=project_path)
    elif package_manager == "pnpm":
        run_command(["pnpm", "add", *packages], cwd=project_path)
    elif package_manager == "yarn":
        run_command(["yarn", "add", *packages], cwd=project_path)
    elif package_manager == "bun":
        run_command(["bun", "add", *packages], cwd=project_path)


@app.command()
def create():
    package_manager = choose_package_manager()
    project_name = choose_name()
    framework = choose_framework()
    dependencies = choose_dependencies()
    typer.echo(f"Selected: {dependencies}")

    # Build the project scaffold
    project_path = Path(project_name)
    project_path.mkdir(exist_ok=True)

    init_project(project_path, package_manager)
    create_project(project_name, framework)
    install_dependencies(project_path, package_manager, dependencies)

    typer.echo(
        f"\nCreated project: {project_name} ({FRAMEWORKS[framework]})\nHave fun!"
    )


def run_command(command: list[str], cwd: Path | None = None):
    result = subprocess.run(command, cwd=cwd)

    if result.returncode != 0:
        typer.echo("Command failed.")
        raise typer.Exit()


@app.command()
def version():
    typer.echo("0.1.0")


if __name__ == "__main__":
    app()
