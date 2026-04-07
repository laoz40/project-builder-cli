import typer
import questionary
import subprocess
from pathlib import Path
from typing import Literal, cast, NotRequired, TypedDict, TypeAlias

app = typer.Typer()

Pm: TypeAlias = Literal["bun", "pnpm", "npm"]
Command: TypeAlias = list[str]


class PackageManagerTypes(TypedDict):
    label: str
    create: list[str]
    add: Command


PACKAGE_MANAGERS: dict[Pm, PackageManagerTypes] = {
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

Fw: TypeAlias = Literal["next", "astro", "tanstack", "svelte"]


class FrameworkWithCreate(TypedDict):
    label: str
    create: Command


class FrameworkWithCreateCommands(TypedDict):
    label: str
    create_commands: dict[Pm, Command]


FrameworkTypes: TypeAlias = FrameworkWithCreate | FrameworkWithCreateCommands


FRAMEWORKS: dict[Fw, FrameworkTypes] = {
    "next": {
        "label": "Next.js",
        "create": ["next-app@latest"],
    },
    "astro": {
        "label": "Astro",
        "create": ["astro@latest", "--template", "minimal", "--install", "--git"],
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
}

Pkg: TypeAlias = Literal[
    "astro-react",
    "astro-svelte",
    "prettier-eslint",
    "eslint-config-prettier",
    "oxfmt-oxlint",
    "tailwindcss",
    "prettier-tailwind-sorter",
    "shadcn",
    "shadcn-svelte",
    "react-compiler",
    "tanstack-query",
    "tanstack-query-svelte",
    "tanstack-form",
    "tanstack-router",
    "zod",
    "prisma",
    "drizzle",
    "convex",
    "convex-tanstack",
    "convex-svelte",
    "sqlite",
    "neon",
    "clerk-next",
    "clerk-svelte",
    "better-auth",
]
PackageList: TypeAlias = list[str]


class ConditionalPackageTypes(TypedDict, total=False):
    when_frameworks: list[Fw]
    when_selected: list[Pkg]
    packages: PackageList


class PackageTypes(TypedDict):
    label: str
    packages: NotRequired[PackageList]
    dev_packages: NotRequired[PackageList]
    run_commands: NotRequired[dict[Pm, Command]]
    conditional_packages: NotRequired[list[ConditionalPackageTypes]]
    supported_frameworks: list[Fw]


PACKAGES: dict[Pkg, PackageTypes] = {
    "astro-react": {
        "label": "Astro React Integration",
        "run_commands": {
            "npm": ["npx", "astro", "add", "react"],
            "pnpm": ["pnpm", "astro", "add", "react"],
            "bun": ["bun", "astro", "add", "react"],
        },
        "supported_frameworks": ["astro"],
    },
    "astro-svelte": {
        "label": "Astro Svelte Integration",
        "run_commands": {
            "npm": ["npx", "astro", "add", "svelte"],
            "pnpm": ["pnpm", "astro", "add", "svelte"],
            "bun": ["bun", "astro", "add", "svelte"],
        },
        "supported_frameworks": ["astro"],
    },
    "prettier-eslint": {
        "label": "Prettier + ESLint",
        "dev_packages": ["prettier", "eslint", "eslint-config-prettier"],
        "conditional_packages": [
            {
                "when_frameworks": ["next", "tanstack"],
                "packages": ["prettier-plugin-tailwindcss"],
            },
            {
                "when_frameworks": ["astro"],
                "when_selected": ["tailwindcss"],
                "packages": ["prettier-plugin-tailwindcss"],
            },
            {
                "when_selected": ["tanstack-query"],
                "packages": ["@tanstack/eslint-plugin-query"],
            },
        ],
        "supported_frameworks": ["next", "astro", "tanstack"],
    },
    "eslint-config-prettier": {
        "label": "ESLint Config Prettier",
        "dev_packages": ["eslint-config-prettier"],
        "conditional_packages": [
            {
                "when_selected": ["tanstack-query-svelte"],
                "packages": ["@tanstack/eslint-plugin-query"],
            },
        ],
        "supported_frameworks": ["svelte"],
    },
    "oxfmt-oxlint": {
        "label": "oxfmt + oxlint",
        "dev_packages": ["oxfmt", "oxlint"],
        "supported_frameworks": ["next", "tanstack"],
    },
    "tailwindcss": {
        "label": "TailwindCSS",
        "run_commands": {
            "npm": ["npx", "astro", "add", "tailwind"],
            "pnpm": ["pnpm", "astro", "add", "tailwind"],
            "bun": ["bun", "astro", "add", "tailwind"],
        },
        "supported_frameworks": ["astro"],
    },
    "prettier-tailwind-sorter": {
        "label": "Prettier Tailwind Sorter",
        "dev_packages": ["prettier-plugin-tailwindcss"],
        "supported_frameworks": ["svelte"],
    },
    "shadcn": {
        "label": "shadcn/ui",
        "dev_packages": ["tailwindcss"],
        "run_commands": {
            "npm": ["npx", "shadcn@latest", "init"],
            "pnpm": ["pnpm", "dlx", "shadcn@latest", "init"],
            "bun": ["bun", "x", "shadcn@latest", "init"],
        },
        "supported_frameworks": ["next", "astro"],
    },
    "shadcn-svelte": {
        "label": "shadcn-svelte",
        "dev_packages": ["tailwindcss"],
        "run_commands": {
            "npm": ["npx", "shadcn-svelte@latest", "init"],
            "pnpm": ["pnpm", "dlx", "shadcn-svelte@latest", "init"],
            "bun": ["bun", "x", "shadcn-svelte@latest", "init"],
        },
        "supported_frameworks": ["astro", "svelte"],
    },
    # lucide icons
    "react-compiler": {
        "label": "React Compiler",
        "dev_packages": ["babel-plugin-react-compiler"],
        "supported_frameworks": [],
    },
    "tanstack-query": {
        "label": "Tanstack Query",
        "packages": ["@tanstack/react-query"],
        "supported_frameworks": ["next", "astro"],
    },
    "tanstack-query-svelte": {
        "label": "Tanstack Query",
        "packages": ["@tanstack/svelte-query"],
        "supported_frameworks": ["svelte"],
    },
    "tanstack-form": {
        "label": "Tanstack Form",
        "packages": ["@tanstack/react-form"],
        "supported_frameworks": ["next", "astro"],
    },
    "tanstack-router": {
        "label": "Tanstack Router",
        "packages": ["@tanstack/react-router"],
        "supported_frameworks": ["tanstack"],
    },
    "zod": {
        "label": "zod",
        "packages": ["zod"],
        "supported_frameworks": ["next", "astro", "tanstack", "svelte"],
    },
    "prisma": {
        "label": "Prisma",
        "packages": ["@prisma/client"],
        "dev_packages": ["prisma"],
        "supported_frameworks": ["next", "svelte"],
    },
    "drizzle": {
        "label": "Drizzle",
        "packages": ["drizzle-orm"],
        "dev_packages": ["drizzle-kit"],
        "supported_frameworks": ["next"],
    },
    "convex": {
        "label": "Convex",
        "packages": ["convex"],
        "supported_frameworks": ["next"],
    },
    "convex-tanstack": {
        "label": "Convex",
        "packages": [
            "convex",
            "@convex-dev/react-query",
            "@tanstack/react-router-with-query",
            "@tanstack/react-query",
        ],
        "supported_frameworks": ["tanstack"],
    },
    "convex-svelte": {
        "label": "Convex",
        "packages": ["convex", "convex-svelte"],
        "supported_frameworks": ["svelte"],
    },
    "sqlite": {
        "label": "SQLite",
        "packages": ["better-sqlite3"],
        "supported_frameworks": ["next", "tanstack", "svelte"],
    },
    "neon": {
        "label": "Neon",
        "packages": ["@neondatabase/serverless"],
        "supported_frameworks": ["next", "tanstack", "svelte"],
    },
    "clerk-next": {
        "label": "Clerk",
        "packages": ["@clerk/nextjs"],
        "supported_frameworks": ["next"],
    },
    "clerk-svelte": {
        "label": "Clerk",
        "packages": ["clerk-svelte"],
        "supported_frameworks": ["svelte"],
    },
    "better-auth": {
        "label": "Better Auth",
        "packages": ["better-auth"],
        "supported_frameworks": ["next", "tanstack", "svelte"],
    },
}

SKIP_DEPENDENCIES: dict[tuple[Pkg, Pkg], PackageList] = {
    ("sqlite", "prisma"): ["better-sqlite3"],
}


def choose_package_manager() -> Pm:
    choices: list[questionary.Choice] = []
    for key, config in PACKAGE_MANAGERS.items():
        choices.append(questionary.Choice(title=config["label"], value=key))
    package_manager = cast(
        Pm | None,
        questionary.select("Choose a package manager:", choices).ask(),
    )

    if package_manager is None:
        raise typer.Exit()

    return package_manager


def choose_name() -> str:
    while True:
        project_name = cast(str | None, questionary.text("Project name:").ask())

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


def choose_framework() -> Fw:
    choices: list[questionary.Choice] = []
    for key, config in FRAMEWORKS.items():
        choices.append(questionary.Choice(title=config["label"], value=key))

    framework = cast(
        Fw | None, questionary.select("Choose a framework:", choices).ask()
    )

    if framework is None:
        raise typer.Exit()

    return framework


def supported_dependencies(framework: Fw) -> list[Pkg]:
    supported_dependencies: list[Pkg] = []

    for key, config in PACKAGES.items():
        supported_frameworks = config.get("supported_frameworks")
        if framework not in supported_frameworks:
            continue
        supported_dependencies.append(key)
    return supported_dependencies


def choose_dependencies(framework: Fw) -> list[Pkg]:
    choices: list[questionary.Choice] = []

    for key in supported_dependencies(framework):
        packages = PACKAGES[key]
        choices.append(questionary.Choice(title=packages["label"], value=key))

    dependencies = cast(
        list[Pkg] | None,
        questionary.checkbox("Choose dependencies:", choices).ask(),
    )

    if dependencies is None:
        raise typer.Exit()

    return dependencies


@app.command()
def create():
    package_manager = choose_package_manager()
    project_name = choose_name()
    project_path = Path(project_name)
    framework = choose_framework()

    # Run framework create command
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

    dependencies = choose_dependencies(framework)
    typer.echo(f"\nSelected: {dependencies}\n")

    typer.echo("Creating project files...")
    create_project_files(project_name, framework)

    typer.echo("\nInstalling dependencies...\n")
    install_dependencies(project_path, package_manager, framework, dependencies)

    typer.echo("\nCreating git repository...\n")
    run_command(["git", "init"], cwd=project_path)

    typer.echo(
        f"\nCreated project: {project_name} ({FRAMEWORKS[framework]['label']})\nHave fun!\n"
    )


def get_framework_create_command(
    package_manager: Pm, framework: Fw, project_name: str
) -> list[str] | None:
    frameworks = FRAMEWORKS[framework]

    if "create_commands" in frameworks:
        return frameworks["create_commands"][package_manager] + [project_name]

    return (
        PACKAGE_MANAGERS[package_manager]["create"]
        + frameworks["create"]
        + [project_name]
    )


def install_dependencies(
    project_path: Path,
    package_manager: Pm,
    framework: Fw,
    dependencies: list[Pkg],
):
    if not dependencies:
        typer.echo("No dependencies selected.\n")
        return

    selected_dependencies = set(dependencies)
    packages: list[str] = []
    dev_packages: list[str] = []
    run_commands: list[list[str]] = []
    skipped_dependencies: set[str] = set()

    # Skip packages if both a and b are selected e.g. better-sqlite3 if sqlite and prisma are selected
    for (a, b), skipped_packages in SKIP_DEPENDENCIES.keys():
        if a in selected_dependencies and b in selected_dependencies:
            typer.echo(f"Skipping {skipped_packages} because {a} and {b} are selected.")
            skipped_dependencies.update(skipped_packages)

    for dependency in dependencies:
        packages_config = PACKAGES[dependency]

        packages.extend(packages_config.get("packages", []))
        dev_packages.extend(packages_config.get("dev_packages", []))

        # Add conditional packages to prevent errors installing packages
        for conditional_package in packages_config.get("conditional_packages", []):
            required_frameworks = conditional_package.get("when_frameworks")
            required_dependencies = conditional_package.get("when_selected", [])

            if required_frameworks is not None and framework not in required_frameworks:
                continue
            if all(
                required_dependency in selected_dependencies
                for required_dependency in required_dependencies
            ):
                dev_packages.extend(conditional_package.get("packages", []))

        # Get run command for package manager
        dependency_run_command = packages_config.get("run_commands", {})
        command = dependency_run_command.get(package_manager)
        if command is not None:
            run_commands.append(command)

    packages = list(dict.fromkeys(packages))
    dev_packages = list(dict.fromkeys(dev_packages))

    if packages:
        add_command = PACKAGE_MANAGERS[package_manager]["add"]
        command = add_command + packages
        run_command(command, cwd=project_path)

    if dev_packages:
        dev_flag = "-d" if package_manager == "bun" else "-D"

        add_command = PACKAGE_MANAGERS[package_manager]["add"]
        command = add_command + [dev_flag] + dev_packages
        run_command(command, cwd=project_path)

    for dependency_run_command in run_commands:
        run_command(dependency_run_command, cwd=project_path)

    typer.echo("\nInstalled dependencies.\n")


def create_project_files(project_name: str, framework: Fw):
    project_path = Path(project_name)
    project_path.mkdir(parents=True, exist_ok=True)
    create_readme(project_path, project_name, framework)

    typer.echo("Created project files.")


def create_readme(project_path: Path, project_name: str, framework: Fw) -> None:
    file_path = project_path / "README.md"
    _ = file_path.write_text(
        f"# {project_name}\n\nThis is a {FRAMEWORKS[framework]['label']} project."
    )


def run_command(command: list[str], cwd: Path | None = None):
    result = subprocess.run(command, cwd=cwd, text=True)

    if result.returncode != 0:
        typer.echo(f"Command failed: {' '.join(command)}")
        raise typer.Exit()


@app.command()
def version():
    typer.echo("0.1.0")


@app.callback(invoke_without_command=True)
def main(ctx: typer.Context):
    if ctx.invoked_subcommand is None:
        create()


if __name__ == "__main__":
    app()
