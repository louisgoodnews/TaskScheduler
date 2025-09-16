# Contributing to TaskScheduler

Thank you for considering contributing to TaskScheduler! We welcome all contributions, whether it's reporting bugs, suggesting new features, improving documentation, or submitting code changes.

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [How Can I Contribute?](#how-can-i-contribute)
- [Development Environment Setup](#development-environment-setup)
- [Making Changes](#making-changes)
- [Submitting a Pull Request](#submitting-a-pull-request)
- [Reporting Bugs](#reporting-bugs)
- [Feature Requests](#feature-requests)
- [Style Guidelines](#style-guidelines)
- [Testing](#testing)
- [Documentation](#documentation)

## Code of Conduct

This project and everyone participating in it is governed by our [Code of Conduct](CODE_OF_CONDUCT.md). By participating, you are expected to uphold this code.

## How Can I Contribute?

### Reporting Bugs
- Check if the bug has already been reported in the [issue tracker](https://github.com/louisgoodnews/TaskScheduler/issues)
- If not, create a new issue with a clear title and description
- Include steps to reproduce the issue and any relevant error messages
- Specify the version of Python and any dependencies you're using

### Feature Requests
- Check if the feature has already been requested
- Open an issue with a clear description of the feature and why it would be useful
- Include any relevant examples or use cases

### Development
- Pick an issue from the issue tracker or propose a new feature
- Fork the repository and create a new branch for your changes
- Make your changes following the style guidelines
- Add tests for your changes
- Update the documentation if necessary
- Submit a pull request

## Development Environment Setup

1. Fork and clone the repository
   ```bash
   git clone https://github.com/louisgoodnews/TaskScheduler.git
   cd TaskScheduler
   ```

2. Set up a virtual environment (recommended)
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows use `venv\Scripts\activate`
   ```

3. Install development dependencies
   ```bash
   pip install -r requirements-dev.txt
   ```

4. Install the package in development mode
   ```bash
   pip install -e .
   ```

## Making Changes

1. Create a new branch for your changes
   ```bash
   git checkout -b feature/your-feature-name
   # or
   git checkout -b bugfix/issue-number-description
   ```

2. Make your changes following the style guidelines

3. Run the tests to ensure nothing is broken
   ```bash
   pytest
   ```

4. Run linters and type checkers
   ```bash
   flake8
   mypy .
   black . --check
   ```

5. Format your code
   ```bash
   black .
   ```

6. Commit your changes with a descriptive commit message
   ```bash
   git commit -m "Add feature: brief description of changes"
   ```

## Submitting a Pull Request

1. Push your changes to your fork
   ```bash
   git push origin your-branch-name
   ```

2. Open a pull request against the main branch

3. Fill out the pull request template with details about your changes

4. Ensure all CI checks pass

5. Address any code review feedback

## Style Guidelines

- Follow [PEP 8](https://www.python.org/dev/peps/pep-0008/) style guide
- Use type hints for all function signatures
- Write docstrings following [Google style](https://google.github.io/styleguide/pyguide.html#38-comments-and-docstrings)
- Keep lines under 88 characters (Black's default)
- Use f-strings for string formatting (Python 3.6+)
- Write meaningful commit messages following [Conventional Commits](https://www.conventionalcommits.org/)

## Testing

- Write tests for all new functionality
- Ensure all tests pass before submitting a pull request
- Use descriptive test function names that describe what's being tested
- Aim for good test coverage (run `pytest --cov=taskscheduler` to check)

## Documentation

- Update the README.md for significant changes
- Add docstrings for all public functions, classes, and methods
- Include examples in docstrings where appropriate
- Update the CHANGELOG.md for all notable changes

## License

By contributing to TaskScheduler, you agree that your contributions will be licensed under its MIT License.
