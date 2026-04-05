import typer
import questionary
import subprocess
from pathlib import Path
from typing import Literal

app = typer.Typer()

PACKAGE_MANAGERS = {
    "bun": {
        "label": "bun",
        "create": ["bun", "create"],
        "add": ["bun", "add"],
    },
    "pnpm": {
        "label": "pnpm",
        "create": ["pnpm", "create"],
        "add": ["pnpm", "add"],
    },
    "npm": {
        "label": "npm",
        "create": ["npm", "create"],
        "add": ["npm", "install"],
    },
}

FRAMEWORKS = {
    "next": {
        "label": "Next.js",
        "create": ["next-app@latest"],
    },
    "astro": {
        "label": "Astro",
        "create": ["astro@latest"],
    },
    "tanstack": {
        "label": "TanStack Start",
        "create_commands": {
            "npm": ["npx", "@tanstack/cli@latest", "create", "--interactive"],
            "pnpm": ["pnpm", "dlx", "@tanstack/cli@latest", "create", "--interactive"],
            "bun": ["bunx", "@tanstack/cli@latest", "create", "--interactive"],
        },
    },
    "svelte": {
        "label": "Svelte / SvelteKit",
        "create_commands": {
            "npm": ["npx", "sv", "create"],
            "pnpm": ["pnpm", "dlx", "sv", "create"],
            "bun": ["bunx", "sv", "create"],
        },
    },
    "react-vite": {
        "label": "React + Vite",
        "create": ["vite@latest", "--template", "react-ts", "--no-interactive"],
    },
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

        if Path(project_name).exists():
            typer.echo(
                f"UNLUCKY! Directory {project_name} already exists. Be more creative."
            )
            continue

        return project_name


def choose_framework():
    choices = []
    for key, config in FRAMEWORKS.items():
        choices.append(questionary.Choice(title=config["label"], value=key))
    framework = questionary.select("Choose a framework:", choices).ask()

    if framework is None:
        raise typer.Exit()

    return framework


def choose_dependencies(exclude: set[str] | None = None) -> list[str]:
    exclude = exclude or set()

    choices = []
    for key, config in DEPENDENCIES.items():
        if key in exclude:
            continue
        choices.append(questionary.Choice(title=config["label"], value=key))
    dependencies = questionary.checkbox("Choose dependencies:", choices).ask()

    if dependencies is None:
        raise typer.Exit()

    return dependencies


FrameworkKey = Literal[
    "next", "astro", "tanstack", "sveltekit", "svelte-vite", "react-vite"
]


def get_excluded_dependencies(framework: FrameworkKey) -> set[str]:
    if framework == "next":
        return {"react-compiler", "tailwindcss"}

    return set()


def create_project_files(project_name: str, framework: FrameworkKey):
    project_path = Path(project_name)
    project_path.mkdir(parents=True, exist_ok=True)
    create_readme(project_path, project_name, framework)

    typer.echo("Created project files.")


def get_framework_create_command(
    package_manager: str, framework: FrameworkKey, project_name: str
):
    config = FRAMEWORKS[framework]

    commands = config.get("create_commands")
    if commands is not None:
        create_command = commands.get(package_manager)
        if create_command is None:
            return None
        return create_command + [project_name]

    create_script = config.get("create")
    if create_script is None:
        return None

    return PACKAGE_MANAGERS[package_manager]["create"] + create_script + [project_name]


def create_readme(project_path: Path, project_name: str, framework: str):
    file_path = project_path / "README.md"
    file_path.write_text(
        f"# {project_name}\n\nThis is a {FRAMEWORKS[framework]['label']} project."
    )


def install_dependencies(
    project_path: Path, package_manager: str, dependencies: list[str]
):
    if not dependencies:
        typer.echo("No dependencies selected.\n")
        return

    packages = []
    dev_packages = []
    for dependency in dependencies:
        packages.extend(DEPENDENCIES[dependency].get("packages", []))
        dev_packages.extend(DEPENDENCIES[dependency].get("dev_packages", []))

    if packages:
        command = PACKAGE_MANAGERS[package_manager]["add"] + packages
        run_command(command, cwd=project_path)

    if dev_packages:
        dev_flag = "-d" if package_manager == "bun" else "-D"
        dev_command = PACKAGE_MANAGERS[package_manager]["add"] + [dev_flag] + dev_packages
        run_command(dev_command, cwd=project_path)

    typer.echo("\nInstalled dependencies.\n")


@app.command()
def create():
    package_manager = choose_package_manager()
    project_name = choose_name()
    project_path = Path(project_name)

    # Framework
    framework = choose_framework()
    framework_create_command = get_framework_create_command(
        package_manager, framework, project_name
    )
    if framework_create_command:
        typer.echo(
            f"\nInitialising {FRAMEWORKS[framework]['label']} create script...\n"
        )
        command = framework_create_command
        run_command(command)

        typer.echo(f"\nInitialised {FRAMEWORKS[framework]['label']} project.\n")

    # Dependencies
    exclude_dependencies = get_excluded_dependencies(framework)
    dependencies = choose_dependencies(exclude_dependencies)
    typer.echo(f"\nSelected: {dependencies}\n")

    typer.echo("Creating project files...")
    create_project_files(project_name, framework)

    typer.echo("\nInstalling dependencies...\n")
    install_dependencies(project_path, package_manager, dependencies)

    typer.echo("\nCreating git repository...\n")
    run_command(["git", "init"], cwd=project_path)

    typer.echo(
        f"\nCreated project: {project_name} ({FRAMEWORKS[framework]['label']})\nHave fun!\n"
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
