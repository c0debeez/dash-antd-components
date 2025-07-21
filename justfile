set dotenv-load := false

_default:
    @just --list

# Generate components and build the bundle
build:
    poetry run yarn build
    poetry run ruff check --fix .

# Build the webpack bundle
build-js:
    yarn build:js

# Generate the components
generate:
    yarn build:backends

# Rebuild the bundle on change
watch:
    yarn watch

# Install  pip requirements & node modules.
install:
    poetry install
    yarn install
    poetry run pre-commit install --hook-type commit-msg --hook-type pre-commit

fix:
    poetry run ruff check --fix .

format:
    yarn format
    poetry run ruff check --fix .

test:
    yarn test

# Publish the package to pypi using twine.
publish: package
    yarn publish
    twine upload dist/*

# Remove dist & build directories
clean:
    rm -rf dist
    rm -rf build

# Package the application for distribution using python wheel.
package: clean build
    poetry build
