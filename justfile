set dotenv-load := false

_default:
    @just --list

# Generate components and build the bundle
build:
    uv run pnpm build
    uv run ruff check dash_antd_components dash_prop_typing.py

# Build the webpack bundle
build-js:
    pnpm build:js

# Generate the components
generate:
    pnpm build:backends

# Compile and validate documentation translations
translate:
    uv run pnpm translate:compile
    uv run pnpm translate:check

# Rebuild the bundle on change
watch:
    pnpm watch

# Install  pip requirements & node modules.
install:
    uv sync
    pnpm install
    uv run pre-commit install --hook-type commit-msg --hook-type pre-commit

fix:
    uv run ruff check --fix .

format:
    pnpm format
    uv run ruff check --fix .

typecheck:
    uv run pyright

test:
    pnpm test

# Build and publish the npm and PyPI distributions.
publish: package
    pnpm run publish:npm
    pnpm run publish:pypi

# Remove dist & build directories
clean:
    rm -rf dist
    rm -rf build

# Package the application for distribution using python wheel.
package: clean build
    uv build --no-sources
