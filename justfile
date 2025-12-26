set dotenv-load := false

_default:
    @just --list

# Generate components and build the bundle
build:
    uv run pnpm build
    uv run ruff check --fix .

# Build the webpack bundle
build-js:
    pnpm build:js

# Generate the components
generate:
    pnpm build:backends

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

test:
    pnpm test

# Publish the package to pypi using twine.
publish: package
    pnpm publish
    twine upload dist/*

# Remove dist & build directories
clean:
    rm -rf dist
    rm -rf build

# Package the application for distribution using python wheel.
package: clean build
    uv build
