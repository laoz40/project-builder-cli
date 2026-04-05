import typer
import questionary
import subprocess
from pathlib import Path
from typing import Literal

app = typer.Typer()

PACKAGE_MANAGERS = {
    "npm": {
        "label": "npm",
        "create": ["npm", "create"],
        "add": ["npm", "install"],
    },
    "pnpm": {
        "label": "pnpm",
        "create": ["pnpm", "create"],
        "add": ["pnpm", "add"],
    },
    "bun": {
        "label": "bun",
        "create": ["bun", "create"],
        "add": ["bun", "add"],
    },
}

FRAMEWORKS = {
    "next": "Next.js",
    "astro": "Astro",
    "tanstack": "TanStack Start",
    "sveltekit": "SvelteKit",
    "svelte-vite": "Svelte + Vite",
    "react-vite": "React + Vite",
}

DEPENDENCIES = {
    "prettier-eslint": {
        "label": "Prettier + ESLint",
        "dev_packages": ["prettier", "eslint"],
    },
    "oxfmt-oxlint": {
        "label": "oxfmt + oxlint",
        "dev_packages": ["oxfmt", "oxlint"],
    },
    "tailwindcss": {
        "label": "TailwindCSS",
        "dev_packages": ["tailwindcss"],
    },
    "shadcn/ui": {
        "label": "shadcn/ui",
        "dev_packages": ["shadcn"],
    },
    "react-compiler": {
        "label": "React Compiler",
        "dev_packages": ["babel-plugin-react-compiler"],
    },
    "tanstack/query": {
        "label": "Tanstack Query",
        "packages": ["@tanstack/react-query"],
    },
    "tanstack/form": {
        "label": "Tanstack Form",
        "packages": ["@tanstack/react-form"],
    },
    "tanstack/router": {
        "label": "Tanstack Router",
        "packages": ["@tanstack/react-router"],
    },
    "zod": {
        "label": "zod",
        "packages": ["zod"],
    },
    "prisma": {
        "label": "Prisma",
        "packages": ["@prisma/client"],
        "dev_packages": ["prisma"],
    },
    "drizzle": {
        "label": "Drizzle",
        "packages": ["drizzle-orm"],
        "dev_packages": ["drizzle-kit"],
    },
}


def choose_package_manager() -> str:
    choices = []
    for key, config in PACKAGE_MANAGERS.items():
        choices.append(questionary.Choice(title=config["label"], value=key))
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


def build_project(project_name: str, framework: FrameworkKey):
    project_path = Path(project_name)
    project_path.mkdir(parents=True, exist_ok=True)

    create_readme(project_path, project_name, framework)


def create_next_project(package_manager: str, project_name: str):
    return PACKAGE_MANAGERS[package_manager]["create"] + ["next-app", project_name]


def create_readme(project_path: Path, project_name: str, framework: str):
    file_path = project_path / "README.md"
    file_path.write_text(
        f"# {project_name}\n\nThis is a {FRAMEWORKS[framework]} project."
    )


def install_dependencies(
    project_path: Path, package_manager: str, dependencies: list[str]
):
    if not dependencies:
        return

    packages = []
    dev_packages = []
    for dependency in dependencies:
        packages.extend(DEPENDENCIES[dependency].get("packages", []))
        dev_packages.extend(DEPENDENCIES[dependency].get("dev_packages", []))

    if packages:
        cmd = PACKAGE_MANAGERS[package_manager]["add"] + packages
        run_command(cmd, cwd=project_path)

    if dev_packages:
        dev_flag = "-d" if package_manager == "bun" else "-D"
        dev_cmd = PACKAGE_MANAGERS[package_manager]["add"] + [dev_flag] + dev_packages
        run_command(dev_cmd, cwd=project_path)


@app.command()
def create():
    package_manager = choose_package_manager()
    project_name = choose_name()
    framework = choose_framework()
    dependencies = choose_dependencies()
    typer.echo(f"Selected: {dependencies}")

    # Build the project scaffold
    project_path = Path(project_name)

    typer.echo("Initialising project...")
    if framework == "next":
        typer.echo("Creating Next.js project...")
        cmd = create_next_project(package_manager, project_name)
        run_command(cmd)

        typer.echo("Created Next.js project.")
        raise typer.Exit()

    typer.echo("Creating project files...")
    build_project(project_name, framework)
    typer.echo("Installing dependencies...")
    install_dependencies(project_path, package_manager, dependencies)
    run_command(["git", "init"], cwd=project_path)

    typer.echo(
        f"\nCreated project: {project_name} ({FRAMEWORKS[framework]})\nHave fun!"
    )


def run_command(command: list[str], cwd: Path | None = None):
    result = subprocess.run(command, cwd=cwd, text=True)

    if result.returncode != 0:
        typer.echo(f"Command failed: {' '.join(command)}")
        raise typer.Exit()


@app.command()
def version():
    typer.echo("0.1.0")


if __name__ == "__main__":
    app()
